"""Pipe endpoint. Launch only under the external supervisor for experiments."""

import json
import sys
from time import perf_counter_ns, process_time_ns

from .kernel import Kernel
from .wire import MAX_LINE, decode, encode, require, unique

FRAME_LIMIT = 8 << 20


def counters(kernel):
    """Cumulative work sampled outside the forecasting and learning functions."""
    model = kernel.model
    work = (
        model.work.copy() if isinstance(model.work, dict) else {"selection": model.work}
    )
    if getattr(model, "shadow", None):
        for name, value in model.shadow.work.items():
            work[name] += value
    return dict(
        work,
        graph_reads=kernel.graph_reads,
        vertices=len(kernel.graph.vertices),
        edges=len(kernel.graph.edges),
        active=len(getattr(model, "active", {})),
        provisional=len(getattr(model, "provisional", {})),
        propagation=0,
    )


def read_frame():
    raw = sys.stdin.buffer.readline(FRAME_LIMIT + 1)
    if not raw:
        return None
    require(len(raw) <= FRAME_LIMIT and raw.endswith(b"\n"))
    return json.loads(raw, object_pairs_hook=unique)


def send_frame(record):
    raw = encode(record)
    require(len(raw) <= FRAME_LIMIT)
    sys.stdout.buffer.write(raw)
    sys.stdout.buffer.flush()


def framed():
    try:
        init = read_frame()
        require(init.keys() == {"method", "phase", "checkpoint"})
        if init["checkpoint"] is None:
            kernel = Kernel(init["method"], init["phase"])
        else:
            kernel = Kernel.restore(init["checkpoint"])
            require(kernel.method == init["method"])
            if kernel.phase != init["phase"]:
                kernel.set_phase(init["phase"])
        send_frame({"ready": True})
        while (frame := read_frame()) is not None:
            if frame == {"checkpoint": True}:
                send_frame({"checkpoint": kernel.checkpoint().decode()})
                continue
            require(frame.keys() == {"message"})
            raw = frame["message"].encode()
            kind = decode(raw)["kind"]
            start, cpu = perf_counter_ns(), process_time_ns()
            response = kernel.receive(raw)
            elapsed, used = perf_counter_ns() - start, process_time_ns() - cpu
            audit = {}
            if kind == "stimulus" and kernel.paired:
                audit["shadow"] = kernel.paired[1]
            if kind == "stimulus" and kernel.forecast:
                audit["components"] = list(kernel.forecast[1].items())
            if kind == "observed" and kernel.credit:
                audit["credit"] = list(kernel.credit.items())
            measured = dict(wall_ns=elapsed, cpu_ns=used)
            if kind in ("stimulus", "observed"):
                measured.update(counters(kernel))
            send_frame(dict(message=response.decode(), audit=audit, measured=measured))
        require(kernel.closed)
    except ValueError, KeyError, TypeError:
        send_frame({"error": "invalid transaction"})
        raise SystemExit(1)


def main():
    kernel = Kernel(*sys.argv[1:])
    while raw := sys.stdin.buffer.readline(MAX_LINE + 1):
        response = kernel.receive(raw)
        if response:
            sys.stdout.buffer.write(response)
            sys.stdout.buffer.flush()
    if not kernel.closed:
        raise ValueError("incomplete episode")


if __name__ == "__main__":
    main()
