import unittest
from hashlib import sha256
from io import BytesIO

from ecn.evaluator.world import World, Stream, schedule
from ecn.evaluator.session import episode
from ecn.learner.kernel import Kernel
from ecn.learner.wire import encode


class Sequence(unittest.TestCase):
    def test_golden(self):
        stream = Stream(bytes(32), "rules")
        self.assertEqual(
            [stream.word() for _ in range(3)], [860757210, 1435248923, 908714333]
        )
        self.assertEqual(World(bytes(32)).rules[0], (0, 1, 2))
        self.assertEqual(len(list(schedule())), 640)

    def test_reproducible(self):
        def run():
            world = World(bytes([9]) * 32)
            log = BytesIO()
            kernel = Kernel("B0", "fit")
            episode(world, "fit", 0, kernel.receive, log)
            self.assertEqual(kernel.graph.revision, 32)
            self.assertEqual(len(log.getvalue().splitlines()), 130)
            return sha256(log.getvalue()).digest()

        self.assertEqual(run(), run())

    def test_barrier(self):
        log = BytesIO()
        kernel = Kernel("B0", "fit")

        def fail(raw):
            if b"stimulus" in raw:
                return b"{}\n"
            return kernel.receive(raw)

        with self.assertRaises(ValueError):
            episode(World(bytes([8]) * 32), "fit", 0, fail, log)
        self.assertEqual(kernel.graph.revision, 0)
        self.assertNotIn(b"observed", log.getvalue())

    def test_replay(self):
        k = Kernel("B0", "fit")
        base = dict(episode="e", version=1)
        k.receive(
            encode(
                dict(base, kind="reset", vertices=[["a", 0, 0], ["b", 0, 0]], edges=[])
            )
        )
        s = encode(
            dict(
                base,
                kind="stimulus",
                step=0,
                revision=0,
                opcode=0,
                actor="a",
                target="b",
            )
        )
        o = dict(base, kind="observed", step=0, revision=0, post_revision=1, edits=[])
        with self.assertRaises(ValueError):
            k.receive(encode(o))
        forecast = k.receive(s)
        k = Kernel.restore(k.checkpoint())
        self.assertEqual(k.receive(s), forecast)
        ack = k.receive(encode(o))
        k = Kernel.restore(k.checkpoint())
        self.assertEqual(k.receive(encode(o)), ack)
        self.assertEqual(k.graph.revision, 1)
        with self.assertRaises(ValueError):
            k.receive(encode(dict(o, edits=[["bit", "a", 0, 1]])))
