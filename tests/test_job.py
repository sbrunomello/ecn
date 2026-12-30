import json
from pathlib import Path
import tempfile
import unittest

from ecn.evaluator.job import run_job, small_schedule, verify_checkpoint, replay_tail
from ecn.evaluator.supervisor import package, Worker
from ecn.evaluator.world import schedule, World
from ecn.evaluator.session import episode, append
from ecn.learner.wire import encode
from ecn.runner import smoke


class Jobs(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.package = self.root / "worker.pyz"
        package(self.package)

    def test_schedule(self):
        records = list(schedule())
        self.assertEqual(len(records), 640)
        self.assertEqual(len({(p, i) for p, i, _ in records}), 640)
        self.assertEqual([p for p, i, m in records].count("fit"), 256)
        self.assertEqual([p for p, i, m in records].count("inner"), 256)
        self.assertEqual([p for p, i, m in records].count("frozen"), 64)
        self.assertEqual([p for p, i, m in records].count("adaptive"), 64)

    def test_job(self):
        out = self.root / "job"
        result = run_job(self.package, "ECN", bytes([21]) * 32, small_schedule(), out)
        reference = smoke("ECN")
        for phase in ("fit", "inner", "frozen", "adaptive"):
            self.assertEqual(
                result["phases"][phase]["trace_sha256"],
                reference[phase]["trace_sha256"],
            )
            self.assertEqual(result["phases"][phase]["loss"], reference[phase]["loss"])
        self.assertEqual(result["splits"]["fit"]["entities"], 128)
        self.assertEqual(result["phases"]["frozen"]["matches"], 1)
        self.assertEqual(len(result["phases"]["fit"]["blocks"]), 1)
        self.assertEqual(result["phases"]["adaptive"]["events"], 512)
        self.assertEqual(len(result["resources"]), 5)
        self.assertEqual(result["status"], "complete")
        work = list(map(json.loads, (out / "work.jsonl").read_bytes().splitlines()))
        self.assertEqual(len(work), 33 * 66)
        self.assertEqual(work[1]["graph_reads"], 4)
        self.assertEqual(work[2]["graph_reads"], 8)
        self.assertEqual(work[2]["kind"], "observed")
        self.assertEqual(json.loads(verify_checkpoint(out))["closed"], True)
        (out / "adaptive-15.json").write_bytes(b"modified")
        with self.assertRaises(ValueError):
            verify_checkpoint(out)

    def test_failed_prefix(self):
        out = self.root / "failed"
        with self.assertRaises(ValueError):
            run_job(self.package, "ECN", bytes([21]) * 32, [("fit", 0, "fit")] * 2, out)
        self.assertEqual(
            json.loads((out / "failure.json").read_bytes())["status"], "failed"
        )
        self.assertTrue((out / "fit.jsonl").is_file())
        self.assertEqual(len((out / "fit.jsonl").read_bytes().splitlines()), 130)
        self.assertEqual(json.loads(verify_checkpoint(out))["closed"], True)

    def test_pending_journal(self):
        out = self.root / "pending"
        seed = bytes([11]) * 32
        run_job(self.package, "ECN", seed, [("fit", 0, "fit")], out)
        world = World(seed)
        world.start("fit", 0)
        reset, events = world.start("fit", 1)
        stimulus = next(events)
        with Worker(self.package, "ECN", "fit", verify_checkpoint(out)) as worker:
            worker.exchange(encode(reset))
            forecast = worker.exchange(encode(stimulus))
            with (out / "fit.jsonl").open("ab") as log:
                append(log, reset)
                append(log, stimulus)
                append(log, json.loads(forecast))
            original = worker.checkpoint()
            worker.abort()
        recovered = replay_tail(out, self.package, seed)
        self.assertEqual(recovered, original)
        with (out / "fit.jsonl").open("ab") as log:
            log.write(b'{"truncated":')
        with self.assertRaises(ValueError):
            replay_tail(out, self.package, seed)

    def test_acknowledged_tail(self):
        seed = bytes([12]) * 32
        out = self.root / "ack"
        run_job(self.package, "B0", seed, [("fit", 0, "fit")], out)
        world = World(seed)
        world.start("fit", 0)
        with Worker(self.package, "B0", "fit", verify_checkpoint(out)) as worker:
            with (out / "fit.jsonl").open("ab") as log:
                episode(world, "fit", 1, worker.exchange, log)
            final = worker.checkpoint()
        self.assertEqual(replay_tail(out, self.package, seed), final)
