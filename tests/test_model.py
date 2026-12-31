import unittest
from ecn.learner.model import Model, Row, gate


def row(i, d=3):
    return Row(0, (0, 1, 0, 1, 1, 0), (str(i), "b"), d, str(i))


class Learning(unittest.TestCase):
    def test_retirement_and_rollback(self):
        m = Model("ECN")
        for i in range(32):
            key = (i // 4, -1, 0, 1 + i % 4)
            m.active[key] = [0.0, 0.0, 0.0]
            m.usage[key] = 0.0
            m.origin[key] = str(i)
        m.rebuild()
        before = m.active.copy()
        m.retire = min(m.active)
        m.nominee = (0, 0, 0, 1)
        m.provisional[m.nominee] = "new"
        m.shadow = m.challenger(m.nominee, [0.0, 4.0, 0.0])
        self.assertFalse(m.finish())
        self.assertEqual(m.active, before)
        m.retire = min(m.active)
        m.nominee = (0, 0, 0, 1)
        m.provisional[m.nominee] = "new"
        m.shadow = m.challenger(m.nominee, [0.0, 4.0, 0.0])
        m.sizes = [32] * 8
        m.gains = [1.0] * 8
        m.matched = 4
        m.delta = 1
        self.assertTrue(m.finish())
        self.assertEqual(len(m.active), 32)
        self.assertNotIn(min(before), m.active)
        self.assertEqual(m.origin[0, 0, 0, 1], "new")

    def test_credit(self):
        m = Model("ECN")
        self.assertEqual(m.active, {})
        key = (0, -1, 0, 3)
        m.active[key] = [0.0, 0.0, 0.0]
        m.usage[key] = 0.0
        m.rebuild()
        for d in range(5):
            p, parts = m.predict(row(0, d))
            self.assertAlmostEqual(sum(p), 1, 12)
            self.assertEqual(p, m.predict(row(0, d), scan=True)[0])
            if d == 3:
                self.assertAlmostEqual(p[d], 23 / 75, 12)
            if d == 4:
                self.assertAlmostEqual(p[d], 29 / 225, 12)
        credit = m.update(row(0), m.predict(row(0)))
        self.assertAlmostEqual(credit[None], 3 / 23, 12)
        self.assertAlmostEqual(credit[key], 20 / 23, 12)
        self.assertAlmostEqual(sum(credit.values()), 1, 12)
        self.assertEqual(len(m.predict(Row(1, row(0).f, row(0).pair, 0, "x"))[1]), 1)

    def test_gate(self):
        counts = [32] * 8
        self.assertTrue(gate([1] * 8, counts, 4, 2))
        self.assertFalse(gate([1] * 8, counts, 3, 2))
        self.assertFalse(gate([0.8] * 8, counts, 4, 2))
        self.assertFalse(gate([-3.52] + [2] * 7, counts, 4, 2))
        self.assertFalse(gate([1] * 8, [0, 64] + [32] * 6, 4, 2))

    def test_discovery(self):
        m = Model("ECN")
        for i in range(256):
            r = Row(
                i % 8,
                (i // 8 % 2, 0, 0, 0, 0, 0),
                (str(i), "b"),
                3 if i // 8 % 2 else 0,
                str(i),
            )
            m.update(r, m.predict(r))
        self.assertLessEqual(len(m.provisional), 64)
        m.nominate()
        self.assertIsNotNone(m.shadow)
        self.assertFalse(m.active)
        for i in range(256):
            r = Row(
                i % 8,
                (i // 8 % 2, 0, 0, 0, 0, 0),
                (str(i + 256), "c"),
                3 if i // 8 % 2 else 0,
                str(i + 256),
            )
            m.validate(r)
        m.finish()
        self.assertEqual(len(m.active), 1)
        self.assertFalse(m.ring)
        self.assertTrue(m.origin)

    def test_cap(self):
        m = Model("A4")
        for i in range(256):
            r = Row(i % 8, row(i).f, row(i).pair, 1 + i // 8 % 4, str(i))
            m.update(r, m.predict(r))
        self.assertEqual(len(m.provisional), 64)
        self.assertGreater(m.overflow, 0)
        self.assertEqual(m.background, [0] * 5)
        m.nominate()
        self.assertFalse(m.active)
