from pathlib import Path
import tempfile
import unittest
from ecn.evaluator.diagnostics import locality
from ecn.evaluator.supervisor import package
from ecn.evaluator.world import micro_schedule
from ecn.learner.kernel import Kernel


class Locality(unittest.TestCase):
    def test_cells(self):
        plan = list(micro_schedule())
        self.assertEqual([i for i, *_ in plan], list(range(96)))
        self.assertEqual(plan[0][3], ("ECN", "A2"))
        self.assertEqual(plan[1][3], ("A2", "ECN"))
        self.assertEqual(plan[-1][1:3], (128, 4))
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "worker.pyz"
            package(path)
            result = locality(
                path, bytes([9]) * 32, Kernel("ECN", "fit").checkpoint(), plan[:2]
            )
            self.assertEqual(result[0]["trace_sha256"], result[1]["trace_sha256"])
            self.assertEqual(result[0]["events"], 64)
            self.assertEqual(result[1]["events"], 64)
            self.assertLess(result[0]["graph_reads"], result[1]["graph_reads"])
