import unittest
from io import BytesIO
from ecn.runner import smoke
from ecn.evaluator.world import World
from ecn.evaluator.session import episode
from ecn.learner.kernel import Kernel


class Runner(unittest.TestCase):
    def test_smoke(self):
        result = smoke("ECN")
        self.assertEqual(result["frozen"]["events"], 32)
        self.assertEqual(result["adaptive"]["events"], 512)
        self.assertEqual(result["fit"]["events"], 256)
        self.assertEqual(result["inner"]["events"], 256)

    def test_pending_and_promotion(self):
        world = World(bytes([21]) * 32)
        kernel = Kernel("ECN", "fit")
        log = BytesIO()
        for i in range(8):
            episode(world, "fit", i, kernel.receive, log)
        kernel.set_phase("inner")
        for i in range(7):
            episode(world, "inner", i, kernel.receive, log)
        self.assertIsNotNone(kernel.model.shadow)

        def restart(raw):
            nonlocal kernel
            if b'"step":31' in raw and b"observed" in raw:
                checkpoint = kernel.checkpoint()
                result = kernel.receive(raw)
                after = kernel.checkpoint()
                kernel = Kernel.restore(checkpoint)
                self.assertEqual(result, kernel.receive(raw))
                self.assertEqual(after, kernel.checkpoint())
                return result
            return kernel.receive(raw)

        episode(world, "inner", 7, restart, log)
        self.assertEqual(len(kernel.model.active), 1)
