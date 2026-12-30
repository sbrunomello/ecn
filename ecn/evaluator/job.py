"""Sequential E01 job with phase isolation, public journals and verified checkpoints."""

from hashlib import sha256
from itertools import groupby
from math import log2
import json
import os
from time import monotonic, process_time
from statistics import quantiles

from ecn.analysis import reproduce, scored
from ecn.learner.wire import encode, require
from .budget import check
from .session import episode, append, durable
from .supervisor import Worker, launch
from .world import World


def small_schedule():
    for phase in ("fit", "inner"):
        for i in range(8):
            yield phase, i, phase
    yield "frozen", 0, "frozen"
    for i in range(16):
        yield "adaptive", i, "fit" if i < 8 else "inner"


def digest(raw):
    return sha256(raw).hexdigest()


def commit(path, raw):
    with durable(path) as handle:
        require(handle.write(raw) == len(raw), "short file write")
        handle.flush()
        if not getattr(handle, "write_through", False):
            os.fsync(handle.fileno())


def save_checkpoint(directory, phase, index, raw, journal, audit):
    name = f"{phase}-{index}.json"
    commit(directory / name, raw)
    with durable(directory / "checkpoints.jsonl", "ab") as handle:
        append(
            handle,
            dict(
                file=name,
                sha256=digest(raw),
                phase=phase,
                index=index,
                journal_bytes=journal.tell(),
                audit_bytes=audit.tell(),
            ),
        )


def verify_checkpoint(directory):
    records = (directory / "checkpoints.jsonl").read_bytes().splitlines()
    require(records, "missing checkpoint")
    last = json.loads(records[-1])
    raw = (directory / last["file"]).read_bytes()
    require(digest(raw) == last["sha256"], "checkpoint checksum")
    require(
        (directory / f"{last['phase']}.jsonl").stat().st_size >= last["journal_bytes"]
    )
    require((directory / "audit.jsonl").stat().st_size >= last["audit_bytes"])
    return raw


def replay_tail(directory, package, master, rename=False, plan=None, launcher=launch):
    """Reconstruct the next transaction without modifying the preserved journal."""
    checkpoint = verify_checkpoint(directory)
    cursors = list(
        map(json.loads, (directory / "checkpoints.jsonl").read_bytes().splitlines())
    )
    cursor = cursors[-1]
    phase = cursor["phase"]
    mode = json.loads(checkpoint)["phase"]
    index = cursor["index"] + 1
    if plan is not None:
        sequence = list(plan)
        require(len(cursors) <= len(sequence), "checkpoint outside schedule")
        for entry, (name, number, _) in zip(cursors, sequence):
            require(
                (entry["phase"], entry["index"]) == (name, number),
                "schedule divergence",
            )
        if len(cursors) == len(sequence):
            return checkpoint
        phase, index, mode = sequence[len(cursors)]
        if phase == "adaptive" and index == 0:
            trained = next(row for row in reversed(cursors) if row["phase"] == "inner")
            checkpoint = (directory / trained["file"]).read_bytes()
            require(digest(checkpoint) == trained["sha256"], "adaptive source checksum")
    offsets = {row["phase"]: row["journal_bytes"] for row in cursors}
    path = directory / f"{phase}.jsonl"
    if not path.is_file():
        return verify_checkpoint(directory)
    with path.open("rb") as handle:
        handle.seek(offsets.get(phase, 0))
        records = handle.readlines(5 << 20)
    if not records:
        return verify_checkpoint(directory)
    world = World(master, rename)
    reset, events = world.start(phase, index)
    state = json.loads(checkpoint)
    with Worker(
        package, state["method"], mode, checkpoint, launcher=launcher
    ) as worker:

        def consume(expected):
            require(records and records.pop(0) == expected, "journal divergence")

        consume(encode(reset))
        worker.exchange(encode(reset))
        for _ in range(32):
            if not records:
                break
            stimulus = encode(next(events))
            consume(stimulus)
            forecast = worker.exchange(stimulus)
            if not records:
                break
            consume(forecast)
            if not records:
                break
            label, observed = next(events)
            p = json.loads(forecast)["probabilities"]
            consume(encode(dict(observed, loss=-log2(p[label]))))
            ack = worker.exchange(encode(observed))
            if not records:
                break
            consume(ack)
        if records:
            end = encode(dict(version=1, kind="end", episode=reset["episode"]))
            consume(end)
            worker.exchange(end)
        require(not records, "unexpected journal suffix")
        result = worker.checkpoint()
        if not json.loads(result)["closed"]:
            worker.abort()
        return result


