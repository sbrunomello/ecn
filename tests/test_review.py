from pathlib import Path
from tempfile import TemporaryDirectory
import json
import unittest
from ecn.evaluator.review import review, comparisons
from ecn.evaluator.program import preserve, restore_pair
from ecn.learner.wire import encode
from ecn.evaluator.job import run_job, small_schedule
from ecn.evaluator.supervisor import package


class Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        root = Path(cls.temp.name)
        worker = root / "worker.pyz"
        package(worker)
        cls.source = root / "fixture"
        run_job(worker, "ECN", bytes([21]) * 32, small_schedule(), cls.source)

    def test_lineage_and_strata(self):
        root = self.source
        result = review(root)
        self.assertEqual(result["lineage"][0]["key"], [5, 5, 0, 4])
        self.assertEqual(result["lineage"][0]["matched_events"], 1)
        self.assertEqual(result["lineage"][0]["new_pairs"], 1)
        for phase, groups in result["strata"].items():
            n = {"fit": 256, "inner": 256, "frozen": 32, "adaptive": 512}[phase]
            for group in groups.values():
                self.assertEqual(sum(d["events"] for d in group.values()), n)

    def test_comparisons(self):
        data = json.loads(Path("evidence/goal-02/restricted-methods.json").read_bytes())
        output = comparisons([data["methods"]])
        self.assertEqual(output["frozen"]["B4"]["differences"], [-1.37385753024597])
        self.assertEqual(output["frozen"]["A2"]["median"], 0)
        self.assertEqual(output["adaptive"]["A0"], output["adaptive"]["B1"])
        self.assertRaises(ValueError, comparisons, [])

    def test_corrupt_credit(self):
        source = self.source
        with TemporaryDirectory() as name:
            tmp = Path(name)
            preserve(source, [tmp / "one", tmp / "two"])
            restore_pair(tmp / "one", tmp / "two", tmp / "job")
            path = tmp / "job" / "audit.jsonl"
            rows = list(map(json.loads, path.read_bytes().splitlines()))
            next(row for row in rows if "credit" in row)["credit"][0][1] = 0.25
            path.write_bytes(b"".join(map(encode, rows)))
            with self.assertRaises(ValueError):
                review(tmp / "job")
