from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from ecn.evaluator.audit import check_job, planned
from ecn.evaluator.job import run_job
from ecn.evaluator.supervisor import package


class Audit(unittest.TestCase):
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