def summarize(path, audit_path):
    raw = path.read_bytes()
    lines = raw.splitlines()
    result = reproduce(lines)
    inputs = sha256()
    forecasts = sha256()
    for line in lines:
        msg = json.loads(line)
        if msg["kind"] in ("reset", "stimulus", "observed"):
            msg.pop("loss", None)
            inputs.update(encode(msg))
        if msg["kind"] == "forecast":
            forecasts.update(encode(msg["probabilities"]))
    losses = [loss for _, _, loss in scored(lines)]
    blocks = [
        sum(losses[i : i + 256]) / len(losses[i : i + 256])
        for i in range(0, len(losses), 256)
    ]
    matched = 0
    unknown = 0.0
    with audit_path.open("rb") as audit:
        for line in audit:
            info = json.loads(line)
            if info["phase"] != path.stem:
                continue
            parts = info.get("components", [])
            if len(parts) > 1:
                matched += 1
                for key, values in parts[1:]:
                    unknown += sum(
                        v for i, v in enumerate(values) if i not in (0, key[3])
                    )
    result.update(
        trace_sha256=digest(raw),
        input_sha256=inputs.hexdigest(),
        prediction_sha256=forecasts.hexdigest(),
        bytes=len(raw),
        blocks=blocks,
        first_below_one=next((i + 1 for i, x in enumerate(blocks) if x < 1), None),
        matches=matched,
        unknown_mass=unknown / len(losses),
    )
    return result


def run_job(package, method, master, plan, directory, rename=False, launcher=launch):
    """Development transport. Pilot launch remains subject to host approval."""
    directory.mkdir(parents=True)
    started = monotonic()
    cpu = process_time()
    world = World(master, rename)
    resources = []
    phases = {}
    splits = {}
    checkpoint = trained = None
    elapsed = 0.0
    audit_path = directory / "audit.jsonl"
    last_usage = {}
    try:
        with durable(audit_path) as audit, durable(directory / "work.jsonl") as work:
            for (phase, mode), episodes in groupby(
                plan, key=lambda item: (item[0], item[2])
            ):
                if phase == "frozen":
                    trained = checkpoint
                    require(trained is not None, "missing trained checkpoint")
                if phase == "adaptive" and mode == "fit" and "adaptive" not in splits:
                    checkpoint = trained
                split = splits.setdefault(
                    phase, dict(episodes=0, entities=0, sha=sha256())
                )

                def register(reset):
                    split["episodes"] += 1
                    split["entities"] += len(reset["vertices"])
                    split["sha"].update(
                        encode([reset["episode"], [v[0] for v in reset["vertices"]]])
                    )

                def record(data):
                    append(audit, dict(phase=phase, **data))

                path = directory / f"{phase}.jsonl"
                with (
                    durable(path, "ab") as journal,
                    Worker(
                        package,
                        method,
                        mode,
                        checkpoint,
                        seconds=1800 - elapsed,
                        audit_sink=record,
                        metrics_sink=lambda data: append(
                            work, dict(phase=phase, **data)
                        ),
                        launcher=launcher,
                    ) as worker,
                ):
                    for _, index, _ in episodes:
                        episode(
                            world,
                            phase,
                            index,
                            worker.exchange,
                            journal,
                            split=register,
                        )
                        checkpoint = worker.checkpoint()
                        save_checkpoint(
                            directory, phase, index, checkpoint, journal, audit
                        )
                        check(
                            evidence=sum(f.stat().st_size for f in directory.iterdir()),
                            job_wall=monotonic() - started,
                            supervisor_cpu=process_time() - cpu,
                        )
                    last_usage = worker.resources()
                elapsed += worker.usage["learner_wall"]
                durations = worker.latencies["stimulus"]
                percentiles = quantiles(durations, n=100, method="inclusive")
                resources.append(
                    dict(
                        phase=phase,
                        mode=mode,
                        **worker.usage,
                        forecast_roundtrip_seconds={
                            str(q): percentiles[q - 1] for q in (50, 95, 99)
                        },
                        wire_seconds={
                            kind: sum(values)
                            for kind, values in worker.latencies.items()
                        },
                    )
                )
                if phase == "frozen":
                    require(
                        json.loads(trained)["state"] == json.loads(checkpoint)["state"],
                        "frozen mutation",
                    )
        for phase, split in splits.items():
            split["sha256"] = split.pop("sha").hexdigest()
            phases[phase] = summarize(directory / f"{phase}.jsonl", audit_path)
        require(verify_checkpoint(directory) == checkpoint, "checkpoint mismatch")
        result = dict(
            status="complete",
            method=method,
            phases=phases,
            splits=splits,
            resources=resources,
            package_sha256=digest(package.read_bytes()),
            elapsed_seconds=monotonic() - started,
            supervisor_cpu=process_time() - cpu,
            work_sha256=digest((directory / "work.jsonl").read_bytes()),
        )
        commit(directory / "summary.json", encode(result))
        return result
    except Exception as exc:
        commit(
            directory / "failure.json",
            encode(
                dict(
                    status="failed",
                    method=method,
                    reason=str(exc),
                    resources=resources,
                    last_usage=last_usage,
                    supervisor_cpu=process_time() - cpu,
                    elapsed_seconds=monotonic() - started,
                )
            ),
        )
        raise
