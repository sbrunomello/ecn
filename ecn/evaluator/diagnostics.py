"""Offline diagnostics and resource arithmetic for sealed inputs."""

from statistics import mean
from hashlib import sha256
from io import BytesIO
from contextlib import ExitStack
import json
from time import monotonic, process_time
from ecn.learner.wire import encode, require
from .session import episode, append, durable
from .job import commit
from ecn.analysis import reproduce
from .supervisor import Worker, launch
from .world import World
from math import isfinite, log2
from .world import Stream
from .budget import ledger


def locality(package, master, trained, plan, output=None, launchers=None):
    """Pair identical micro episodes in the prescribed alternating execution order."""
    with ExitStack() as stack:
        logs = {}
        audits = {}
        measurements = {}
        for method in ("ECN", "A2"):
            if output:
                output[method].mkdir(parents=True)
                logs[method] = stack.enter_context(
                    durable(output[method] / "micro.jsonl", "x+b")
                )
                audits[method] = stack.enter_context(
                    durable(output[method] / "audit.jsonl")
                )
                measurements[method] = stack.enter_context(
                    durable(output[method] / "work.jsonl")
                )
            else:
                logs[method] = BytesIO()
                audits[method] = BytesIO()
                measurements[method] = BytesIO()
        return _locality(
            package,
            master,
            trained,
            plan,
            logs,
            audits,
            measurements,
            output,
            launchers or {},
        )


def _locality(
    package, master, trained, plan, logs, audits, measurements, output, launchers
):
    original = json.loads(trained)
    require(original["method"] == "ECN" and original["closed"])
    states = {}
    resources = {}
    worlds = {method: World(master) for method in ("ECN", "A2")}
    for method in worlds:
        states[method] = encode(dict(original, method=method))
        resources[method] = dict(
            learner_cpu=0.0,
            learner_wall=0.0,
            learner_rss=0,
            elapsed=0.0,
            supervisor_cpu=0.0,
        )
    cell = None
    for index, size, denominator, order in plan:
        if cell is None:
            cell = size, denominator
        require(
            cell == (size, denominator)
            and order == ("ECN", "A2")[:: 1 if index % 2 == 0 else -1]
        )
        for method in order:
            usage = resources[method]
            start = monotonic()
            cpu = process_time()
            with Worker(
                package,
                method,
                "frozen",
                states[method],
                seconds=1800 - usage["learner_wall"],
                audit_sink=lambda record: append(audits[method], record),
                metrics_sink=lambda record: append(measurements[method], record),
                launcher=launchers.get(method, launch),
            ) as worker:
                episode(
                    worlds[method],
                    "micro",
                    index,
                    worker.exchange,
                    logs[method],
                    size=size,
                    denominator=denominator,
                )
                states[method] = worker.checkpoint()
                if output:
                    commit(output[method] / f"micro-{index}.json", states[method])
            usage["elapsed"] += monotonic() - start
            usage["supervisor_cpu"] += process_time() - cpu
            usage["learner_wall"] += worker.usage["learner_wall"]
            usage["learner_cpu"] += worker.usage.get("learner_cpu", 0)
            usage["learner_rss"] = max(
                usage["learner_rss"], worker.usage.get("learner_rss", 0)
            )
        require(read_log(logs["ECN"]) == read_log(logs["A2"]), "micro scan mismatch")
    require(cell is not None, "empty micro cell")
    results = []
    for method, state in states.items():
        final = json.loads(state)
        require(final["state"] == original["state"], "micro learning")
        trace = read_log(logs[method])
        scores = reproduce(trace.splitlines())
        results.append(
            dict(
                method=method,
                **scores,
                graph_reads=final["graph_reads"] - original.get("graph_reads", 0),
                trace_sha256=sha256(trace).hexdigest(),
                bytes=len(trace),
                **resources[method],
            )
        )
        if output:
            commit(output[method] / "summary.json", encode(results[-1]))
    return results


def read_log(log):
    log.seek(0)
    return log.read()


def shuffled_loss(master, forecasts, labels):
    if len(forecasts) != len(labels) or not labels:
        raise ValueError("unpaired scores")
    stream = Stream(master, "shuffle")
    shuffled = list(labels)
    for i in range(len(shuffled) - 1, 0, -1):
        j = stream.draw(i + 1)
        shuffled[i], shuffled[j] = shuffled[j], shuffled[i]
    return mean(-log2(p[d]) for p, d in zip(forecasts, shuffled))


def project(actual, common, limit):
    """One additive unit at a time. Common is remaining ancillary work only."""
    expected = {j for j in ledger().values() if j.startswith("pilot/")}
    if actual.keys() != expected:
        raise ValueError("incomplete pilot")
    if not all(isfinite(v) and v >= 0 for v in [*actual.values(), common, limit]):
        raise ValueError("invalid resource quantities")
    groups = {}
    for job, value in actual.items():
        _, _, method = job.split("/", 2)
        if method[0] in "EAB":
            groups.setdefault(method, []).append(value)
    spent = sum(actual.values())
    central = spent + 32 * sum(map(mean, groups.values())) + common
    stress = spent + 1.25 * (32 * sum(map(max, groups.values())) + common)
    return dict(spent=spent, central=central, stress=stress, fits=stress <= limit)
