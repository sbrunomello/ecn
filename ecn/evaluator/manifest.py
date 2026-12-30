"""Evaluator-only manifest validation. No seed generation during conformance."""

from hashlib import sha256
import re


def draw_table(random_bytes):
    table = b"".join(
        f"pilot\t{i}\t{random_bytes(32).hex()}\n".encode("ascii") for i in range(4)
    )
    load_pilot(table, sha256(table).hexdigest())
    return table


def load_pilot(raw, commitment):
    if sha256(raw).hexdigest() != commitment:
        raise ValueError("seed commitment mismatch")
    lines = raw.splitlines(keepends=True)
    if len(lines) != 4:
        raise ValueError("incorrect pilot size")
    masters = []
    for i, line in enumerate(lines):
        match = re.fullmatch(
            rb"pilot\t" + str(i).encode() + rb"\t([a-f0-9]{64})\n", line
        )
        if not match:
            raise ValueError("invalid canonical seed table")
        master = bytes.fromhex(match[1].decode())
        if master == bytes(32) or master in masters:
            raise ValueError("invalid master")
        masters.append(master)
    return tuple(masters)
