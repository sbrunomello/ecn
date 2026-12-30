"""Offline plots from public traces and summaries. No learner or generator runs."""

import argparse
import json
from pathlib import Path

from .learner.wire import require, encode
from .evaluator.oracle import Oracle

METHODS = ("ECN", "B0", "B1", "B2", "B3", "B4", "A0", "A1", "A2", "A3", "A4")


def paired(rows):
    require(rows.keys() == set(METHODS), "incomplete method family")
    phases = {m: rows[m].get("phases", rows[m]) for m in METHODS}
    loss = {m: phases[m]["frozen"]["loss"] for m in METHODS}
    for method in METHODS:
        require(phases[method]["frozen"]["events"] == phases["ECN"]["frozen"]["events"])
        if "input_sha256" in phases[method]["frozen"]:
            require(
                phases[method]["frozen"]["input_sha256"]
                == phases["ECN"]["frozen"]["input_sha256"]
            )
    for a, b in (("A0", "B1"), ("A2", "ECN")):
        for phase in ("fit", "inner", "frozen", "adaptive"):
            require(
                phases[a][phase]["trace_sha256"] == phases[b][phase]["trace_sha256"],
                "control mismatch",
            )
    return {m: loss[m] - loss["ECN"] for m in METHODS[1:]}


def plots(worlds, output, cohort):
    require(
        cohort in ("pilot", "conformance")
        and len(worlds) == (4 if cohort == "pilot" else 1)
    )
    data = []
    for rows in worlds:
        contrasts = paired(rows)
        frozen = {m: rows[m].get("phases", rows[m])["frozen"] for m in METHODS}
        if cohort == "pilot":
            require(
                all(v["events"] == 2048 for v in frozen.values()), "incomplete pilot"
            )
        data.append(
            dict(
                contrasts=contrasts,
                loss={m: frozen[m]["loss"] for m in METHODS},
                cpu={
                    m: sum(p["learner_cpu"] for p in rows[m]["resources"])
                    if "resources" in rows[m]
                    else rows[m]["cpu_seconds"]
                    for m in METHODS
                },
                bytes={
                    m: sum(
                        rows[m].get("phases", rows[m])[p]["bytes"]
                        for p in ("fit", "inner", "frozen", "adaptive")
                    )
                    for m in METHODS
                },
            )
        )
    from matplotlib.figure import Figure

    output.mkdir(parents=True)
    (output / "chart-data.json").write_bytes(encode(dict(cohort=cohort, worlds=data)))
    title = "E01 exploratory pilot" if cohort == "pilot" else "E01 development fixture"
    fig = Figure(figsize=(10, 6), layout="constrained")
    ax = fig.subplots()
    for i, row in enumerate(data):
        ax.scatter(
            list(row["contrasts"]),
            list(row["contrasts"].values()),
            label=f"World {i + 1}",
        )
    ax.axhline(0, color="#465561")
    ax.axhline(0.05, color="#a84a34", linestyle="--", label="0.05 margin")
    ax.set(title=f"{title} · frozen losses", ylabel="Method − ECN (bits/event)")
    ax.legend()
    fig.savefig(output / "paired.png", dpi=140)
    fig = Figure(figsize=(10, 5), layout="constrained")
    scatter, resources = fig.subplots(1, 2)
    bound = max(max(row["loss"].values()) for row in data)
    scatter.plot([0, bound], [0, bound], color="#465561")
    for row in data:
        scatter.scatter(row["loss"]["ECN"], row["loss"]["B4"])
        resources.scatter(list(row["cpu"]), list(row["cpu"].values()))
    scatter.set(xlabel="ECN bits/event", ylabel="B4 bits/event")
    resources.set(ylabel="CPU seconds", title="Method cost")
    resources.tick_params(axis="x", rotation=60)
    fig.suptitle(title)
    fig.savefig(output / "cost.png", dpi=140)


def locality_plot(worlds, output, cohort):
    from matplotlib.figure import Figure

    require(
        cohort in ("conformance", "pilot")
        and len(worlds) == (4 if cohort == "pilot" else 1)
    )
    expected = [(size, d) for size in (16, 64, 128) for d in (16, 4)]
    for cells in worlds:
        require(
            [(c["size"], c["denominator"]) for c in cells] == expected,
            "missing locality cells",
        )
        for cell in cells:
            local, scan = cell["methods"]
            require((local["method"], scan["method"]) == ("ECN", "A2"))
            require(
                local["events"] == scan["events"] == 512
                and local["trace_sha256"] == scan["trace_sha256"]
                and local["loss"] == scan["loss"],
                "locality divergence",
            )
    output.mkdir(parents=True, exist_ok=True)
    (output / "locality.json").write_bytes(encode(dict(cohort=cohort, worlds=worlds)))
    fig = Figure(figsize=(10, 6), layout="constrained")
    reads, wall = fig.subplots(2, 1, sharex=True)
    labels = [f"{size} vertices\n1/{d} density" for size, d in expected]
    for index, (label, color) in enumerate(
        (("Indexed", "#21688d"), ("Full scan", "#be5933"))
    ):
        for i, cells in enumerate(worlds):
            values = [c["methods"][index] for c in cells]
            reads.plot(
                labels,
                [v["graph_reads"] for v in values],
                marker="o",
                color=color,
                label=label if i == 0 else None,
            )
            wall.plot(labels, [v["elapsed"] for v in values], marker="o", color=color)
    reads.set_yscale("log")
    reads.set_ylabel("Graph reads (log scale)")
    reads.legend()
    wall.set_ylabel("Elapsed seconds")
    fig.suptitle(
        f"E01 · {cohort} · locality at identical predictions (512 events per cell)"
    )
    fig.savefig(output / "locality.png", dpi=140)


