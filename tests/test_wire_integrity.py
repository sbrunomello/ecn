import unittest
from ecn.learner.wire import decode, encode
from ecn.learner.kernel import Kernel

BASE = dict(episode="ab", version=1)
RESET = dict(BASE, kind="reset", vertices=[["a", 0, 0], ["b", 1, 1]], edges=[])
STIMULUS = dict(
    BASE, kind="stimulus", step=0, revision=0, actor="a", target="b", opcode=1
)
OBSERVED = dict(BASE, kind="observed", step=0, revision=0, post_revision=1, edits=[])


class WireIntegrity(unittest.TestCase):
    def test_invalid_matrix(self):
        for msg in (
            RESET,
            STIMULUS,
            OBSERVED,
            dict(BASE, kind="end"),
            dict(BASE, kind="ack", step=0, revision=1, knowledge=0),
            dict(
                BASE,
                kind="forecast",
                step=0,
                revision=0,
                checkpoint=0,
                probabilities=[0.2] * 5,
            ),
        ):
            self.assertEqual(decode(encode(msg)), msg)
            for field in ("seed", "rule", "answer", "future"):
                with self.assertRaises(ValueError):
                    decode(encode(dict(msg, **{field: 0})))
            for key in msg:
                with self.assertRaises(ValueError):
                    decode(encode({k: v for k, v in msg.items() if k != key}))
        for msg in (
            dict(RESET, vertices=[["a", 0, 0]] * 2),
            dict(RESET, edges=[["a", "a"]]),
            dict(STIMULUS, actor="b"),
            dict(STIMULUS, revision=1),
            dict(OBSERVED, post_revision=2),
            dict(OBSERVED, edits=None),
            dict(OBSERVED, edits=[["edge", "a", "a", 0, 1]]),
            dict(OBSERVED, edits=[["bit", "a", True, 0]]),
            dict(OBSERVED, edits=[["bit", "a", 1, 1]]),
            dict(OBSERVED, edits=[["edge", "a", "b", 1, 0]] * 2),
            dict(BASE, kind="ack", step=0, revision=0, knowledge=0),
        ):
            with self.subTest(msg=msg), self.assertRaises(ValueError):
                decode(encode(msg))

    def test_boundaries(self):
        for message, limit in ((dict(BASE, kind="end"), 65536), (RESET, 1 << 20)):
            raw = encode(message)
            full = raw[:-1] + b" " * (limit - len(raw)) + b"\n"
            self.assertEqual(decode(full), message)
            with self.assertRaises(ValueError):
                decode(full + b" ")
            with self.assertRaises(ValueError):
                decode(b" " + full)
        for raw in (
            b'{"version":1,"kind":"end","episode":"a","episode":"b"}\n',
            b'{"version":1,"kind":"forecast","episode":"a","checkpoint":0,"step":0,"revision":0,"probabilities":[0.2,0.2,0.2,0.2,NaN]}\n',
        ):
            with self.assertRaises(ValueError):
                decode(raw)

    def test_atomic_rejection(self):
        k = Kernel("ECN", "fit")
        k.receive(encode(RESET))
        for msg in (
            dict(BASE, kind="end"),
            dict(STIMULUS, step=1, revision=1),
            OBSERVED,
        ):
            before = k.checkpoint()
            with self.assertRaises(ValueError):
                k.receive(encode(msg))
            self.assertEqual(before, k.checkpoint())
        k.receive(encode(STIMULUS))
        for msg in (
            dict(STIMULUS, opcode=3),
            dict(OBSERVED, edits=[["bit", "b", 0, 1]]),
            dict(OBSERVED, edits=[["edge", "a", "c", 0, 1]]),
        ):
            before = k.checkpoint()
            with self.assertRaises(ValueError):
                k.receive(encode(msg))
            self.assertEqual(before, k.checkpoint())
        ack = k.receive(encode(OBSERVED))
        self.assertEqual(ack, k.receive(encode(OBSERVED)))
        self.assertEqual(k.graph.revision, 1)
