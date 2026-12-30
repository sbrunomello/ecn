"""Bounded conformance runner. Experimental launch requires a verified host."""

import argparse
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import time

from .analysis import reproduce
from .evaluator.session import append, episode
from .evaluator.world import World
from .learner.kernel import Kernel
from .learner.wire import encode, require


def smoke(method, output=None):
    """One fit/inner epoch, one held-out episode and a separate adaptive epoch."""
    world = World(bytes([21]) * 32)
    kernel = Kernel(method, "fit")
    result = {}
    shadow_log = BytesIO()
    audit = BytesIO()
    start = time.perf_counter()
    cpu = time.process_time()

    def journal_shadow(step):
        if kernel.paired:
            append(
                shadow_log, dict(episode=kernel.episode, step=step, p=kernel.paired[1])
            )

    def run(phase, mode, indices, trace):
        kernel.set_phase(mode)

        def exchange(raw):
            response = kernel.receive(raw)
            if output and kernel.credit and b'"kind":"observed"' in raw:
                append(
                    audit,
                    dict(
                        phase=phase,
                        episode=kernel.episode,
                        step=kernel.graph.revision - 1,
                        credit=list(kernel.credit.items()),
                    ),
                )
            return response

        for i in indices:
            episode(world, phase, i, exchange, trace, shadow=journal_shadow)

    def summarize(name, trace):
        data = trace.getvalue()
        if output:
            (output / f"{name}.jsonl").write_bytes(data)
        result[name] = reproduce(data.splitlines())
        result[name].update(trace_sha256=sha256(data).hexdigest(), bytes=len(data))

    for phase in ("fit", "inner"):
        trace = BytesIO()
        run(phase, phase, range(8), trace)
        summarize(phase, trace)
    checkpoint = kernel.checkpoint()
    if output:
        (output / "trained.json").write_bytes(checkpoint)
    result["checkpoint_sha256"] = sha256(checkpoint).hexdigest()
    result["active"] = len(getattr(kernel.model, "active", {}))
    result["fit_work"] = (
        kernel.model.work.copy()
        if isinstance(kernel.model.work, dict)
        else kernel.model.work
    )
    result["checkpoint_bytes"] = len(checkpoint)
    result["admitted"] = kernel.state().get("origin", [])
    before = kernel.knowledge()
    trace = BytesIO()
    run("frozen", "frozen", range(1), trace)
    require(before == kernel.knowledge(), "frozen mutation")
    summarize("frozen", trace)
    kernel = Kernel.restore(checkpoint)
    trace = BytesIO()
    run("adaptive", "fit", range(8), trace)
    run("adaptive", "inner", range(8, 16), trace)
    summarize("adaptive", trace)
    result["shadow_bytes"] = shadow_log.tell()
    if output:
        (output / "shadow.jsonl").write_bytes(shadow_log.getvalue())
        (output / "credit.jsonl").write_bytes(audit.getvalue())
        (output / "final.json").write_bytes(kernel.checkpoint())
    result["cpu_seconds"] = time.process_time() - cpu
    result["elapsed_seconds"] = time.perf_counter() - start
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "command", choices=["smoke", "process-smoke", "pilot", "confirm"]
    )
    parser.add_argument("--method", default="ECN")
    parser.add_argument("--config", type=Path)
    parser.add_argument("--manifest", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.command == "confirm":
        parser.error("confirmation requires a separate owner-approved goal")
    if args.command == "pilot":
        from .evaluator.preflight import canary

        if not canary():
            parser.error(
                "pilot blocked: learner could read the synthetic private canary"
            )
        parser.error(
            "pilot blocked pending approved host, verified OS isolation, supervisor and archives"
        )
    if args.command == "process-smoke":
        from .evaluator.job import run_job, small_schedule
        from .evaluator.supervisor import package

        if not args.output:
            parser.error("process-smoke requires a new --output directory")
        args.output.mkdir(parents=True)
        worker = args.output / "worker.pyz"
        package(worker)
        result = run_job(
            worker,
            args.method,
            bytes([21]) * 32,
            small_schedule(),
            args.output / args.method,
        )
        print(encode(dict(cohort="conformance", result=result)).decode(), end="")
        return
    if args.output:
        args.output.mkdir(parents=True)
    summary = encode(
        dict(
            cohort="conformance",
            method=args.method,
            result=smoke(args.method, args.output),
        )
    )
    if args.output:
        (args.output / "summary.json").write_bytes(summary)
    print(summary.decode(), end="")


if __name__ == "__main__":
    main()
