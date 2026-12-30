import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from ecn.evaluator.program import (
    groups,
    run_matrix,
    preserve,
    verify_rename,
    project_program,
    restore_job,
    check_reservation,
)
from ecn.evaluator.audit import planned
from ecn.evaluator.job import run_job
from ecn.evaluator.supervisor import package


class Program(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)

    def test_matrix(self):
        work = list(groups())
        self.assertEqual(len(work), 68)
        self.assertEqual(
            {x for pair in work for x in pair}, {r["physical"] for r in planned()}
        )
        self.assertEqual(sum(len(pair) == 2 for pair in work), 24)
        self.assertEqual(sum(len(pair) for pair in work), 92)
        seen = []

        def fixture(pair):
            seen.extend(pair)
            return {key: dict(status="complete", cpu=1) for key in pair}

        records = run_matrix(self.base, fixture)
        self.assertEqual(len(seen), len(set(seen)))
        self.assertEqual(sum(r["status"] == "complete" for r in records), 96)
        self.assertEqual(sum(r["cpu"] for r in records if not r["alias"]), 92)

    def test_projection(self):
        def fixture(pair):
            return {
                key: dict(
                    status="complete",
                    learner_cpu=1,
                    supervisor_cpu=2,
                    elapsed_seconds=7,
                    raw_bytes=100,
                    stored_bytes=50,
                )
                for key in pair
            }

        rows = run_matrix(self.base, fixture)
        totals = project_program(rows)
        self.assertEqual(totals["raw_bytes"]["spent"], 9200)
        self.assertEqual(totals["core_seconds"]["spent"], 276)
        self.assertEqual(totals["stored_bytes"]["central"], 20600)
        self.assertEqual(totals["retained_bytes"]["central"], 41200)
        rows[-1]["status"] = "failed"
        with self.assertRaises(ValueError):
            project_program(rows)

    def test_capacity_stop(self):
        gib = 1 << 30
        check_reservation(16 * gib, 10 * gib, 10 * gib, 2)
        with self.assertRaisesRegex(ValueError, "capacity"):
            check_reservation(16 * gib, 10 * gib + 1, 10 * gib, 2)
        with self.assertRaisesRegex(ValueError, "capacity"):
            check_reservation(16 * gib, 10 * gib, 10 * gib + 1, 2)

    def test_capacity_stop_before_start_preserves_unstarted_ids(self):
        def reserve(count):
            check_reservation(16 << 30, 12 << 30, 0, count)

        with self.assertRaisesRegex(ValueError, "capacity"):
            run_matrix(self.base, self.fail, reserve)
        rows = [
            json.loads(line)
            for line in (self.base / "executions.jsonl").read_bytes().splitlines()
        ]
        self.assertEqual(len(rows), 96)
        self.assertTrue(all(row["status"] == "unstarted" for row in rows))
        stop = json.loads((self.base / "progress.jsonl").read_bytes())
        self.assertEqual(stop["status"], "unstarted")
        self.assertIn("capacity", stop["reason"])

    def test_failed_prefix(self):
        def fixture(pair):
            if pair[0].endswith("B1"):
                raise TimeoutError("fixture")
            return {key: dict(status="complete") for key in pair}

        with self.assertRaises(TimeoutError):
            run_matrix(self.base, fixture)
        rows = [
            json.loads(r)
            for r in (self.base / "executions.jsonl").read_bytes().splitlines()
        ]
        self.assertEqual(len(rows), 96)
        self.assertEqual(sum(r["status"] == "failed" for r in rows), 2)
        self.assertEqual(sum(r["status"] == "unstarted" for r in rows), 92)

    def test_preservation(self):
        job = self.base / "job"
        job.mkdir()
        (job / "prefix.jsonl").write_bytes(b"example\n" * 300)
        roots = [self.base / "a", self.base / "b"]
        result = preserve(job, roots)
        self.assertEqual(result["raw_bytes"], 2400)
        self.assertLess(result["stored_bytes"], 2400)
        self.assertEqual(
            (roots[0] / "storage.json").read_bytes(),
            (roots[1] / "storage.json").read_bytes(),
        )
        with self.assertRaises(FileExistsError):
            preserve(job, roots)
        output = self.base / "restored"
        restore_job(roots[0], output)
        self.assertEqual(
            (output / "prefix.jsonl").read_bytes(), (job / "prefix.jsonl").read_bytes()
        )
        (roots[1] / "prefix.jsonl.000000").write_bytes(b"broken")
        with self.assertRaises(ValueError):
            restore_job(roots[1], self.base / "damaged")

    def test_rename(self):
        worker = self.base / "worker.pyz"
        package(worker)
        for rename in (False, True):
            run_job(
                worker,
                "ECN",
                bytes([17]) * 32,
                [("fit", 0, "fit")],
                self.base / str(rename),
                rename,
            )
        verify_rename(self.base / "False", self.base / "True")
        p = self.base / "True" / "fit.jsonl"
        p.write_bytes(p.read_bytes().replace(b'"opcode":0', b'"opcode":1'))
        with self.assertRaises(ValueError):
            verify_rename(self.base / "False", self.base / "True")
