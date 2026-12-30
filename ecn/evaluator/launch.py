"""Operational admission. Private seed material is opened only after all gates pass."""

from datetime import datetime, timezone
import json
from pathlib import Path
from platform import node
from shutil import disk_usage
import sys
from tempfile import TemporaryDirectory
from uuid import uuid4
from hashlib import sha256
from os import urandom
from time import monotonic, process_time
from io import BytesIO

from ecn.learner.wire import encode, require, unique
from .archive import archive, restore
from .job import commit
from .manifest import load_pilot, draw_table
from .preflight import canary
from .supervisor import package, Worker
from .session import episode
from .world import World
from .program import run_program

PLAN_SHA256 = "6b39e460ea9785ffbca5e0bab38770cb5a8d8648778382d1a5eb252057af7497"


def verify_placement(disks):
    require(
        len(disks) == 2 and all(disks) and disks[0].isdisjoint(disks[1]),
        "independent physical disks required",
    )


def verify_alias(traces):
    require(len(traces) == 2 and traces[0] and traces[0] == traces[1], "A0/B1 mismatch")
    return True


def control_fixture(staging):
    from .container import AppContainer
    from .windows import supervisor_limits

    traces = []
    costs = []
    with TemporaryDirectory(dir=staging) as temp, supervisor_limits() as cpu:
        worker = Path(temp) / "worker.pyz"
        package(worker)
        for method in ("A0", "B1"):
            log = BytesIO()
            with AppContainer(cpu) as launcher:
                require(canary(launcher), "private-file access")
                with Worker(worker, method, "fit", launcher=launcher) as process:
                    episode(World(bytes([21]) * 32), "fit", 0, process.exchange, log)
                costs.append(process.usage)
            traces.append(log.getvalue())
    verify_alias(traces)
    return dict(trace_sha256=sha256(traces[0]).hexdigest(), events=32, resources=costs)


def authorize(config, manifest):
    require(
        config and manifest and config.is_file() and manifest.is_file(),
        "owner-approved host and archive manifest required",
    )
    profile = json.loads(config.read_bytes(), object_pairs_hook=unique)
    require(
        sha256(encode(profile)).hexdigest()
        == "bca895c27dc54a97b024a395fd4a30b3e586691201f247b9cda94a9bc95283ff",
        "profile mismatch",
    )
    data = json.loads(manifest.read_bytes(), object_pairs_hook=unique)
    fields = {
        "owner",
        "approval",
        "host",
        "backend",
        "staging",
        "archives",
        "reservations",
        "seed_table",
        "commitment",
    }
    require(
        type(data) is dict
        and fields <= data.keys() <= fields | {"capacity_plan_sha256"},
        "incomplete owner authorization",
    )
    if "capacity_plan_sha256" in data:
        require(data["capacity_plan_sha256"] == PLAN_SHA256, "unapproved capacity plan")
        profile["archive_bytes_each"] = 16 << 30
    require(
        all(
            type(data[k]) is str and data[k].strip()
            for k in fields - {"archives", "reservations"}
        )
    )
    require(
        data["host"] == node() and data["backend"] == "AppContainer", "unapproved host"
    )
    require(
        sys.platform == "win32" and sys.version_info[:3] == (3, 14, 6),
        "runtime mismatch",
    )
    require(
        data["commitment"] == "draw"
        or len(data["commitment"]) == 64
        and all(c in "0123456789abcdef" for c in data["commitment"]),
        "invalid commitment",
    )
    for field in ("archives", "reservations"):
        values = data[field]
        require(
            type(values) is list
            and len(values) == 2
            and all(type(v) is str and v.strip() for v in values)
            and values[0] != values[1],
            "two reservations required",
        )
    paths = [Path(value) for value in data["archives"]]
    staging = Path(data["staging"])
    require(
        all(p.is_absolute() and p.is_dir() for p in [*paths, staging]),
        "invalid storage paths",
    )
    require(Path(data["seed_table"]).is_absolute(), "absolute seed path required")
    require(
        paths[0].stat().st_dev != paths[1].stat().st_dev,
        "independent archives required",
    )
    for path in paths:
        minimum = profile["archive_bytes_each"]
        if path.stat().st_dev == staging.stat().st_dev:
            minimum += profile["staging_bytes"]
        require(disk_usage(path).free >= minimum, "insufficient archive capacity")
    require(
        disk_usage(staging).free >= profile["staging_bytes"], "insufficient staging"
    )
    return dict(data, capacity=profile["archive_bytes_each"])


