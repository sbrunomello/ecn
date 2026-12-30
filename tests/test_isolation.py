import sys
import unittest
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

from ecn.evaluator.session import episode
from ecn.evaluator.world import World
from ecn.evaluator.supervisor import Worker, package
from ecn.learner.kernel import Kernel


@unittest.skipUnless(sys.platform == "win32", "Windows AppContainer")
class Isolation(unittest.TestCase):
    def test_separate_cpus(self):
        from ecn.evaluator.container import AppContainer
        from ecn.evaluator.windows import supervisor_limits, mask, current

        before = mask(current())
        if before.bit_count() < 2:
            self.skipTest("requires two logical CPUs")
        with TemporaryDirectory() as root, supervisor_limits() as cpu:
            source = Path(root) / "worker.pyz"
            package(source)
            with (
                AppContainer(cpu) as launcher,
                Worker(source, "B0", "fit", launcher=launcher) as worker,
            ):
                self.assertEqual(mask(worker.process._handle), cpu)
                self.assertEqual(mask(current()).bit_count(), 1)
                self.assertEqual(mask(current()) & cpu, 0)
        self.assertEqual(mask(current()), before)

    def test_restricted_episode(self):
        from ecn.evaluator.container import AppContainer
        from ecn.evaluator.preflight import canary

        with TemporaryDirectory() as root:
            source = Path(root) / "worker.pyz"
            package(source)
            with AppContainer() as launcher:
                self.assertTrue(canary(launcher))
                log = BytesIO()
                with Worker(source, "B0", "fit", launcher=launcher) as worker:
                    episode(World(bytes([7]) * 32), "fit", 0, worker.exchange, log)
                expected = BytesIO()
                episode(
                    World(bytes([7]) * 32),
                    "fit",
                    0,
                    Kernel("B0", "fit").receive,
                    expected,
                )
                self.assertEqual(log.getvalue(), expected.getvalue())
