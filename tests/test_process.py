import subprocess
import sys
import unittest
from io import BytesIO

from ecn.evaluator.session import episode
from ecn.evaluator.world import World
from ecn.learner.kernel import Kernel


class Process(unittest.TestCase):
    def test_pipe(self):
        args = [sys.executable, "-S", "-m", "ecn.learner.worker", "B0", "fit"]
        with subprocess.Popen(
            args, stdin=subprocess.PIPE, stdout=subprocess.PIPE
        ) as worker:

            def exchange(raw):
                worker.stdin.write(raw)
                worker.stdin.flush()
                return worker.stdout.readline() if b'"step"' in raw else b""

            trace = BytesIO()
            episode(World(bytes([7]) * 32), "fit", 0, exchange, trace)
            worker.stdin.close()
            self.assertEqual(worker.wait(timeout=5), 0)
        reference = BytesIO()
        episode(
            World(bytes([7]) * 32), "fit", 0, Kernel("B0", "fit").receive, reference
        )
        self.assertEqual(trace.getvalue(), reference.getvalue())
