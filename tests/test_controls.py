import unittest
from fractions import Fraction
from ecn.learner.controls import Control, evidence
from ecn.learner.model import Model, Row


class Controls(unittest.TestCase):
    def test_b4(self):
        bank = Control("B4")
        self.assertEqual(len(bank.cells) * 5, 520)
        self.assertEqual(evidence([0, 0, 0, 0, 0], 1), Fraction(1))
        bank.select()
        self.assertEqual(bank.selectors[0], (-1, 1))
        for b in (0, 1):
            r = Row(0, (b, 0, 0, 0, 0, 0), ("a", "b"), b + 1, "id")
            if b == 0:
                self.assertEqual(bank.predict(r), [0.2] * 5)
            else:
                self.assertEqual(
                    bank.predict(r), [1 / 13, 9 / 13, 1 / 13, 1 / 13, 1 / 13]
                )
            for _ in range(8):
                bank.update(r)
        bank.select()
        self.assertEqual(bank.selectors[0], (0, 1, 2))
        self.assertEqual(bank.predict(r), [1 / 13, 1 / 13, 9 / 13, 1 / 13, 1 / 13])
        self.assertEqual(bank.work, 1600)
        self.assertEqual(sum(map(sum, bank.cells.values())), 16 * 7)

    def test_b3(self):
        m = Control("B3")
        r = Row(2, (1, 0, 1, 0, 1, 0), ("a", "b"), 1, "id")
        m.update(r)
        self.assertAlmostEqual(m.weights[2][1][0], 0.04)
        self.assertAlmostEqual(m.weights[2][1][2], -0.04)
        self.assertAlmostEqual(m.weights[2][0][0], -0.01)
        self.assertAlmostEqual(sum(m.predict(r)), 1)

    def test_alias_and_backoff(self):
        a, b, c = Model("A0"), Control("B1"), Control("B2")
        for i in range(100):
            r = Row(i % 8, (0,) * 6, ("a", "b"), i % 5, str(i))
            self.assertEqual(a.predict(r)[0], b.predict(r))
            a.update(r, a.predict(r))
            b.update(r)
            c.update(r)
        self.assertEqual(c.predict(Row(0, (1,) * 6, ("c", "b"), 0, "x")), b.predict(r))
        self.assertFalse(a.provisional)
