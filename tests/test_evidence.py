import json
import tempfile
import unittest
from io import BytesIO
from pathlib import Path

from ecn.analysis import reproduce, decisions
from ecn.evaluator.archive import archive, restore
from ecn.evaluator.budget import ledger, check
from ecn.evaluator.diagnostics import project, shuffled_loss
from ecn.evaluator.session import episode
from ecn.evaluator.world import World
from ecn.learner.kernel import Kernel


class Evidence(unittest.TestCase):
    def test_projections_and_shuffle(self):
        actual = {k: 1 for k in ledger().values() if k.startswith("pilot/")}
        self.assertEqual(
            project(actual, 0, 436), dict(spent=92, central=412, stress=492, fits=False)
        )
        actual.popitem()
        with self.assertRaises(ValueError):
            project(actual, 0, 436)
        labels = list(range(5))
        p = [[0.2] * 5] * 5
        self.assertAlmostEqual(shuffled_loss(bytes(32), p, labels), 2.321928094887362)
        self.assertEqual(labels, list(range(5)))

    def test_reproduce(self):
        log = BytesIO()
        episode(World(bytes([7]) * 32), "fit", 0, Kernel("B0", "fit").receive, log)
        rows = log.getvalue().splitlines()
        result = reproduce(rows)
        self.assertEqual(result["events"], 32)
        self.assertEqual(
            result["loss"],
            sum(json.loads(r)["loss"] for r in rows if b'"loss"' in r) / 32,
        )
        rows[3] = rows[3].replace(b'"loss":', b'"loss":1')
        with self.assertRaises(ValueError):
            reproduce(rows)
        with self.assertRaises(ValueError):
            reproduce(rows[:4])

    def test_decisions(self):
        vectors = {f"B{i}": [0.1] * 32 for i in range(5)}
        vectors["B4"] = [0.05] * 9 + [0.1] * 23
        result = decisions(vectors, 24, [0.1] * 32, [0.1] * 32)
        self.assertTrue(result["discovery"])
        self.assertFalse(result["superiority"])
        self.assertEqual(result["comparisons"]["B4"]["bound"], 0.05)
        vectors["B4"][8] = 0.1
        result = decisions(vectors, 24, [0.1] * 32, [0.1] * 32)
        self.assertTrue(result["superiority"])
        self.assertAlmostEqual(
            result["comparisons"]["B4"]["adjusted"], 0.01750091672874987
        )
        vectors["B0"].pop()
        with self.assertRaises(ValueError):
            decisions(vectors, 24, [0.1] * 32, [0.1] * 32)

    def test_archive(self):
        with tempfile.TemporaryDirectory() as root:
            paths = [Path(root) / name for name in ("one", "two")]
            data = b"fixture\n" * 500
            record = archive(data, paths, "fixture")
            for path in paths:
                self.assertEqual(restore(path, record), data)
            (paths[1] / "fixture").write_bytes(b"tamper")
            with self.assertRaises(ValueError):
                restore(paths[1], record)

    def test_budget(self):
        jobs = ledger()
        self.assertEqual(len(jobs), 448)
        self.assertEqual(len(set(jobs.values())), 412)
        self.assertEqual(
            len({v for k, v in jobs.items() if k.startswith("pilot/")}), 92
        )
        for resource, limit in [
            ("learner_rss", 2**29),
            ("supervisor_rss", 2**30),
            ("evidence", 2**30),
            ("learner_wall", 1800),
            ("job_wall", 3600),
            ("supervisor_cpu", 1800),
        ]:
            check(**{resource: limit})
            with self.assertRaises(TimeoutError):
                check(**{resource: limit + 1})
