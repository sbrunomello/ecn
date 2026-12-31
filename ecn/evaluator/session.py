from io import BytesIO
import math
import os
from contextlib import contextmanager
from sys import platform

from ecn.learner.wire import decode, encode, require


@contextmanager
def durable(path, mode="xb"):
    """Use synchronous write-through on Windows, preserving canonical JSONL bytes."""
    if platform == "win32":
        from .windows import write_through

        with write_through(path, mode) as handle:
            yield handle
    else:
        with path.open(mode) as handle:
            yield handle


def append(log, record):
    raw = encode(record)
    require(log.tell() + len(raw) <= 1 << 30, "evidence quota")
    require(log.write(raw) == len(raw), "short journal write")
    log.flush()
    if not isinstance(log, BytesIO) and not getattr(log, "write_through", False):
        os.fsync(log.fileno())


def episode(world, phase, index, exchange, log, shadow=None, split=None, **options):
    reset, events = world.start(phase, index, **options)
    if split:
        split(reset)
    append(log, reset)
    exchange(encode(reset))
    for step in range(32):
        stimulus = next(events)
        append(log, stimulus)
        forecast = decode(exchange(encode(stimulus)))
        require(
            forecast["kind"] == "forecast"
            and forecast["episode"] == reset["episode"]
            and forecast["step"] == forecast["revision"] == step
        )
        append(log, forecast)
        if shadow is not None:
            shadow(step)
        label, observation = next(events)
        append(
            log, dict(observation, loss=-math.log2(forecast["probabilities"][label]))
        )
        ack = decode(exchange(encode(observation)))
        require(
            ack["kind"] == "ack"
            and ack["episode"] == reset["episode"]
            and ack["step"] == step
            and ack["revision"] == step + 1
        )
        append(log, ack)
    end = dict(version=1, kind="end", episode=reset["episode"])
    append(log, end)
    exchange(encode(end))
