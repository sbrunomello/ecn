from pathlib import Path
import json
from tempfile import TemporaryDirectory
import unittest

from ecn.evaluator.audit import check_job, planned
from ecn.evaluator.job import run_job
from ecn.evaluator.supervisor import package
from ecn.evaluator.program import preserve, restore_pair
from ecn.learner.wire import encode
from ecn.evaluator.b4_audit import verify_b4


class Audit(unittest.TestCase):
    def test_b4_selection_replay(self):
        with TemporaryDirectory() as root:
            base = Path(root)
            worker = base / "worker.pyz"
            package(worker)
            source = base / "B4"
            run_job(
                worker,
                "B4",
                bytes([14]) * 32,
                [
                    ("fit", 0, "fit"),
                    ("inner", 0, "inner"),
                    ("fit", 1, "fit"),
                    ("inner", 1, "inner"),
                    ("frozen", 0, "frozen"),
                    ("adaptive", 0, "fit"),
                ],
                source,
            )
            self.assertEqual(verify_b4(source), 24)
            path = source / "fit-0.json"
            state = json.loads(path.read_bytes())
            state["state"]["selectors"][0] = [-1, 4]
            path.write_bytes(encode(state))
            with self.assertRaises(ValueError):
                verify_b4(source)

    def test_ledger(self):
        rows = planned()
        self.assertEqual(len(rows), 96)
        self.assertEqual(len({row["physical"] for row in rows}), 92)
        self.assertEqual(len([r for r in rows if r["alias"]]), 4)
        self.assertEqual({row["status"] for row in rows}, {"unstarted"})

    def test_verify(self):
        with TemporaryDirectory() as root:
            base = Path(root)
            worker = base / "worker.pyz"
            package(worker)
            out = base / "job"
            result = run_job(worker, "B0", bytes([14]) * 32, [("fit", 0, "fit")], out)
            self.assertEqual(check_job(out), result["phases"])
            target = out / "fit.jsonl"
            target.write_bytes(
                target.read_bytes().replace(b'"opcode":0', b'"opcode":1')
            )
            with self.assertRaises(ValueError):
                check_job(out)

    def test_restore_each_replica(self):
        with TemporaryDirectory() as root:
            base = Path(root)
            job = base / "source"
            job.mkdir()
            (job / "trace").write_bytes(b"fixture")
            first, second = base / "first", base / "second"
            preserve(job, [first, second])
            restore_pair(first, second, base / "output")
            (second / "trace.000000").write_bytes(b"altered")
            with self.assertRaises(ValueError):
                restore_pair(first, second, base / "bad")

    def test_split_forgery(self):
        with TemporaryDirectory() as root:
            base = Path(root)
            worker = base / "worker.pyz"
            package(worker)
            out = base / "job"
            result = run_job(worker, "B0", bytes([14]) * 32, [("fit", 0, "fit")], out)
            result["splits"]["fit"]["sha256"] = "0" * 64
            (out / "summary.json").write_bytes(encode(result))
            with self.assertRaises(ValueError):
                check_job(out)

    def test_checkpoint_cursor(self):
        with TemporaryDirectory() as root:
            base = Path(root)
            worker = base / "worker.pyz"
            package(worker)
            out = base / "job"
            run_job(worker, "B0", bytes([14]) * 32, [("fit", 0, "fit")], out)
            path = out / "checkpoints.jsonl"
            record = json.loads(path.read_bytes())
            record["journal_bytes"] -= 1
            path.write_bytes(encode(record))
            with self.assertRaises(ValueError):
                check_job(out)
