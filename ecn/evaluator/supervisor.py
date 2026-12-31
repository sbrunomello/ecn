"""Process transport for conformance. The pilot additionally requires OS confinement."""

import json
import os
from pathlib import Path
import subprocess
import sys
from threading import Timer
from time import monotonic
from zipfile import ZipFile, ZipInfo

from ecn.learner.wire import decode, encode, require, probabilities, unique
from ecn.learner.worker import FRAME_LIMIT
from .budget import check


def launch(path):
    environment = {
        k: os.environ[k] for k in ("SystemRoot", "WINDIR") if k in os.environ
    }
    return subprocess.Popen(
        [sys.executable, "-I", "-S", "-B", str(path)],
        cwd=path.parent,
        env=environment,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        close_fds=True,
    )


def package(path):
    root = Path(__file__).resolve().parents[1]
    sources = [root / "__init__.py", *sorted((root / "learner").glob("*.py"))]
    with ZipFile(path, "x") as archive:
        for source in sources:
            archive.writestr(
                ZipInfo(source.relative_to(root.parent).as_posix()), source.read_bytes()
            )
        archive.writestr(
            ZipInfo("__main__.py"), "from ecn.learner.worker import framed\nframed()\n"
        )


class Worker:
    def __init__(
        self,
        path,
        method,
        phase,
        checkpoint=None,
        seconds=1800,
        audit_sink=None,
        launcher=launch,
        metrics_sink=None,
    ):
        self.path = path.resolve()
        self.launcher = launcher
        self.init = dict(
            method=method,
            phase=phase,
            checkpoint=checkpoint.decode() if checkpoint else None,
        )
        self.seconds = seconds
        self.audit = []
        self.audit_sink = audit_sink
        self.metrics_sink = metrics_sink
        self.expired = False
        self.process = None
        self.timer = None
        self.last = None
        self.shadow = None
        self.job = None
        self.usage = {}
        self.latencies = {}

    def __enter__(self):
        require(self.seconds <= 1800, "invalid deadline")
        if self.seconds <= 0:
            raise TimeoutError("learner deadline")
        self.started = monotonic()
        self.process = self.launcher(self.path)
        self.timer = Timer(self.seconds, self._expire)
        self.timer.start()
        try:
            if sys.platform == "win32":
                from .windows import Job

                self.job = Job(self.process)
                if hasattr(self.process, "resume"):
                    self.process.resume()
            require(
                self._request(self.init) == {"ready": True},
                "worker rejected initialization",
            )
        except BaseException:
            self.abort()
            raise
        return self

    def _expire(self):
        self.expired = True
        self.process.kill()

    def abort(self):
        if self.timer:
            self.timer.cancel()
        if self.process and not self.process.stdout.closed:
            self.process.kill()
            self.process.wait()
            self.process.stdin.close()
            self.process.stdout.close()
        if self.job:
            self.job.close()
            self.job = None
        if self.process and hasattr(self.process, "resume") and self.process._handle:
            self.process.__exit__()

    def resources(self):
        stats = self.job.resources() if self.job else {}
        stats["learner_wall"] = monotonic() - self.started
        check(learner_wall=stats["learner_wall"])
        if self.job:
            check(learner_rss=stats["learner_rss"])
            require(stats["cpus"] == 1, "learner affinity")
        return stats

    def __exit__(self, exc_type, *_):
        if exc_type or self.process.stdin.closed:
            self.abort()
            return
        try:
            self.usage = self.resources()
            self.process.stdin.close()
            require(self.process.wait() == 0 and not self.expired, "worker failure")
        finally:
            self.abort()

    def _request(self, request):
        payload = encode(request)
        require(len(payload) <= FRAME_LIMIT, "control frame limit")
        try:
            self.process.stdin.write(payload)
            self.process.stdin.flush()
            raw = self.process.stdout.readline(FRAME_LIMIT + 1)
        except OSError:
            if self.expired:
                raise TimeoutError("learner deadline") from None
            raise
        if self.expired:
            raise TimeoutError("learner deadline")
        self.resources()
        require(
            0 < len(raw) <= FRAME_LIMIT and raw.endswith(b"\n"),
            "missing or oversized frame",
        )
        response = json.loads(raw, object_pairs_hook=unique)
        require(
            type(response) is dict and "error" not in response,
            "worker rejected request",
        )
        return response

    def checkpoint(self):
        reply = self._request({"checkpoint": True})
        require(reply.keys() == {"checkpoint"})
        return reply["checkpoint"].encode()

    def exchange(self, raw):
        msg = decode(raw)
        start = monotonic()
        reply = self._request({"message": raw.decode()})
        self.latencies.setdefault(msg["kind"], []).append(monotonic() - start)
        require(reply.keys() == {"message", "audit", "measured"})
        measured = reply["measured"]
        require(
            type(measured) is dict
            and len(measured) <= 20
            and all(type(v) is int and v >= 0 for v in measured.values()),
            "invalid work counters",
        )
        response = reply["message"].encode()
        audit = reply["audit"]
        self.shadow = None
        if msg["kind"] == "stimulus":
            require(decode(response)["kind"] == "forecast")
            require(audit.keys() <= {"shadow", "components"})
            if "shadow" in audit:
                probabilities(audit["shadow"])
                self.shadow = audit["shadow"]
            if "components" in audit:
                parts = audit["components"]
                require(1 <= len(parts) <= 33 and parts[0][0] is None)
                expected = decode(response)["probabilities"]
                require(all(len(part) == 5 for _, part in parts))
                require(
                    [sum(part[i] for _, part in parts) for i in range(5)] == expected
                )
        elif msg["kind"] == "observed":
            require(decode(response)["kind"] == "ack")
            if audit:
                require(audit.keys() == {"credit"} and len(audit["credit"]) <= 33)
                require(abs(sum(value for _, value in audit["credit"]) - 1) <= 1e-12)
        else:
            require(not response and not audit)
        if audit and self.last != raw:
            record = dict(episode=msg["episode"], step=msg["step"], **audit)
            if self.audit_sink:
                self.audit_sink(record)
            else:
                require(len(self.audit) < 65536, "audit capacity")
                self.audit.append(record)
        if self.metrics_sink and self.last != raw:
            self.metrics_sink(
                dict(
                    episode=msg["episode"],
                    kind=msg["kind"],
                    step=msg.get("step"),
                    roundtrip_ns=round(self.latencies[msg["kind"]][-1] * 1e9),
                    **measured,
                )
            )
        self.last = raw
        return response
