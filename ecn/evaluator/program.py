"""Serial pilot coordination and independently reproducible evidence."""

import json
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import ExitStack
from time import monotonic, process_time
from datetime import datetime, timezone
from .audit import planned, check_job
from .archive import archive_file, restore_file, verify_file
from .budget import check
from .job import commit, run_job
from .world import schedule, micro_schedule
from .diagnostics import locality, shuffled_loss, project
from .session import append, durable
from .preflight import canary
from .review import review, comparisons
from shutil import disk_usage
from ecn.analysis import scored, reproduce
from ecn.learner.wire import encode, require

PHASES = ("fit", "inner", "frozen", "adaptive")


def groups():
    """The two variants of a cell interleave episodes, never processes."""
    ids = dict.fromkeys(r["physical"] for r in planned())
    for key in ids:
        if "/micro/" not in key:
            yield (key,)
        elif key.endswith("/ECN"):
            other = key.removesuffix("ECN") + "A2"
            require(other in ids)
            yield key, other


def run_matrix(root, execute, reserve=None):
    rows = planned()
    ledger = root / "executions.jsonl"
    require(not ledger.exists(), "attempt already recorded")
    with durable(root / "progress.jsonl") as progress:
        try:
            for group in groups():
                started = datetime.now(timezone.utc).isoformat()
                if reserve is not None:
                    try:
                        reserve(len(group))
                    except Exception as exc:
                        append(
                            progress,
                            dict(ids=group, status="unstarted", reason=str(exc)),
                        )
                        raise
                append(progress, dict(ids=group, started=started, status="running"))
                try:
                    results = execute(group)
                    require(
                        results.keys() == set(group)
                        and all(v["status"] == "complete" for v in results.values()),
                        "incomplete group",
                    )
                except Exception as exc:
                    results = {
                        key: dict(status="failed", reason=str(exc)) for key in group
                    }
                    raise
                finally:
                    for row in rows:
                        key = row["physical"]
                        if key in group:
                            row.update(
                                results[key],
                                started=started,
                                ended=datetime.now(timezone.utc).isoformat(),
                            )
                            append(progress, row)
        finally:
            commit(ledger, b"".join(map(encode, rows)))
    return rows


def preserve(directory, roots):
    """Read back both complete copies before accepting the job."""
    records = []
    started = monotonic()
    sources = sorted(directory.iterdir())
    check(evidence=sum(source.stat().st_size for source in sources))
    for source in sources:
        require(source.is_file() and not source.is_symlink(), "invalid evidence path")
        record = archive_file(source, roots)
        records.append(record)
    require(records, "empty job")
    raw = sum(r["raw_bytes"] for r in records)
    stored = sum(r["stored_bytes"] for r in records)
    check(evidence=raw)
    manifest = encode(dict(files=records, raw_bytes=raw, stored_bytes=stored))
    for root in roots:
        commit(root / "storage.json", manifest)
        require((root / "storage.json").read_bytes() == manifest, "manifest readback")
        # The archive writer decodes every chunk on readback. Verify the file
        # hashes and offsets against the serialized manifest before draining.
        for record in json.loads(manifest)["files"]:
            verify_file(root, record)
    return dict(
        raw_bytes=raw,
        stored_bytes=stored,
        archive_seconds=monotonic() - started,
        manifest_bytes=len(manifest),
        manifest_sha256=sha256(manifest).hexdigest(),
        written_bytes=2 * (stored + len(manifest)),
    )


def restore_job(archive, output):
    manifest = json.loads((archive / "storage.json").read_bytes())
    files = manifest["files"]
    require(files and sum(f["raw_bytes"] for f in files) == manifest["raw_bytes"])
    require(sum(f["stored_bytes"] for f in files) == manifest["stored_bytes"])
    check(evidence=manifest["raw_bytes"])
    output.mkdir()
    for record in files:
        name = record["name"]
        require(Path(name).name == name, "invalid restored path")
        restore_file(archive, record, output / name)


