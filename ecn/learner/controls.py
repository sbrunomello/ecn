from fractions import Fraction
from itertools import product
from math import exp, factorial

from .model import contexts, distribution
from .wire import require


def evidence(row, k):
    other = sum(row) - row[0] - row[k]
    return Fraction(
        12 * factorial(row[0]) * factorial(row[k]) * factorial(other + 2),
        3**other * factorial(sum(row) + 4),
    )


class Control:
    def __init__(self, method):
        require(method in ("B0", "B1", "B2", "B3", "B4"))
        self.method = method
        self.counts = [0] * 5
        self.cells = {}
        self.selectors = [(-1, 1)] * 8
        self.work = 0
        self.audit = []
        self.weights = []
        if method == "B3":
            self.weights = [[[0.0] * 7 for _ in range(5)] for _ in range(8)]
        if method == "B4":
            for o in range(8):
                self.cells[o, -1, 0] = [0] * 5
                for j, b in product(range(6), range(2)):
                    self.cells[o, j, b] = [0] * 5

    def softmax(self, row):
        z = (1, *(2 * b - 1 for b in row.f))
        logits = [
            sum(w * x for w, x in zip(weights, z))
            for weights in self.weights[row.opcode]
        ]
        maximum = max(logits)
        values = [exp(v - maximum) for v in logits]
        total = sum(values)
        return z, [v / total for v in values]

    def predict(self, row):
        if self.method == "B0":
            return [0.9] + [0.025] * 4
        if self.method == "B3":
            return [0.999 * p + 0.001 / 5 for p in self.softmax(row)[1]]
        if self.method == "B4":
            j, *heads = self.selectors[row.opcode]
            b = row.f[j] if j >= 0 else 0
            k = heads[b]
            counts = self.cells[row.opcode, j, b]
            total = sum(counts) + 5
            other = (total - 2 - counts[0] - counts[k]) / (3 * total)
            return [(counts[d] + 1) / total if d in (0, k) else other for d in range(5)]
        return distribution(None, self.cells.get((row.opcode, *row.f), self.counts))

    def update(self, row):
        d = row.label
        if self.method == "B3":
            z, raw = self.softmax(row)
            for k, weights in enumerate(self.weights[row.opcode]):
                for j, x in enumerate(z):
                    weights[j] += 0.05 * (int(d == k) - raw[k]) * x
        if self.method in ("B1", "B2"):
            self.counts[d] += 1
        if self.method == "B2":
            self.cells.setdefault((row.opcode, *row.f), [0] * 5)[d] += 1
        if self.method == "B4":
            for ctx in contexts(row):
                self.cells[ctx][d] += 1

    def select(self):
        for o in range(8):
            heads = range(1, 5)
            scores = {(-1, k): evidence(self.cells[o, -1, 0], k) / 8 for k in heads}
            for j in range(6):
                left, right = (
                    [evidence(self.cells[o, j, b], k) for k in heads] for b in range(2)
                )
                for a, b in product(heads, repeat=2):
                    scores[j, a, b] = left[a - 1] * right[b - 1] / 192
            winner = max(scores, key=scores.get)
            self.selectors[o] = winner
            self.work += len(scores)
            self.audit.append(
                [
                    o,
                    winner,
                    str(scores[winner]),
                    sum(v == scores[winner] for v in scores.values()),
                ]
            )
