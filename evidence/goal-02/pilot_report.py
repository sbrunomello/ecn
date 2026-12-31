"""Publish small, descriptive E01 summaries from the verified D: pilot."""

import argparse
import json
from hashlib import sha256
from pathlib import Path
from statistics import median, quantiles

METHODS = ("ECN", "B0", "B1", "B2", "B3", "B4", "A0", "A1", "A2", "A3", "A4")
PHASES = ("fit", "inner", "frozen", "adaptive")


def read(path):
    return json.loads(path.read_bytes())


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def verify(root, archives):
    """Compare both directory inventories and every public stored byte."""
    inventory = (root / "inventory.json").read_bytes()
    for archive in archives:
        check((archive / "inventory.json").read_bytes() == inventory, "inventory")
        for name, item in json.loads(inventory).items():
            path = archive / name
            check(path.stat().st_size == item["bytes"], name)
            with path.open("rb") as stream:
                check(sha256(stream.read()).hexdigest() == item["sha256"], name)
    for name in (
        "summary.json",
        "analysis.json",
        "projections.json",
        "executions.jsonl",
    ):
        check((root / name).read_bytes() == (archives[0] / name).read_bytes(), name)
    rows = [
        json.loads(line)
        for line in (root / "executions.jsonl").read_bytes().splitlines()
    ]
    jobs = {row["physical"]: row for row in rows if not row["alias"]}
    check(len(jobs) == 92 and len(rows) == 96, "job count")
    check(all(row["status"] == "complete" for row in rows), "incomplete family")
    check(all(row["physical"] in jobs for row in rows), "alias coverage")
    return jobs


def distribution(values):
    return dict(
        values=values,
        median=median(values),
        quartiles=quantiles(values, method="inclusive"),
    )


def summaries(worlds):
    output = {}
    for phase in PHASES:
        output[phase] = {}
        for method in METHODS:
            parts = [world[method]["phases"][phase] for world in worlds]
            output[phase][method] = {
                metric: distribution([part[metric] for part in parts])
                for metric in (
                    "loss",
                    "accuracy",
                    "brier",
                    "macro_f1",
                    "change_recall",
                    "unknown_mass",
                )
                if all(part[metric] is not None for part in parts)
            }
    return output


def report(root, archives):
    jobs = verify(root, archives)
    summary = read(root / "summary.json")
    analysis = read(root / "analysis.json")
    worlds = summary["worlds"]
    check(summary["cohort"] == "pilot" and len(worlds) == 4, "cohort")
    check(all(set(world) == set(METHODS) for world in worlds), "incomplete methods")
    metrics = summaries(worlds)
    comparisons = analysis["comparisons"]
    for phase in ("frozen", "adaptive"):
        for method in METHODS[1:]:
            diff = [
                world[method]["phases"][phase]["loss"]
                - world["ECN"]["phases"][phase]["loss"]
                for world in worlds
            ]
            check(
                diff == comparisons[phase][method]["differences"],
                "paired loss mismatch",
            )
    lineage = []
    for i, world in enumerate(worlds):
        details = analysis["details"][f"pilot/{i}/ECN"]
        admitted = details["lineage"]
        check(analysis["details"][f"pilot/{i}/B4"]["verified_selections"] == 2304, "B4")
        for phase in PHASES:
            check(
                world["A2"]["phases"][phase]["trace_sha256"]
                == world["ECN"]["phases"][phase]["trace_sha256"],
                "scan",
            )
            check(world["A0"]["phases"][phase] == world["B1"]["phases"][phase], "alias")
        lineage.append(
            dict(
                active=len(admitted),
                matched=sum(r["matched_events"] > 0 for r in admitted),
                four_or_more=sum(
                    r["matched_events"] >= 4 and r["new_pairs"] > 0 for r in admitted
                ),
                first_below_one=world["ECN"]["phases"]["fit"]["first_below_one"],
                shuffle=read(archives[0] / f"shuffle-{i}.json")["loss"],
            )
        )
    measured = dict(
        physical_jobs=len(jobs),
        raw_bytes=sum(row["raw_bytes"] for row in jobs.values()),
        stored_bytes_each=sum(
            row["stored_bytes"] + row["manifest_bytes"] for row in jobs.values()
        ),
        elapsed_seconds=sum(row["elapsed_seconds"] for row in jobs.values()),
        core_seconds=sum(
            row["supervisor_cpu"] + row["learner_cpu"] for row in jobs.values()
        ),
        max_learner_rss=max(row["learner_rss"] for row in jobs.values()),
        max_supervisor_rss=max(row["supervisor_rss"] for row in jobs.values()),
        max_learner_wall=max(row["learner_wall"] for row in jobs.values()),
    )
    return dict(
        cohort="pilot",
        run_id=root.name,
        metrics=metrics,
        comparisons=comparisons,
        lineage=lineage,
        measured=measured,
        projections=read(root / "projections.json"),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("run", type=Path)
    parser.add_argument("archives", nargs=2, type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = report(args.run, args.archives)
    with args.output.open("x", encoding="utf-8", newline="\n") as handle:
        json.dump(result, handle, sort_keys=True, allow_nan=False, indent=2)
        handle.write("\n")