def restore_pair(first, second, output):
    manifest = (first / "storage.json").read_bytes()
    require(manifest == (second / "storage.json").read_bytes(), "archive disagreement")
    restore_job(first, output)
    for record in json.loads(manifest)["files"]:
        verify_file(second, record)


def audit_program(root, archives, scratch_root=None):
    """Recompute scores and inputs after staging has been drained."""
    summary = json.loads((root / "summary.json").read_bytes())
    rows = list(map(json.loads, (root / "executions.jsonl").read_bytes().splitlines()))
    require(summary["cohort"] == "pilot" and len(summary["worlds"]) == 4)
    require(len(rows) == 96 and all(row["status"] == "complete" for row in rows))
    require(
        {r["logical"]: r["physical"] for r in rows}
        == {r["logical"]: r["physical"] for r in planned()}
    )
    require(
        all(r["alias"] == (r["logical"] != r["physical"]) for r in rows),
        "alias mismatch",
    )
    details = {}
    for methods in summary["worlds"]:
        require(methods["A0"] == methods["B1"], "A0 alias mismatch")
        for phase in PHASES:
            original = methods["ECN"]["phases"][phase]
            require(
                all(
                    m["phases"][phase]["input_sha256"] == original["input_sha256"]
                    for m in methods.values()
                ),
                "paired input mismatch",
            )
            require(
                methods["A2"]["phases"][phase]["trace_sha256"]
                == original["trace_sha256"],
                "scan divergence",
            )
    for row in rows:
        if row["alias"]:
            continue
        key = row["physical"]
        _, world, task = key.split("/", 2)
        first, second = [destination / key for destination in archives]
        require(
            sha256((first / "storage.json").read_bytes()).hexdigest()
            == row["manifest_sha256"],
            "manifest digest",
        )
        with TemporaryDirectory(dir=scratch_root) as scratch:
            directory = Path(scratch) / "verified"
            restore_pair(first, second, directory)
            if task.startswith("micro/"):
                trace = (directory / "micro.jsonl").read_bytes()
                metrics = reproduce(trace.splitlines())
                require(
                    metrics["events"] == 512 and metrics["loss"] == row["loss"],
                    "micro replay",
                )
                require(
                    sha256(trace).hexdigest() == row["trace_sha256"], "micro digest"
                )
            else:
                metrics = check_job(directory)
                require(
                    [metrics[p]["events"] for p in PHASES] == [8192, 8192, 2048, 2048],
                    "schedule mismatch",
                )
                if task != "rename":
                    require(
                        metrics == summary["worlds"][int(world)][task]["phases"],
                        "summary mismatch",
                    )
                    details[key] = review(directory, metrics)
    return dict(
        cohort="pilot", comparisons=comparisons(summary["worlds"]), details=details
    )


