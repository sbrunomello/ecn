import gzip
import os
from hashlib import sha256
from pathlib import Path
from .session import durable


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
    compressed = gzip.compress(raw, compresslevel=1, mtime=0)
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
        with durable(path / name) as handle:
            if handle.write(stored) != len(stored):
                raise OSError("short archive write")
            handle.flush()
            if not getattr(handle, "write_through", False):
                os.fsync(handle.fileno())
        restore(path, record)
    return record


def archive_file(source, paths, chunk_size=4 << 20):
    if not 0 < chunk_size <= 4 << 20:
        raise ValueError("invalid chunk size")
    chunks = []
    total = 0
    original = sha256()
    with source.open("rb") as handle:
        while raw := handle.read(chunk_size):
            original.update(raw)
            name = f"{source.name}.{len(chunks):06d}"
            record = archive(raw, paths, name)
            chunks.append(dict(record, offset=total))
            total += len(raw)
    return dict(
        name=source.name,
        raw_bytes=total,
        raw_sha256=original.hexdigest(),
        stored_bytes=sum(c["stored_bytes"] for c in chunks),
        chunks=chunks,
    )


def verify_file(directory, manifest, handle=None):
    original = sha256()
    total = 0
    for i, record in enumerate(manifest["chunks"]):
        expected = f"{manifest['name']}.{i:06d}"
        if record["offset"] != total or record["name"] != expected:
            raise ValueError("invalid chunk order")
        raw = restore(directory, record)
        if handle is not None and handle.write(raw) != len(raw):
            raise OSError("short restore write")
        original.update(raw)
        total += len(raw)
    if total != manifest["raw_bytes"] or original.hexdigest() != manifest["raw_sha256"]:
        raise ValueError("restored file mismatch")


def restore_file(directory, manifest, output):
    with durable(output) as handle:
        verify_file(directory, manifest, handle)
        handle.flush()
        if not getattr(handle, "write_through", False):
            os.fsync(handle.fileno())
