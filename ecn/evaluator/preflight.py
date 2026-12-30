"""Synthetic capability check. Never run a probe against actual private artifacts."""

from pathlib import Path
import sys
from .storage import Scratch
from zipfile import ZipFile

from .supervisor import launch

PROBE = """import sys
from pathlib import Path
path = Path(sys.stdin.readline().strip())
try:
    with path.open("rb") as handle:
        handle.read(1)
except PermissionError:
    print("denied")
else:
    print("readable")
"""


def canary(launcher=launch, parent=None):
    with Scratch(dir=parent) as root:
        path = Path(root)
        private = path / "private"
        private.mkdir()
        sample = private / "synthetic.txt"
        sample.write_bytes(b"test")
        package = path / "worker" / "probe.pyz"
        package.parent.mkdir()
        with ZipFile(package, "x") as archive:
            archive.writestr("__main__.py", PROBE)
        with launcher(package) as process:
            job = None
            try:
                if sys.platform == "win32":
                    from .windows import Job

                    job = Job(process)
                    if hasattr(process, "resume"):
                        process.resume()
                data, _ = process.communicate((str(sample) + "\n").encode(), timeout=30)
                if process.returncode != 0 or data.strip() not in (
                    b"denied",
                    b"readable",
                ):
                    raise RuntimeError("invalid probe response")
                return data.strip() == b"denied"
            finally:
                if job:
                    job.close()
                if process.poll() is None:
                    process.kill()


if __name__ == "__main__":
    denied = canary()
    print("Synthetic private read:", "denied" if denied else "ALLOWED")
    raise SystemExit(0 if denied else 1)