def report_outputs(root, archives, rows):
    """Rebuild pilot charts and projections only after the complete ledger is verified."""
    from ecn.figures import plots, chronology, locality_plot

    start = monotonic()
    cpu = process_time()
    verified = audit_program(root, archives, root)
    commit(root / "analysis.json", encode(verified))
    summary = json.loads((root / "summary.json").read_bytes())
    figures = root / "figures"
    plots(summary["worlds"], figures, "pilot")
    by_id = {row["physical"]: row for row in rows}
    cells = []
    for world in range(4):
        records = []
        for size in (16, 64, 128):
            for denominator in (16, 4):
                prefix = f"pilot/{world}/micro/{size}/{denominator}/"
                records.append(
                    dict(
                        size=size,
                        denominator=denominator,
                        methods=[by_id[prefix + method] for method in ("ECN", "A2")],
                    )
                )
        cells.append(records)
    locality_plot(cells, figures, "pilot")
    for i in range(4):
        with TemporaryDirectory(dir=root) as scratch:
            path = Path(scratch) / "ecn"
            restore_job(archives[0] / f"pilot/{i}/ECN", path)
            chronology(path, figures / str(i), "pilot")
    common_seconds = monotonic() - start
    common_cpu = process_time() - cpu
    common_bytes = sum(p.stat().st_size for p in root.rglob("*") if p.is_file())
    require(
        common_bytes <= 4 << 30 and max(common_seconds, common_cpu) <= 24 * 3600,
        "ancillary limits",
    )
    # Explicit assumptions for the remaining offline work, scaled to eight times the world count.
    remaining = dict(
        core_seconds=8 * common_cpu,
        elapsed_seconds=8 * common_seconds,
        raw_bytes=8 * common_bytes,
        stored_bytes=8 * common_bytes,
    )
    estimates = project_program(rows, remaining)
    current = dict(
        core_seconds=common_cpu,
        elapsed_seconds=common_seconds,
        raw_bytes=common_bytes,
        stored_bytes=common_bytes,
    )
    for unit, spent in current.items():
        for key in ("spent", "central", "stress"):
            estimates[unit][key] += spent
        limit = 436 * 3600 if unit.endswith("seconds") else 416 << 30
        estimates[unit]["fits"] = estimates[unit]["stress"] <= limit
    for key in ("spent", "central", "stress"):
        estimates["retained_bytes"][key] = 2 * estimates["stored_bytes"][key]
    commit(
        root / "projections.json",
        encode(
            dict(
                cohort="pilot",
                assumption="8x measured offline work",
                ancillary=current,
                remaining=remaining,
                projections=estimates,
            )
        ),
    )
    for destination in archives:
        for source in sorted(figures.rglob("*")):
            if source.is_file():
                target = destination / source.relative_to(root)
                target.parent.mkdir(parents=True, exist_ok=True)
                data = source.read_bytes()
                commit(target, data)
                require(target.read_bytes() == data, "chart evidence mismatch")


def project_program(rows, remaining=None):
    """Aggregate once per physical job. Remaining common costs must be supplied in matching units."""
    require(all(row["status"] == "complete" for row in rows), "incomplete pilot")
    physical = {r["physical"]: r for r in rows if not r["alias"]}
    require(len(physical) == 92 and len(rows) == 96, "invalid job count")
    remaining = remaining or {}
    result = {}
    for unit in ("core_seconds", "elapsed_seconds", "raw_bytes", "stored_bytes"):
        values = {
            key: (
                r["learner_cpu"] + r["supervisor_cpu"]
                if unit == "core_seconds"
                else r[unit]
                + (r.get("manifest_bytes", 0) if unit == "stored_bytes" else 0)
            )
            for key, r in physical.items()
        }
        limit = 436 * 3600 if unit.endswith("seconds") else 416 << 30
        result[unit] = project(values, remaining.get(unit, 0), limit)
    result["retained_bytes"] = {
        k: 2 * v for k, v in result["stored_bytes"].items() if k != "fits"
    }
    return result


def renamed(value):
    if isinstance(value, str):
        name, slash, step = value.partition("/")
        if len(name) == 32 and all(c in "0123456789abcdef" for c in name):
            return f"{int(name, 16) ^ 1:032x}" + slash + step
    if isinstance(value, list):
        return [renamed(item) for item in value]
    if isinstance(value, dict):
        return {k: renamed(v) for k, v in value.items()}
    return value


def verify_rename(original, other):
    for file in sorted(original.glob("*.jsonl")):
        if file.stem not in (*PHASES, "audit"):
            continue
        with file.open("rb") as a, (other / file.name).open("rb") as b:
            for left, right in zip(a, b, strict=True):
                expected = renamed(json.loads(left))
                if expected.get("kind") == "reset":
                    expected["edges"].sort()
                    expected["vertices"].sort()
                require(expected == json.loads(right), "renaming divergence")
    for record in map(
        json.loads, (original / "checkpoints.jsonl").read_bytes().splitlines()
    ):
        name = record["file"]
        left = json.loads((original / name).read_bytes())
        right = json.loads((other / name).read_bytes())
        for field in ("state", "audit"):
            require(renamed(left[field]) == right[field], "renaming changed selection")


