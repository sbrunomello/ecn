"""Replay descriptive results and lineage without invoking a learner."""

from collections import defaultdict
from statistics import median, quantiles
import json

from ecn.analysis import scored
from ecn.learner.wire import require
from .oracle import Oracle
from .audit import check_job
from .b4_audit import verify_b4


def comparisons(worlds):
    require(bool(worlds), "missing worlds")
    methods = {"ECN", "B0", "B1", "B2", "B3", "B4", "A0", "A1", "A2", "A3", "A4"}
    require(all(world.keys() == methods for world in worlds), "incomplete family")
    output = {}
    for phase in ("frozen", "adaptive"):
        rows = {}
        for method in sorted(methods - {"ECN"}):
            values = [
                w[method]["phases"][phase]["loss"] - w["ECN"]["phases"][phase]["loss"]
                for w in worlds
            ]
            q = (
                quantiles(values, method="inclusive")
                if len(values) > 1
                else [values[0]] * 3
            )
            rows[method] = dict(differences=values, median=median(values), quartiles=q)
        output[phase] = rows
    return output


def describe(events):
    count = len(events)
    return dict(
        events=count,
        loss=sum(loss for _, _, loss in events) / count,
        accuracy=sum(p.index(max(p)) == label for p, label, _ in events) / count,
        brier=sum(
            sum((v - int(i == label)) ** 2 for i, v in enumerate(p))
            for p, label, _ in events
        )
        / count,
    )


def review(directory, phases=None):
    if phases is None:
        phases = check_job(directory)
    summary = json.loads((directory / "summary.json").read_bytes())
    art = not summary["method"].startswith("B")
    audit = {}
    for record in map(
        json.loads, (directory / "audit.jsonl").read_bytes().splitlines()
    ):
        event = (record["episode"], record["step"])
        info = audit.setdefault(event, {})
        for name in ("components", "shadow", "credit"):
            if name in record:
                require(name not in info, "duplicate attribution")
                info[name] = record[name]
    evidence = {}
    held = defaultdict(list)
    strata = {}
    contributions = {}
    for phase in ("fit", "inner", "frozen", "adaptive"):
        if phase not in phases:
            continue
        lines = (directory / f"{phase}.jsonl").read_bytes().splitlines()
        events = iter(scored(lines))
        groups = {name: defaultdict(list) for name in ("opcode", "change", "coverage")}
        mass = defaultdict(float)
        event_index = 0
        for msg in map(json.loads, lines):
            if msg["kind"] == "reset":
                graph = Oracle(msg["vertices"], msg["edges"])
            elif msg["kind"] == "stimulus":
                stimulus = msg
            elif msg["kind"] == "observed":
                entry = next(events)
                p, label, _ = entry
                x, y = stimulus["actor"], stimulus["target"]
                opcode = stimulus["opcode"]
                event = msg["episode"], msg["step"]
                info = audit.pop(event, {})
                parts = info.get("components", [])
                require(bool(parts) == art, "missing components")
                if parts:
                    require(
                        parts[0][0] is None and len(parts) <= 33, "invalid components"
                    )
                    require(
                        [sum(v[i] for _, v in parts) for i in range(5)] == p,
                        "component mismatch",
                    )
                learning = phase == "fit" or (
                    phase == "adaptive" and event_index % 512 < 256
                )
                event_index += 1
                if art and learning:
                    expected = [
                        [key, values[label] / p[label]] for key, values in parts
                    ]
                    require(expected == info.get("credit"), "responsibility mismatch")
                else:
                    require("credit" not in info, "unexpected training")
                groups["opcode"][str(opcode)].append(entry)
                groups["change"]["change" if label else "empty"].append(entry)
                coverage = (
                    "matched" if len(parts) > 1 else "background" if art else "fixed"
                )
                groups["coverage"][coverage].append(entry)
                tx, bx = graph.vertices[x]
                ty, by = graph.vertices[y]
                features = (
                    tx,
                    ty,
                    bx,
                    by,
                    int((x, y) in graph.edges),
                    int((y, x) in graph.edges),
                )
                if phase == "fit":
                    evidence[f"{event[0]}/{event[1]}"] = (
                        opcode,
                        features,
                        label,
                        p[label],
                        (x, y),
                    )
                for key, values in parts[1:]:
                    require(
                        key[0] == opcode and (key[1] < 0 or features[key[1]] == key[2]),
                        "invalid activation",
                    )
                    if len(key) == 6:
                        require(key[4:] == [x, y], "instance mismatch")
                    mass[tuple(key)] += values[label]
                    if phase == "frozen":
                        held[tuple(key)].append((x, y))
                graph.label(x, y, msg["edits"])
        strata[phase] = {
            name: {key: describe(rows) for key, rows in buckets.items()}
            for name, buckets in groups.items()
        }
        contributions[phase] = [[key, v] for key, v in sorted(mass.items())]
    require(not audit, "orphan attribution")
    lineage = []
    if art and "inner" in phases:
        last = phases["inner"]["events"] // 32 - 1
        trained = json.loads((directory / f"inner-{last}.json").read_bytes())
        for key, origin in trained["state"]["origin"]:
            require(origin in evidence, "untraced admission")
            opcode, features, label, pair_probability, pair = evidence[origin]
            require(
                opcode == key[0] and label == key[3] and pair_probability < 0.5,
                "invalid origin",
            )
            require(key[1] < 0 or features[key[1]] == key[2], "origin context")
            matches = held[tuple(key)]
            lineage.append(
                dict(
                    key=key,
                    origin=origin,
                    matched_events=len(matches),
                    new_pairs=len(set(matches) - {pair}),
                )
            )
    result = dict(strata=strata, contributions=contributions, lineage=lineage)
    if summary["method"] == "B4":
        result["verified_selections"] = verify_b4(directory)
    return result