def chronology(directory, output, cohort):
    """Render one complete ECN history, with a public graph at the first frozen activation."""
    from matplotlib.figure import Figure

    summary = json.loads((directory / "summary.json").read_bytes())
    require(summary["method"] == "ECN" and summary["status"] == "complete")
    phase = summary["phases"]
    require(
        cohort == "conformance"
        or (cohort == "pilot" and phase["fit"]["events"] == 8192)
    )
    checkpoints = [
        json.loads(r)
        for r in (directory / "checkpoints.jsonl").read_bytes().splitlines()
    ]
    growth = []
    origins = {}
    for checkpoint in checkpoints:
        if checkpoint["phase"] == "inner" and checkpoint["index"] % 8 == 7:
            state = json.loads((directory / checkpoint["file"]).read_bytes())["state"]
            growth.append(len(state["active"]))
            for key, evidence in state["origin"]:
                origins.setdefault(tuple(key), (evidence, checkpoint["index"] // 8 + 1))
    with (directory / "audit.jsonl").open("rb") as handle:
        activation = next(
            (
                r
                for r in map(json.loads, handle)
                if r["phase"] == "frozen" and len(r.get("components", [])) > 1
            ),
            None,
        )
    vectors = []
    example = None
    with (directory / "frozen.jsonl").open("rb") as handle:
        for msg in map(json.loads, handle):
            if msg["kind"] == "reset":
                graph = Oracle(msg["vertices"], msg["edges"])
            elif msg["kind"] == "stimulus":
                stimulus = msg
            elif msg["kind"] == "forecast":
                vectors.append(msg["probabilities"])
            elif msg["kind"] == "observed":
                x, y = stimulus["actor"], stimulus["target"]
                before = sorted(graph.edges)
                graph.label(x, y, msg["edits"])
                if activation and (msg["episode"], msg["step"]) == (
                    activation["episode"],
                    activation["step"],
                ):
                    example = dict(
                        stimulus=stimulus,
                        activation=activation,
                        forecast=vectors[-1],
                        before=before,
                        after=sorted(graph.edges),
                        observation=msg,
                    )
    if example and cohort == "pilot":
        key = example["activation"]["components"][1][0]
        origin, epoch = origins[tuple(key)]
        episode, step = origin.split("/")
        source = prediction = None
        with (directory / "fit.jsonl").open("rb") as handle:
            for msg in map(json.loads, handle):
                if msg["episode"] != episode or msg.get("step") != int(step):
                    continue
                kind = msg["kind"]
                if kind == "observed":
                    require(
                        source is not None and prediction is not None,
                        "incomplete discovery",
                    )
                    example["discovery"] = dict(
                        key=key,
                        epoch=epoch,
                        stimulus=source,
                        forecast=prediction,
                        observed=msg,
                    )
                    break
                if kind == "stimulus":
                    source = msg
                if kind == "forecast":
                    prediction = msg["probabilities"]
        require("discovery" in example, "missing discovery event")
    data = dict(
        cohort=cohort,
        loss=phase["fit"]["blocks"],
        active=growth,
        probabilities=vectors,
        example=example,
        admissions=[
            dict(key=key, origin=origin, epoch=epoch)
            for key, (origin, epoch) in origins.items()
        ],
    )
    output.mkdir(parents=True)
    (output / "timeline.json").write_bytes(encode(data))
    fig = Figure(figsize=(10, 8), layout="constrained")
    axes = fig.subplots(3, 1)
    axes[0].plot(range(1, len(data["loss"]) + 1), data["loss"], marker="o")
    axes[0].set(ylabel="Fit bits/event", xlabel="Block of 256 events")
    axes[1].step(range(len(growth) + 1), [0, *growth], where="post")
    if origins:
        axes[1].scatter(
            [epoch for _, epoch in origins.values()],
            [growth[epoch - 1] for _, epoch in origins.values()],
            color="#be5933",
            label="Admission",
        )
        axes[1].legend()
    axes[1].set(ylabel="Active ARTs", xlabel="Epoch")
    axes[2].plot(vectors)
    axes[2].set(ylabel="Probability", xlabel="Frozen event")
    axes[2].legend([str(i) for i in range(5)], ncols=5)
    fig.suptitle(f"E01 · {cohort} · ECN")
    fig.savefig(output / "timeline.png", dpi=140)
    if example:
        x, y = example["stimulus"]["actor"], example["stimulus"]["target"]
        fig = Figure(figsize=(9, 5), layout="constrained")
        for ax, when in zip(fig.subplots(1, 2), ("before", "after")):
            ax.set(title=when.capitalize(), xlim=(-0.2, 1.2), ylim=(-1, 1))
            ax.axis("off")
            for i, name in enumerate((x, y)):
                ax.scatter(i, 0, s=900, color="#25688a")
                ax.text(i, 0, ("X", "Y")[i], ha="center", va="center", color="white")
            for a, b in ((x, y), (y, x)):
                if (a, b) in example[when]:
                    start = int(a == y)
                    ax.annotate(
                        "",
                        (1 - start, 0),
                        (start, 0),
                        arrowprops=dict(
                            arrowstyle="->",
                            shrinkA=18,
                            shrinkB=18,
                            connectionstyle="arc3,rad=.3",
                        ),
                    )
        fig.suptitle(
            f"E01 · {cohort} · active binding at frozen step {example['stimulus']['step']}"
        )
        fig.savefig(output / "binding.png", dpi=140)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--timeline", type=Path)
    args = parser.parse_args()
    payload = json.loads(args.source.read_bytes())
    plots(
        payload.get("worlds", [payload.get("methods")]), args.output, payload["cohort"]
    )
    if args.timeline:
        chronology(args.timeline, args.output / "history", payload["cohort"])