def check_reservation(capacity, raw, stored, count):
    required = (4 + count) << 30
    require(max(raw, stored) + required <= capacity, "archive capacity exhausted")


def run_program(root, package, masters, archives, learner_cpu, capacity):
    """Caller is the authorized evaluator. The CLI preflight precedes this function."""
    require(len(masters) == len(set(masters)) == 4, "world count")
    require(len(archives) == 2, "archive count")
    from .container import AppContainer
    from .windows import supervisor_usage

    summaries = [{} for _ in masters]
    completed = 0

    raw_used = stored_used = 0

    def reserve(count):
        check_reservation(capacity, raw_used, stored_used, count)
        for path in archives:
            device = path.stat().st_dev
            staging = 8 << 30 if device == root.stat().st_dev else 0
            copies = sum(other.stat().st_dev == device for other in archives)
            require(
                disk_usage(path).free >= copies * (capacity - stored_used) + staging,
                "remaining archive capacity",
            )
        require(disk_usage(root).free >= 8 << 30, "staging capacity")

    def execute(group):
        start = monotonic()
        cpu = process_time()
        with ExitStack() as stack:
            launchers = {
                key: stack.enter_context(AppContainer(learner_cpu)) for key in group
            }
            for launcher in launchers.values():
                require(canary(launcher), "learner private read")
            return execute_group(group, launchers, start, cpu)

    def execute_group(group, launchers, start, cpu):
        nonlocal completed, raw_used, stored_used
        _, world, task = group[0].split("/", 2)
        master = masters[int(world)]
        base = root / world
        base.mkdir(exist_ok=True)
        directories = {key: root / key.removeprefix("pilot/") for key in group}
        results = {}
        try:
            if task.startswith("micro/"):
                _, size, density, _ = task.split("/")
                plan = [
                    item
                    for item in micro_schedule()
                    if item[1:3] == (int(size), int(density))
                ]
                checkpoint = (base / "ECN" / "inner-255.json").read_bytes()
                reports = locality(
                    package,
                    master,
                    checkpoint,
                    plan,
                    output={
                        key.split("/")[-1]: path for key, path in directories.items()
                    },
                    launchers={
                        key.split("/")[-1]: launcher
                        for key, launcher in launchers.items()
                    },
                )
                results = dict(zip(group, reports, strict=True))
            else:
                method = "ECN" if task == "rename" else task
                result = run_job(
                    package,
                    method,
                    master,
                    schedule(),
                    directories[group[0]],
                    task == "rename",
                    launcher=launchers[group[0]],
                )
                check_job(directories[group[0]])
                if task == "rename":
                    verify_rename(base / "ECN", base / "rename")
                elif task != "ECN":
                    reference = summaries[int(world)]["ECN"]
                    require(reference["splits"] == result["splits"], "split divergence")
                    for phase in PHASES:
                        left = reference["phases"][phase]
                        right = result["phases"][phase]
                        require(
                            left["input_sha256"] == right["input_sha256"],
                            "input divergence",
                        )
                        if task == "A2":
                            require(
                                left["trace_sha256"] == right["trace_sha256"],
                                "scan divergence",
                            )
                if task != "rename":
                    summaries[int(world)][task] = result
                    if task == "B1":
                        summaries[int(world)]["A0"] = result
                results[group[0]] = dict(
                    learner_cpu=sum(p["learner_cpu"] for p in result["resources"]),
                    learner_wall=sum(p["learner_wall"] for p in result["resources"]),
                    learner_rss=max(p["learner_rss"] for p in result["resources"]),
                )
            for key, directory in directories.items():
                archive_start = monotonic()
                archive_cpu = process_time()
                targets = [path / key for path in archives]
                results[key].update(preserve(directory, targets), status="complete")
                if len(group) == 2:
                    results[key]["elapsed"] += monotonic() - archive_start
                    results[key]["supervisor_cpu"] += process_time() - archive_cpu
                raw_used += results[key]["raw_bytes"]
                stored_used += (
                    results[key]["stored_bytes"] + results[key]["manifest_bytes"]
                )
                check_reservation(capacity, raw_used, stored_used, 0)
                completed += 1
            # Keep the reference through its paired controls and offline shuffle.
            for key, directory in directories.items():
                if key.endswith("/ECN") and "/micro/" not in key:
                    continue
                for file in directory.iterdir():
                    file.unlink()
                directory.rmdir()
            if task == "micro/128/4/ECN":
                with (base / "ECN" / "frozen.jsonl").open("rb") as trace:
                    predictions, labels, _ = zip(*scored(trace), strict=True)
                commit(
                    base / "shuffle.json",
                    encode(
                        dict(
                            loss=shuffled_loss(master, predictions, labels),
                            events=len(labels),
                        )
                    ),
                )
                for file in (base / "ECN").iterdir():
                    file.unlink()
                (base / "ECN").rmdir()
            usage = supervisor_usage(start, cpu)
            wall = usage["job_wall"]
            supervisor_cpu = usage["supervisor_cpu"]
            shared_wall = wall - sum(row.get("elapsed", 0) for row in results.values())
            shared_cpu = supervisor_cpu - sum(
                row.get("supervisor_cpu", 0) for row in results.values()
            )
            for row in results.values():
                row.update(
                    elapsed_seconds=row.get("elapsed", 0) + shared_wall / len(group),
                    supervisor_cpu=row.get("supervisor_cpu", 0)
                    + shared_cpu / len(group),
                    supervisor_rss=usage["supervisor_rss"],
                    group_seconds=wall,
                    group_cpu=supervisor_cpu,
                )
                check(
                    job_wall=row["elapsed_seconds"],
                    supervisor_cpu=row["supervisor_cpu"],
                )
            return results
        except Exception:
            for key, directory in directories.items():
                if directory.is_dir() and any(directory.iterdir()):
                    targets = [path / key for path in archives]
                    if not any(path.exists() for path in targets):
                        preserve(directory, targets)
            raise

    try:
        rows = run_matrix(root, execute, reserve)
    finally:
        for destination in archives:
            for name in ("executions.jsonl", "progress.jsonl"):
                path = root / name
                if path.exists():
                    data = path.read_bytes()
                    commit(destination / name, data)
                    require(
                        (destination / name).read_bytes() == data, "ledger readback"
                    )
    require(
        completed == 92 and all(len(methods) == 11 for methods in summaries),
        "incomplete pilot",
    )
    commit(root / "summary.json", encode(dict(cohort="pilot", worlds=summaries)))
    report_outputs(root, archives, rows)
    for destination in archives:
        for name in (
            "summary.json",
            "analysis.json",
            "projections.json",
        ):
            data = (root / name).read_bytes()
            commit(destination / name, data)
            require(
                (destination / name).read_bytes() == data, "program evidence mismatch"
            )
        for i in range(4):
            data = (root / str(i) / "shuffle.json").read_bytes()
            path = destination / f"shuffle-{i}.json"
            commit(path, data)
            require(path.read_bytes() == data, "shuffle evidence mismatch")
        inventory = {}
        for path in sorted(destination.rglob("*")):
            if path.is_file() and "private" not in path.relative_to(destination).parts:
                inventory[path.relative_to(destination).as_posix()] = dict(
                    bytes=path.stat().st_size,
                    sha256=sha256(path.read_bytes()).hexdigest(),
                )
        commit(destination / "inventory.json", encode(inventory))
    require(
        (archives[0] / "inventory.json").read_bytes()
        == (archives[1] / "inventory.json").read_bytes(),
        "archive inventory divergence",
    )
    commit(root / "inventory.json", (archives[0] / "inventory.json").read_bytes())
    return rows
