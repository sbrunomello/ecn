"""Offline verification of completed job directories and planned execution coverage."""

from hashlib import sha256
import json

from .budget import ledger
from .job import summarize
from ecn.learner.wire import require, encode, decode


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
    if "work_sha256" in summary:
        raw = (directory / "work.jsonl").read_bytes()
        require(sha256(raw).hexdigest() == summary["work_sha256"], "work digest")
        require(
            len(raw.splitlines())
            == sum(s["episodes"] * 66 for s in summary["splits"].values()),
            "work coverage",
        )
    require(expected.keys() == summary["splits"].keys(), "missing phase")
    identities = set()
    phase_cursors = {}
    for phase, metrics in expected.items():
        trace = directory / f"{phase}.jsonl"
        require(
            sha256(trace.read_bytes()).hexdigest() == metrics["trace_sha256"],
            "trace digest",
        )
        require(summarize(trace, audit) == metrics, "metrics mismatch")
        phase_cursors[phase] = verify_groups(
            trace, summary["splits"][phase], identities
        )
    records = (directory / "checkpoints.jsonl").read_bytes().splitlines()
    counts = {p: 0 for p in expected}
    audit_bytes = 0
    for record in map(json.loads, records):
        name = record["file"]
        phase = record["phase"]
        require(name == f"{phase}-{record['index']}.json")
        require(record["index"] == counts[phase], "checkpoint sequence")
        episode, cursor = phase_cursors[phase][counts[phase]]
        require(record["journal_bytes"] == cursor, "journal cursor")
        require(
            audit_bytes <= record["audit_bytes"] <= audit.stat().st_size, "audit cursor"
        )
        audit_bytes = record["audit_bytes"]
        raw = (directory / name).read_bytes()
        require(
            sha256(raw).hexdigest() == record["sha256"],
            "checkpoint digest",
        )
        checkpoint = json.loads(raw)
        require(
            checkpoint["episode"] == episode
            and checkpoint["closed"]
            and checkpoint["graph"][2] == 32,
            "checkpoint graph",
        )
        require(checkpoint["method"] == summary["method"], "checkpoint method")
        counts[phase] += 1
    for phase, count in counts.items():
        require(
            count
            == summary["splits"][phase]["episodes"]
            == expected[phase]["events"] // 32
        )
    require(audit.stat().st_size == audit_bytes, "uncommitted audit")
    return expected


def verify_groups(trace, split, identities):
    fingerprint = sha256()
    entities = 0
    cursors = []
    with trace.open("rb") as stream:
        while raw := stream.readline():
            if b'"kind":"reset"' in raw:
                reset = decode(raw)
                episode = reset["episode"]
                names = [v[0] for v in reset["vertices"]]
                group = {episode, *names}
                require(
                    len(group) == len(names) + 1 and not identities.intersection(group),
                    "identity collision",
                )
                identities.update(group)
                entities += len(names)
                fingerprint.update(encode([episode, names]))
            elif b'"kind":"end"' in raw:
                cursors.append((episode, stream.tell()))
    require(
        split
        == dict(
            episodes=len(cursors), entities=entities, sha256=fingerprint.hexdigest()
        ),
        "split fingerprint",
    )
    return cursors
