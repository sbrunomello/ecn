import gzip
import os
from hashlib import sha256
from pathlib import Path


def digest(data):
    return sha256(data).hexdigest()


def restore(directory, record):
    stored = (directory / record["name"]).read_bytes()
    if (
        len(stored) != record["stored_bytes"]
        or digest(stored) != record["stored_sha256"]
    ):
        raise ValueError("stored checksum mismatch")
    raw = gzip.decompress(stored) if record["codec"] == "gzip" else stored
    if len(raw) != record["raw_bytes"] or digest(raw) != record["raw_sha256"]:
        raise ValueError("decoded checksum mismatch")
    return raw


def archive(raw, paths, name):
    if (
        len(paths) != 2
        or paths[0].resolve() == paths[1].resolve()
        or Path(name).name != name
    ):
        raise ValueError("invalid archive destinations")
    compressed = gzip.compress(raw, mtime=0)
    codec = "gzip" if len(compressed) < len(raw) else "identity"
    stored = compressed if codec == "gzip" else raw
    record = dict(
        name=name,
        codec=codec,
        raw_bytes=len(raw),
        stored_bytes=len(stored),
        raw_sha256=digest(raw),
        stored_sha256=digest(stored),
    )
    for path in paths:
        path.mkdir(parents=True, exist_ok=True)
        with (path / name).open("xb") as handle:
            handle.write(stored)
            handle.flush()
            os.fsync(handle.fileno())
        restore(path, record)
    return record
