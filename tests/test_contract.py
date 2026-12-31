import itertools
import unittest

from ecn.learner.graph import Graph
from ecn.learner.wire import decode, encode, probabilities
from ecn.evaluator.oracle import Oracle


class Contract(unittest.TestCase):
    def test_all_coordinates_and_renaming(self):
        for f in itertools.product(range(2), repeat=6):
            for x, y in [("a", "b"), ("b", "a")]:
                vertices = sorted([[x, f[0], f[2]], [y, f[1], f[3]]])
                edges = sorted(
                    pair for pair, flag in zip([[x, y], [y, x]], f[4:]) if flag
                )
                edits = []
                for d in range(5):
                    graph = Graph(vertices, edges)
                    oracle = Oracle(vertices, edges)
                    self.assertEqual(graph.features(x, y), f)
                    self.assertEqual(graph.features(x, y, scan=True), f)
                    edit = oracle.edit(x, y, d)
                    edits.append(edit)
                    self.assertEqual(graph.apply(x, y, edit), d)
                    self.assertEqual(graph.snapshot(), oracle.observe(x, y, edit, d))
                    self.assertEqual(graph.revision, 1)
                self.assertEqual(len(set(map(str, edits))), 5)

    def test_invalid_atomic(self):
        vertices = [["a", 0, 0], ["b", 1, 1]]
        for edges in [[["a", "b"]] * 2, [["a", "a"]], [["a", "c"]]]:
            with self.assertRaises(ValueError):
                Graph(vertices, edges)
        g = Graph(vertices, [])
        for edit in [
            None,
            [["bit", "a", 1, 0]],
            [["bit", "a", 0, 0]],
            [["bit", "a", False, 1]],
            [["bit", "a", 0, 1]] * 2,
            [["edge", "a", "c", 0, 1]],
        ]:
            with self.assertRaises(ValueError):
                g.apply("a", "b", edit)
            self.assertEqual(g.snapshot(), (vertices, []))
            self.assertEqual(g.revision, 0)
        for y in ["a", "c"]:
            with self.assertRaises(ValueError):
                g.apply("a", y, [])

    def test_wire(self):
        msg = dict(version=1, kind="end", episode="a")
        self.assertEqual(decode(encode(msg)), msg)
        for raw in [
            b'{"x":0,"x":1}\n',
            b'{"v":NaN}\n',
            b"{}\n",
            b"\xff\n",
            encode(dict(msg, seed=1)),
            encode(dict(msg, version=True)),
        ]:
            with self.assertRaises(ValueError):
                decode(raw)
        for p in [
            [0.2] * 4,
            [0.2] * 4 + [0],
            [0.2] * 4 + [float("nan")],
            [0.2] * 4 + [0.21],
        ]:
            with self.assertRaises(ValueError):
                probabilities(p)
        probabilities([0.2] * 5)
