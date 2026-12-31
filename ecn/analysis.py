"""Public-record analysis. No generator or learner execution is required."""

import argparse
import json
from math import comb, isfinite, log2
from pathlib import Path
from statistics import median, quantiles

from .evaluator.oracle import Oracle
from .learner.wire import decode, encode, require, unique


def scored(lines):
    stage = "reset"
    rev = 0
    for raw in lines:
        record = json.loads(raw, object_pairs_hook=unique)
        loss = record.pop("loss", None)
        msg = decode(encode(record))
        kind = msg["kind"]
        require(
            kind == stage or (stage == "stimulus" and kind == "end"),
            "invalid trace order",
        )
        if kind == "reset":
            episode = msg["episode"]
            graph = Oracle(msg["vertices"], msg["edges"])
            rev = 0
            stage = "stimulus"
            continue
        require(msg["episode"] == episode)
        if kind == "end":
            require(rev == 32)
            stage = "reset"
            continue
        require(msg["step"] == rev and msg["revision"] == rev + int(kind == "ack"))
        if kind == "stimulus":
            x, y = msg["actor"], msg["target"]
            require(x != y and x in graph.vertices and y in graph.vertices)
            stage = "forecast"
        elif kind == "forecast":
            p = msg["probabilities"]
            stage = "observed"
        elif kind == "observed":
            require(msg["post_revision"] == rev + 1)
            label = graph.label(x, y, msg["edits"])
            require(loss == -log2(p[label]), "score mismatch")
            yield p, label, loss
            stage = "ack"
        else:
            rev += 1
            stage = "stimulus"
    require(stage == "reset", "truncated trace")


def reproduce(lines):
    confusion = [[0] * 5 for _ in range(5)]
    bins = [[0, 0, 0.0] for _ in range(10)]
    losses = []
    brier = 0.0
    for p, label, loss in scored(lines):
        losses.append(loss)
        top = p.index(max(p))
        confusion[label][top] += 1
        bin_ = bins[min(9, int(10 * p[top]))]
        bin_[0] += 1
        bin_[1] += int(top == label)
        bin_[2] += p[top]
        brier += sum((value - int(d == label)) ** 2 for d, value in enumerate(p))
    n = len(losses)
    require(n > 0, "empty trace")
    precision, recall, f1 = [], [], []
    for i in range(5):
        correct = confusion[i][i]
        actual = sum(confusion[i])
        predicted = sum(row[i] for row in confusion)
        precision.append(correct / predicted if predicted else None)
        recall.append(correct / actual if actual else None)
        f1.append(2 * correct / (actual + predicted) if actual + predicted else None)
    defined = [v for v in f1 if v is not None]
    changes = n - sum(confusion[0])
    return dict(
        events=n,
        loss=sum(losses) / n,
        accuracy=sum(confusion[i][i] for i in range(5)) / n,
        brier=brier / n,
        confusion=confusion,
        precision=precision,
        recall=recall,
        f1=f1,
        macro_f1=sum(defined) / len(defined),
        change_recall=sum(row[i] for i, row in enumerate(confusion) if i) / changes
        if changes
        else None,
        reliability=[
            [count, hits / count if count else None, total / count if count else None]
            for count, hits, total in bins
        ],
    )


def decisions(vectors, lineage, a0, a1):
    """Decision arithmetic for complete synthetic fixtures or a later authorized analysis."""
    require(vectors.keys() == {f"B{i}" for i in range(5)} and 0 <= lineage <= 32)
    for vector in [*vectors.values(), a0, a1]:
        require(
            len(vector) == 32 and all(isfinite(v) for v in vector), "incomplete family"
        )
    comparisons = {}
    for method, vector in vectors.items():
        bound = sorted(vector)[8]
        wins = sum(v > 0.05 for v in vector)
        tail = sum(comb(32, k) for k in range(wins, 33)) / 2**32
        comparisons[method] = dict(
            bound=bound,
            wins=wins,
            tail=tail,
            adjusted=min(1, 5 * tail),
            mean=sum(vector) / 32,
            median=median(vector),
            quartiles=quantiles(vector, method="inclusive"),
            passes=bound > 0.05,
        )
    return dict(
        comparisons=comparisons,
        discovery=lineage >= 24 and min(median(a0), median(a1)) > 0.05,
        superiority=all(v["passes"] for v in comparisons.values()),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["reproduce"])
    parser.add_argument("--run-dir", type=Path, required=True)
    parser.add_argument("--archives", nargs=2, type=Path)
    parser.add_argument("--scratch", type=Path)
    args = parser.parse_args()
    if args.archives:
        from .evaluator.program import audit_program

        result = audit_program(args.run_dir, args.archives, args.scratch)
        print(encode(result).decode(), end="")
        raise SystemExit(0)
    files = sorted(
        p
        for p in args.run_dir.glob("*.jsonl")
        if p.stem in {"fit", "inner", "frozen", "adaptive", "micro"}
    )
    require(files, "no public traces")
    for path in files:
        with path.open("rb") as trace:
            print(
                encode(dict(trace=path.name, metrics=reproduce(trace))).decode(), end=""
            )