def probe(data):
    from .windows import host_resources, disk_numbers

    started = monotonic()
    cpu = process_time()
    host = host_resources()
    require(
        host["available_bytes"] >= 2 << 30 and host["logical_cpus"] >= 2,
        "host capacity",
    )
    paths = [Path(p) for p in data["archives"]]
    disks = [disk_numbers(path) for path in paths]
    verify_placement(disks)
    alias = control_fixture(Path(data["staging"]))
    with (
        TemporaryDirectory(dir=paths[0]) as first,
        TemporaryDirectory(dir=paths[1]) as second,
    ):
        roots = [Path(first), Path(second)]
        sample = b"ECN preflight\n" * 65536
        begin = monotonic()
        record = archive(sample, roots, "probe")
        require(
            all(restore(path, record) == sample for path in roots), "restore failure"
        )
    return dict(
        host,
        private_read="denied",
        token="AppContainer",
        capabilities=0,
        restore="verified",
        physical_disks=[sorted(group) for group in disks],
        free_bytes=[disk_usage(path).free for path in paths],
        a0_b1=alias,
        archive_probe_bytes=len(sample),
        archive_probe_seconds=monotonic() - begin,
        elapsed_seconds=monotonic() - started,
        supervisor_cpu=process_time() - cpu,
    )


def launch_pilot(config, manifest):
    data = authorize(config, manifest)
    survey = probe(data)
    name = "e01-" + uuid4().hex
    root = Path(data["staging"]) / name
    archives = [Path(path) / name for path in data["archives"]]
    root.mkdir()
    for path in archives:
        path.mkdir()
    worker = root / "worker.pyz"
    package(worker)
    seed_path = Path(data["seed_table"])
    if data["commitment"] == "draw":
        require(
            seed_path.parent.is_dir() and not seed_path.exists(),
            "new private table path required",
        )
        table = draw_table(urandom)
        commit(seed_path, table)
        data["commitment"] = sha256(table).hexdigest()
    table = seed_path.read_bytes()
    masters = load_pilot(table, data["commitment"])
    evidence = encode(
        dict(
            utc=datetime.now(timezone.utc).isoformat(),
            owner=data["owner"],
            authorization=data["approval"],
            reservations=data["reservations"],
            capacity=data["capacity"],
            capacity_plan_sha256=data.get("capacity_plan_sha256"),
            host=data["host"],
            survey=survey,
            config_sha256=sha256(config.read_bytes()).hexdigest(),
            package_sha256=sha256(worker.read_bytes()).hexdigest(),
            commitment=data["commitment"],
        )
    )
    commit(root / "preflight.json", evidence)
    for path in archives:
        commit(path / "preflight.json", evidence)
        commit(path / "config.json", config.read_bytes())
        commit(path / "worker.pyz", worker.read_bytes())
    for path in archives:
        private = path / "private"
        private.mkdir()
        commit(private / "seeds.tsv", table)
        require(
            (private / "seeds.tsv").read_bytes() == table, "private restore failure"
        )
    print("Pilot seed commitment", data["commitment"], flush=True)
    from .windows import supervisor_limits

    with supervisor_limits() as learner_cpu:
        run_program(root, worker, masters, archives, learner_cpu, data["capacity"])
    return root
