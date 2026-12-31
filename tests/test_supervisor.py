import json
import sys
from ecn.evaluator.storage import Scratch
import unittest
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

from ecn.evaluator.supervisor import Worker, package
from ecn.evaluator.session import episode
from ecn.evaluator.world import World
from ecn.learner.kernel import Kernel
from ecn.learner.wire import encode


class Supervisor(unittest.TestCase):
    def setUp(self):
        root = Scratch()
        self.addCleanup(root.cleanup)
        self.path = Path(root.name) / "worker.pyz"
        package(self.path)

    def test_package(self):
        with ZipFile(self.path) as archive:
            self.assertTrue(
                all(
                    info.date_time == (1980, 1, 1, 0, 0, 0)
                    for info in archive.infolist()
                )
            )
            self.assertFalse(any("evaluator" in name for name in archive.namelist()))
            self.assertNotIn("ecn/runner.py", archive.namelist())
        second = self.path.with_name("second.pyz")
        package(second)
        self.assertEqual(self.path.read_bytes(), second.read_bytes())

    def test_process_recovery(self):
        world = World(bytes([9]) * 32)
        log = BytesIO()
        with Worker(self.path, "ECN", "fit") as worker:
            episode(world, "fit", 0, worker.exchange, log)
            checkpoint = worker.checkpoint()
        self.assertEqual(len(worker.audit), 64)
        with Worker(self.path, "ECN", "fit", checkpoint) as worker:
            episode(world, "fit", 1, worker.exchange, log)
            final = worker.checkpoint()
        reference = BytesIO()
        model = Kernel("ECN", "fit")
        world = World(bytes([9]) * 32)
        for i in range(2):
            episode(world, "fit", i, model.receive, reference)
        self.assertEqual(log.getvalue(), reference.getvalue())
        self.assertEqual(final, model.checkpoint())
        with self.assertRaises(ValueError):
            with Worker(self.path, "B1", "fit", checkpoint):
                pass

    def test_pending(self):
        reset, events = World(bytes([3]) * 32).start("fit", 0)
        stimulus = encode(next(events))
        with Worker(self.path, "ECN", "fit") as worker:
            worker.exchange(encode(reset))
            forecast = worker.exchange(stimulus)
            checkpoint = worker.checkpoint()
            worker.abort()
        with Worker(self.path, "ECN", "fit", checkpoint) as worker:
            self.assertEqual(forecast, worker.exchange(stimulus))
            observed = encode(next(events)[1])
            self.assertEqual(worker.exchange(observed), worker.exchange(observed))
            self.assertEqual(json.loads(worker.checkpoint())["graph"][2], 1)
            worker.abort()

    def test_deadline(self):
        with self.assertRaises(TimeoutError):
            with Worker(self.path, "B0", "fit", seconds=0):
                pass

    def test_late_feedback_rejected(self):
        reset, events = World(bytes([9]) * 32).start("fit", 0)
        next(events)
        observed = next(events)[1]
        with self.assertRaises(ValueError):
            with Worker(self.path, "ECN", "fit") as worker:
                worker.exchange(encode(reset))
                worker.exchange(encode(observed))

    @unittest.skipUnless(sys.platform == "win32", "Windows job object")
    def test_process_limits(self):
        with Worker(self.path, "ECN", "fit") as worker:
            episode(World(bytes([9]) * 32), "fit", 0, worker.exchange, BytesIO())
            self.assertEqual(worker.resources()["cpus"], 1)
        self.assertGreater(worker.usage["learner_rss"], 0)
        self.assertGreater(worker.usage["learner_cpu"], 0)
        self.assertLessEqual(worker.usage["learner_rss"], 2**29)
