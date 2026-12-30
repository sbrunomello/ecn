from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from ecn.evaluator.archive import archive_file, restore_file
from ecn.evaluator.manifest import load_pilot, draw_table


class Storage(unittest.TestCase):
    def test_mock_draw(self):
        samples = iter(bytes([i]) * 32 for i in range(1, 5))
        table = draw_table(lambda n: next(samples))
        self.assertEqual(
            load_pilot(table, sha256(table).hexdigest()),
            tuple(bytes([i]) * 32 for i in range(1, 5)),
        )
        with self.assertRaises(ValueError):
            draw_table(lambda n: bytes([1]) * n)

    def test_seed_table(self):
        data = b"".join(f"pilot\t{i}\t{i + 1:064x}\n".encode() for i in range(4))
        self.assertEqual(len(load_pilot(data, sha256(data).hexdigest())), 4)
        for bad in (
            data[:-1],
            data.replace(b"pilot", b"confirm"),
            data.replace(b"0001", b"0002"),
            data.replace(b"0001", b"0000"),
            data.replace(b"\t1\t", b"\t0\t"),
        ):
            with self.assertRaises(ValueError):
                load_pilot(bad, sha256(bad).hexdigest())
        with self.assertRaises(ValueError):
            load_pilot(data, "0" * 64)

    def test_chunks(self):
        with TemporaryDirectory() as root:
            base = Path(root)
            paths = [base / "one", base / "two"]
            source = base / "trace"
            source.write_bytes(b"hello" * 300 + bytes(range(256)))
            manifest = archive_file(source, paths, chunk_size=256)
            for i, path in enumerate(paths):
                result = base / f"result-{i}"
                restore_file(path, manifest, result)
                self.assertEqual(result.read_bytes(), source.read_bytes())
            manifest["chunks"].reverse()
            with self.assertRaises(ValueError):
                restore_file(paths[0], manifest, base / "bad")
