import json
import unittest
from io import BytesIO
from ecn.evaluator.session import episode
from ecn.evaluator.world import World
from ecn.learner.kernel import Kernel


class Integration(unittest.TestCase):
    def trace(self, method, rename=False, restart=False):
        world = World(bytes([21]) * 32, rename)
        kernel = Kernel(method, "fit")
        log = BytesIO()
        for phase in ("fit", "inner", "frozen"):
            kernel.set_phase(phase)
            before = kernel.knowledge()
            for i in range(8):
                episode(world, phase, i, kernel.receive, log)
                if restart:
                    kernel = Kernel.restore(kernel.checkpoint())
            if phase == "frozen":
                self.assertEqual(before, kernel.knowledge())
        return log.getvalue(), kernel.knowledge()

    def test_scan_and_restart(self):
        original = self.trace("ECN")
        self.assertEqual(original, self.trace("ECN", restart=True))
        self.assertEqual(original, self.trace("A2"))
        renamed = self.trace("ECN", rename=True)
        for left, right in zip(
            *[trace[0].splitlines() for trace in (original, renamed)], strict=True
        ):
            a, b = json.loads(left), json.loads(right)
            self.assertEqual(a["kind"], b["kind"])
            if a["kind"] == "forecast":
                self.assertEqual(a["probabilities"], b["probabilities"])
        expected = json.loads(original[1])
        for entry in expected["origin"]:
            token, step = entry[1].split("/")
            entry[1] = f"{int(token, 16) ^ 1:032x}/{step}"
        self.assertEqual(expected, json.loads(renamed[1]))

    def test_controls(self):
        self.assertEqual(self.trace("B1")[0], self.trace("A0")[0])
        for method in ("B2", "B3", "B4", "A1", "A3", "A4"):
            self.assertEqual(self.trace(method), self.trace(method, restart=True))
