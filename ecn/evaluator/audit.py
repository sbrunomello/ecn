"""Offline verification of completed job directories and planned execution coverage."""

from hashlib import sha256
import json

from .budget import ledger
from .job import summarize
from ecn.learner.wire import require


def planned():
    return [
        dict(
            logical=logical,
            physical=physical,
            alias=logical != physical,
            status="unstarted",
        )
        for logical, physical in ledger().items()
        if logical.startswith("pilot/")
    ]


def check_job(directory):
    summary = json.loads((directory / "summary.json").read_bytes())
    require(summary["status"] == "complete", "incomplete job")
    audit = directory / "audit.jsonl"
    expected = summary["phases"]
    for phase, metrics in expected.items():
        trace = directory / f"{phase}.jsonl"
        require(
            sha256(trace.read_bytes()).hexdigest() == metrics["trace_sha256"],
            "trace digest",
        )
        require(summarize(trace, audit) == metrics, "metrics mismatch")
    records = (directory / "checkpoints.jsonl").read_bytes().splitlines()
    counts = {p: 0 for p in expected}
    for record in map(json.loads, records):
        name = record["file"]
        phase = record["phase"]
        require(name == f"{phase}-{record['index']}.json")
        require(
            sha256((directory / name).read_bytes()).hexdigest() == record["sha256"],
            "checkpoint digest",
        )
        counts[phase] += 1
    for phase, count in counts.items():
        require(
            count
            == summary["splits"][phase]["episodes"]
            == expected[phase]["events"] // 32
        )
    return expected
