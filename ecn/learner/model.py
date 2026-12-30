from collections import defaultdict
from dataclasses import dataclass
from math import log2

from .wire import probabilities, require


@dataclass(frozen=True)
class Row:
    opcode: int
    f: tuple
    pair: tuple
    label: int
    evidence: str


def contexts(row):
    yield row.opcode, -1, 0
    for j, b in enumerate(row.f):
        yield row.opcode, j, b


def matches(key, row):
    o, j, b, _ = key[:4]
    return (
        o == row.opcode
        and (j < 0 or row.f[j] == b)
        and (len(key) == 4 or key[4:] == row.pair)
    )


def bucket(key, d):
    return d if key is None else 0 if d == 0 else 1 if d == key[3] else 2


def distribution(key, counts):
    total = len(counts) + sum(counts)
    values = [(1 + n) / total for n in counts]
    if key is None:
        return values
    return [
        values[bucket(key, d)] / (3 if bucket(key, d) == 2 else 1) for d in range(5)
    ]


def gate(gains, sizes, matched, delta):
    return (
        sum(sizes) == 256
        and matched >= 4
        and (sum(gains) - 2 * delta) / 256 >= 0.01
        and all(n and gain / n >= -0.10 for gain, n in zip(gains, sizes))
    )


def complexity(key):
    return 1 + int(key[1] >= 0)


class Model:
    def __init__(self, method):
        self.method = method
        self.background = [0.0] * 5
        self.active = {}
        self.origin = {}
        self.usage = {}
        self.ring = []
        self.provisional = {}
        self.overflow = 0
        self.shadow = None
        self.nominee = None
        self.retire = None
        self.gains = [0.0] * 8
        self.sizes = [0] * 8
        self.matched = 0
        self.delta = 0
        self.audit = []
        self.work = dict(
            lookups=0, examined=0, fired=0, proposals=0, fit_rows=0, rescores=0
        )
        self.rebuild()

    def rebuild(self):
        self.index = defaultdict(list)
        for key in sorted(self.active):
            self.index[key[:3]].append(key)

    def predict(self, row, scan=False):
        if scan or self.method == "A2":
            self.work["examined"] += len(self.active)
            keys = sorted(key for key in self.active if matches(key, row))
        else:
            self.work["lookups"] += 7
            self.work["examined"] += sum(
                len(self.index.get(ctx, ())) for ctx in contexts(row)
            )
            keys = sorted(
                key
                for ctx in contexts(row)
                for key in self.index.get(ctx, ())
                if len(key) == 4 or key[4:] == row.pair
            )
        self.work["fired"] += len(keys)
        require(len(keys) <= 32, "activation limit")
        weights = [1] + [4 if key[1] < 0 else 16 for key in keys]
        total = sum(weights)
        parts = {None: distribution(None, self.background)}
        for key in keys:
            parts[key] = distribution(key, self.active[key])
        for weight, values in zip(weights, parts.values()):
            for d in range(5):
                values[d] *= weight / total
        p = [sum(values[d] for values in parts.values()) for d in range(5)]
        probabilities(p)
        return p, parts

    def update(self, row, forecast):
        p, parts = forecast
        d = row.label
        credit = {key: values[d] / p[d] for key, values in parts.items()}
        require(abs(sum(credit.values()) - 1) <= 1e-12, "credit")
        for key, value in credit.items():
            if self.method != "A4":
                counts = self.background if key is None else self.active[key]
                counts[bucket(key, d)] += value
            if key is not None:
                self.usage[key] += value
        if self.method == "A0":
            return credit
        require(len(self.ring) < 256, "ring capacity")
        self.ring.append(row)
        if d and p[d] < 0.5:
            self.work["proposals"] += 7
            for ctx in contexts(row):
                key = (*ctx, d)
                if self.method == "A1":
                    key += row.pair
                if key in self.active or key in self.provisional:
                    continue
                if len(self.provisional) == 64:
                    self.overflow += 1
                else:
                    self.provisional[key] = row.evidence
        return credit

    def nominate(self):
        require(len(self.ring) == 256 and self.shadow is None)
        if len(self.active) == 32:
            self.retire = min(self.active, key=lambda key: (self.usage[key], key))
        base = [self.predict(r)[0][r.label] for r in self.ring]
        best = 0.0
        self.work["rescores"] += len(self.ring)
        for key in sorted(self.provisional):
            self.work["fit_rows"] += len(self.ring)
            rows = [r for r in self.ring if matches(key, r)]
            if len(rows) < 4 or (
                self.method != "A1" and len({r.pair for r in rows}) < 2
            ):
                self.audit.append([key, "support"])
                continue
            counts = [0.0] * 3
            if self.method != "A4":
                for r in rows:
                    counts[bucket(key, r.label)] += 1
            delta = complexity(key) - (complexity(self.retire) if self.retire else 0)
            challenger = self.challenger(key, counts)
            score = (
                sum(
                    -log2(p) + log2(challenger.predict(r)[0][r.label])
                    for p, r in zip(base, self.ring)
                )
                - 2 * delta
            )
            self.work["rescores"] += len(self.ring)
            for name, value in challenger.work.items():
                self.work[name] += value
            self.audit.append([key, score, counts, self.provisional[key]])
            if score > best:
                best = score
                self.nominee = key
                self.delta = delta
                self.shadow = counts
        if self.nominee:
            self.shadow = self.challenger(self.nominee, self.shadow)

    def challenger(self, key, counts):
        other = Model(self.method)
        other.background = self.background.copy()
        other.active = {k: v.copy() for k, v in self.active.items() if k != self.retire}
        other.active[key] = counts
        other.rebuild()
        return other

    def validate(self, row, paired=None):
        if self.shadow:
            base, alternative = paired or (
                self.predict(row)[0],
                self.shadow.predict(row)[0],
            )
            self.gains[row.opcode] += -log2(base[row.label]) + log2(
                alternative[row.label]
            )
            self.sizes[row.opcode] += 1
            self.matched += matches(self.nominee, row)

    def finish(self):
        promote = bool(
            self.shadow
            and (
                self.method == "A3"
                or gate(self.gains, self.sizes, self.matched, self.delta)
            )
        )
        self.audit.append(
            [self.nominee, promote, self.gains, self.sizes, self.matched, self.delta]
        )
        if self.shadow:
            for name, value in self.shadow.work.items():
                self.work[name] += value
        if promote:
            if self.retire:
                self.audit.append(
                    [
                        "retired",
                        self.retire,
                        self.active[self.retire],
                        self.origin[self.retire],
                    ]
                )
                del self.usage[self.retire], self.origin[self.retire]
            self.active = self.shadow.active
            self.usage[self.nominee] = 0.0
            self.origin[self.nominee] = self.provisional[self.nominee]
            self.rebuild()
        self.shadow = self.nominee = self.retire = None
        self.gains = [0.0] * 8
        self.sizes = [0] * 8
        self.delta = self.matched = 0
        self.ring.clear()
        self.provisional.clear()
        return promote
