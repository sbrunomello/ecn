import json
import math
import re

FIELDS = {
    "reset": "vertices edges",
    "stimulus": "step revision opcode actor target",
    "forecast": "step revision checkpoint probabilities",
    "observed": "step revision post_revision edits",
    "ack": "step revision knowledge",
    "end": "",
}
MAX_LINE = 1 << 20


def require(condition, reason="invalid message"):
    if not condition:
        raise ValueError(reason)


def token(value):
    require(type(value) is str and re.fullmatch("[0-9a-f]+", value))


def integer(value):
    require(type(value) is int and value >= 0)


def probabilities(values):
    require(type(values) is list and len(values) == 5)
    require(all(type(p) in (float, int) and 0 < p <= 1 for p in values))
    require(abs(math.fsum(values) - 1) <= 1e-12)


def encode(record):
    return (
        json.dumps(record, sort_keys=True, separators=(",", ":"), allow_nan=False)
        + "\n"
    ).encode()


def unique(pairs):
    record = dict(pairs)
    require(len(record) == len(pairs), "duplicate key")
    return record


def decode(raw):
    require(len(raw) <= MAX_LINE and raw.endswith(b"\n") and raw.count(b"\n") == 1)
    msg = json.loads(raw.decode("utf-8"), object_pairs_hook=unique)
    require(type(msg) is dict and type(msg.get("kind")) is str)
    kind = msg["kind"]
    require(kind in FIELDS and (kind == "reset" or len(raw) <= 65536))
    require(msg.keys() == set(FIELDS[kind].split()) | {"version", "kind", "episode"})
    integer(msg["version"])
    require(msg["version"] == 1)
    token(msg["episode"])
    for field in msg.keys() & {
        "step",
        "revision",
        "post_revision",
        "checkpoint",
        "knowledge",
        "opcode",
    }:
        integer(msg[field])
    if kind == "stimulus":
        token(msg["actor"])
        token(msg["target"])
        require(msg["opcode"] < 8)
    if kind == "forecast":
        probabilities(msg["probabilities"])
    if kind == "reset":
        require(type(msg["vertices"]) is list and type(msg["edges"]) is list)
    return msg
