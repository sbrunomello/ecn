"""Independent B4 replay by sequential likelihood multiplication."""

from fractions import Fraction
from itertools import product
import json
from contextlib import ExitStack

from .oracle import Oracle
from ecn.learner.wire import require


class Bank:
    def __init__(self):
        self.counts = {
            (o, j, b): [0] * 5
            for o in range(8)
            for j in range(-1, 6)
            for b in range(1 if j < 0 else 2)
        }
        self.likelihood = {key: [Fraction(1)] * 4 for key in self.counts}
        self.selectors = [[-1, 1] for _ in range(8)]
        self.history = []

    def observe(self, opcode, features, label):
        for j in range(-1, 6):
            key = opcode, j, features[j] if j >= 0 else 0
            counts = self.counts[key]
            denominator = 5 + sum(counts)
            for head in range(1, 5):
                if label in (0, head):
                    probability = Fraction(counts[label] + 1, denominator)
                else:
                    probability = Fraction(
                        3 + sum(counts) - counts[0] - counts[head], 3 * denominator
                    )
                self.likelihood[key][head - 1] *= probability
            counts[label] += 1

    def select(self):
        for o in range(8):
            scores = [
                ([-1, h], value / 8)
                for h, value in enumerate(self.likelihood[o, -1, 0], 1)
            ]
            for j in range(6):
                for a, b in product(range(4), repeat=2):
                    scores.append(
                        (
                            [j, a + 1, b + 1],
                            self.likelihood[o, j, 0][a]
                            * self.likelihood[o, j, 1][b]
                            / 192,
                        )
                    )
            winner, score = max(scores, key=lambda item: item[1])
            self.selectors[o] = winner
            self.history.append(
                [o, winner, str(score), sum(v == score for _, v in scores)]
            )

    def check(self, checkpoint):
        state = checkpoint["state"]
        require(
            state["cells"]
            == [[list(key), self.counts[key]] for key in sorted(self.counts)],
            "B4 count mismatch",
        )
        require(
            state["selectors"] == self.selectors
            and checkpoint["audit"] == self.history,
            "B4 selection mismatch",
        )
        require(state["work"] == len(self.history) * 100, "B4 search cost mismatch")


def verify_b4(directory):
    bank = Bank()
    selections = 0
    # The phase files are separate, but fit and inner episodes alternate.
    # Replay in checkpoint order so that each inner block sees its own bank.
    with ExitStack() as stack:
        streams = {}
        index = stack.enter_context((directory / "checkpoints.jsonl").open("rb"))
        for cursor in map(json.loads, index):
            phase, number = cursor["phase"], cursor["index"]
            if phase not in streams:
                streams[phase] = stack.enter_context(
                    (directory / f"{phase}.jsonl").open("rb")
                )
            handle = streams[phase]
            fitting = phase == "fit" or (phase == "adaptive" and number % 16 < 8)
            for row in map(json.loads, handle):
                kind = row["kind"]
                if kind == "reset":
                    graph = Oracle(row["vertices"], row["edges"])
                elif kind == "stimulus":
                    x, y = row["actor"], row["target"]
                    opcode = row["opcode"]
                elif kind == "observed":
                    tx, bx = graph.vertices[x]
                    ty, by = graph.vertices[y]
                    features = (
                        tx,
                        ty,
                        bx,
                        by,
                        int((x, y) in graph.edges),
                        int((y, x) in graph.edges),
                    )
                    label = graph.label(x, y, row["edits"])
                    if fitting:
                        bank.observe(opcode, features, label)
                elif kind == "end":
                    if fitting:
                        bank.select()
                        selections += 8
                    checkpoint = json.loads(
                        (directory / f"{phase}-{number}.json").read_bytes()
                    )
                    bank.check(checkpoint)
                    require(
                        handle.tell() == cursor["journal_bytes"], "B4 cursor mismatch"
                    )
                    break
            else:
                raise ValueError("missing B4 episode")
        require(
            all(not handle.read(1) for handle in streams.values()),
            "unverified B4 input",
        )
    return selections
