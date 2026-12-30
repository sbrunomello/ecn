"""Offline diagnostics and resource arithmetic for sealed inputs."""

from statistics import mean
from math import isfinite, log2
from .world import Stream
from .budget import ledger


def shuffled_loss(master, forecasts, labels):
    if len(forecasts) != len(labels) or not labels:
        raise ValueError("unpaired scores")
    stream = Stream(master, "shuffle")
    shuffled = list(labels)
    for i in range(len(shuffled) - 1, 0, -1):
        j = stream.draw(i + 1)
        shuffled[i], shuffled[j] = shuffled[j], shuffled[i]
    return mean(-log2(p[d]) for p, d in zip(forecasts, shuffled))


def project(actual, common, limit):
    """One additive unit at a time. Common is remaining ancillary work only."""
    expected = {j for j in ledger().values() if j.startswith("pilot/")}
    if actual.keys() != expected:
        raise ValueError("incomplete pilot")
    if not all(isfinite(v) and v >= 0 for v in [*actual.values(), common, limit]):
        raise ValueError("invalid resource quantities")
    groups = {}
    for job, value in actual.items():
        _, _, method = job.split("/", 2)
        if method[0] in "EAB":
            groups.setdefault(method, []).append(value)
    spent = sum(actual.values())
    central = spent + 32 * sum(map(mean, groups.values())) + common
    stress = spent + 1.25 * (32 * sum(map(max, groups.values())) + common)
    return dict(spent=spent, central=central, stress=stress, fits=stress <= limit)
