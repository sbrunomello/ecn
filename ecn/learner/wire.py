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


def bit(value):
    require(type(value) is int and value in (0, 1))


def validate_snapshot(vertices, edges):
    require(type(vertices) is list and type(edges) is list)
    names = set()
    for row in vertices:
        require(type(row) is list and len(row) == 3)
        name, kind, value = row
        token(name)
        bit(kind)
        bit(value)
        require(name not in names)
        names.add(name)
    pairs = set()
    for row in edges:
        require(type(row) is list and len(row) == 2)
        x, y = row
        token(x)
        token(y)
        require(x != y and x in names and y in names and (x, y) not in pairs)
        pairs.add((x, y))
    require(vertices == sorted(vertices) and edges == sorted(edges))


def validate_edits(edits):
    require(type(edits) is list and len(edits) <= 1)
    if not edits:
        return
    edit = edits[0]
    require(type(edit) is list and len(edit) in (4, 5))
    require((edit[0], len(edit)) in (("bit", 4), ("edge", 5)))
    token(edit[1])
    if edit[0] == "edge":
        token(edit[2])
        require(edit[1] != edit[2])
    old, new = edit[-2:]
    bit(old)
    bit(new)
    require(old != new)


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
    if "step" in msg:
        require(
            msg["step"] < 32 and msg["revision"] == msg["step"] + int(kind == "ack")
        )
    if kind == "stimulus":
        token(msg["actor"])
        token(msg["target"])
        require(msg["opcode"] < 8 and msg["actor"] != msg["target"])
    if kind == "forecast":
        probabilities(msg["probabilities"])
    if kind == "reset":
        validate_snapshot(msg["vertices"], msg["edges"])
    if kind == "observed":
        require(msg["post_revision"] == msg["revision"] + 1)
        validate_edits(msg["edits"])
    return msg
