"""Operational admission. Private seed material is opened only after all gates pass."""

from datetime import datetime, timezone
import json
from pathlib import Path
from platform import node, win32_ver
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
from .session import episode, append, durable
from .world import World
from .program import run_program
from .storage import STAGING

PLAN_SHA256 = "6b39e460ea9785ffbca5e0bab38770cb5a8d8648778382d1a5eb252057af7497"
SHARED_PLAN = "5425901f4a9daf9dc4c23402e65ea87d3c50d618dcd2691a8f161c76cbf04e72"
ARCHIVES = [Path(r"D:\ECN-archive"), Path(r"D:\ECN-backup")]
PRIVATE = Path(r"D:\ECN-private")
GIB = 1 << 30


def verify_placement(disks, shared=False):
    if shared:
        require(
            len(disks) == 4
            and len(disks[0]) == 1
            and all(d == disks[0] for d in disks),
            "approved single physical disk required",
        )
        return
    require(
        len(disks) == 2 and all(disks) and disks[0].isdisjoint(disks[1]),
        "independent physical disks required",
    )


def verify_alias(traces):
    require(len(traces) == 2 and traces[0] and traces[0] == traces[1], "A0/B1 mismatch")
    return True


def control_fixture(staging, roots=()):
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
                if method == "A0":
                    for root in roots:
                        require(canary(launcher, root), "protected path readable")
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
        require(
            data["capacity_plan_sha256"] in (PLAN_SHA256, SHARED_PLAN),
            "unapproved capacity plan",
        )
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
    if data.get("capacity_plan_sha256") == SHARED_PLAN:
        seed = Path(data["seed_table"])
        roots = [*paths, staging, seed.parent]
        require(roots == [*ARCHIVES, STAGING, PRIVATE], "unapproved shared layout")
        require(
            all(
                p.resolve(strict=True) == p
                and not p.is_junction()
                and not p.is_symlink()
                for p in roots
            )
            and len({p.stat().st_dev for p in roots}) == 1
            and not seed.is_symlink(),
            "invalid shared root",
        )
        require(disk_usage(staging).free >= 40 * GIB, "insufficient combined capacity")
        return dict(data, capacity=16 * GIB, shared=True)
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


def pinned_environment():
    from importlib.metadata import version

    require(win32_ver()[1] == "10.0.19045", "unexpected Windows build")
    root = Path(sys.executable).parent
    files = {
        name: sha256((root / name).read_bytes()).hexdigest()
        for name in ("python.exe", "python314.dll")
    }
    require(
        files
        == {
            "python.exe": "03168c01b7b7491423350e82c26fee71f35b43694d1319d3c668bda6903a0c38",
            "python314.dll": "fde89cdb5c2d08ae65de7ef4abca1876c93ba3796002f5ac0bf7e4d4f5a94da0",
        },
        "interpreter digest mismatch",
    )
    base = Path(__file__).resolve().parents[2]
    plan = base / "specs/goal-02/PILOT_STORAGE.md"
    require(
        sha256(plan.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == SHARED_PLAN,
        "plan digest mismatch",
    )
    lock = base / "evidence/goal-02/plot.lock"
    dependencies = dict(line.split("==") for line in lock.read_text().splitlines())
    require(
        all(version(key) == expected for key, expected in dependencies.items()),
        "plotting lock mismatch",
    )
    from matplotlib.figure import Figure

    Figure().savefig(BytesIO(), format="png")
    return dict(
        runtime=sys.version, windows=win32_ver()[1], files=files, plotting=dependencies
    )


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
    shared = data.get("shared", False)
    roots = [*paths, STAGING, PRIVATE] if shared else paths
    disks = [disk_numbers(path) for path in roots]
    verify_placement(disks, shared)
    environment = pinned_environment() if shared else {}
    alias = control_fixture(Path(data["staging"]), roots if shared else ())
    with TemporaryDirectory(dir=data["staging"]) as temp:
        path = Path(temp) / "journal.jsonl"
        begin = monotonic()
        with durable(path) as log:
            for i in range(512):
                append(log, dict(index=i, data="x" * 240))
        journal_seconds = monotonic() - begin
        require(
            path.read_bytes()
            == b"".join(encode(dict(index=i, data="x" * 240)) for i in range(512)),
            "journal readback",
        )
        require(journal_seconds * 40 < 1800, "forecast barrier throughput")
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
        shared_physical_disk=shared,
        environment=environment,
        journal_writes=512,
        journal_seconds=journal_seconds,
        free_bytes=[disk_usage(path).free for path in paths],
        a0_b1=alias,
        archive_probe_bytes=len(sample),
        archive_probe_seconds=monotonic() - begin,
        elapsed_seconds=monotonic() - started,
        supervisor_cpu=process_time() - cpu,
    )


def prepare_pilot(config, manifest):
    """Publish a commitment before any world is constructed."""
    data = authorize(config, manifest)
    survey = probe(data)
    seed_path = Path(data["seed_table"])
    if data["commitment"] == "draw":
        require(
            seed_path.parent.is_dir()
            and not seed_path.exists()
            and not seed_path.with_suffix(".sha256").exists(),
            "new private table path required",
        )
        table = draw_table(urandom)
        commit(seed_path, table)
        data["commitment"] = sha256(table).hexdigest()
        commit(
            seed_path.with_suffix(".sha256"),
            (data["commitment"] + "\n").encode("ascii"),
        )
    return data, survey


def launch_pilot(config, manifest):
    data, survey = prepare_pilot(config, manifest)
    name = "e01-" + uuid4().hex
    root = Path(data["staging"]) / name
    archives = [Path(path) / name for path in data["archives"]]
    root.mkdir()
    for path in archives:
        path.mkdir()
    worker = root / "worker.pyz"
    package(worker)
    source = Path(__file__).resolve().parents[2]
    version = source / "evidence/goal-02/pilot-build.json"
    build = json.loads(version.read_bytes()) if data.get("shared") else {}
    if build:
        require(
            sha256(worker.read_bytes()).hexdigest() == build["worker_sha256"]
            and all(
                sha256((source / key).read_bytes()).hexdigest() == value
                for key, value in build["sources"].items()
            ),
            "build changed since registration",
        )
    seed_path = Path(data["seed_table"])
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
            protocol="E01-v2.1" if data.get("shared") else "E01-v2",
            run_id=name,
            build=build,
        )
    )
    commit(root / "preflight.json", evidence)
    for path in archives:
        commit(path / "preflight.json", evidence)
        commit(path / "config.json", config.read_bytes())
        commit(path / "worker.pyz", worker.read_bytes())
        if build:
            for name in (
                "specs/goal-02/PILOT_STORAGE.md",
                "specs/goal-01/E01_PROTOCOL.md",
                "evidence/goal-02/plot.lock",
                "evidence/goal-02/environment.lock",
            ):
                commit(path / Path(name).name, (source / name).read_bytes())
        require(
            (path / "preflight.json").read_bytes() == evidence
            and (path / "worker.pyz").read_bytes() == worker.read_bytes(),
            "metadata readback",
        )
    for path in archives:
        private = path / "private"
        private.mkdir()
        commit(private / "seeds.tsv", table)
        require(
            (private / "seeds.tsv").read_bytes() == table, "private restore failure"
        )
    print("Pilot seed commitment", data["commitment"], flush=True)
    print("Pilot run directory", root, flush=True)
    from .windows import supervisor_limits

    with supervisor_limits() as learner_cpu:
        run_program(root, worker, masters, archives, learner_cpu, data["capacity"])
    return root
