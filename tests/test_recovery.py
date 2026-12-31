from pathlib import Path
from tempfile import TemporaryDirectory
import json
import unittest
from ecn.evaluator.job import run_job, verify_checkpoint, replay_tail, small_schedule
from ecn.evaluator.supervisor import Worker, package
from ecn.evaluator.session import episode
from ecn.evaluator.world import World
from ecn.learner.wire import encode


class Recovery(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.worker = self.root / "worker.pyz"
        package(self.worker)
        self.master = bytes([21]) * 32

    def test_across_phase_and_adaptive_fork(self):
        plan = list(small_schedule())
        for count in (8, 16, 17, 25):
            with self.subTest(count=count):
                root = self.root / str(count)
                run_job(self.worker, "B0", self.master, plan[:count], root)
                phase, index, mode = plan[count]
                checkpoint = verify_checkpoint(root)
                if phase == "adaptive" and index == 0:
                    checkpoint = (root / "inner-7.json").read_bytes()
                with Worker(self.worker, "B0", mode, checkpoint) as worker:
                    with (root / f"{phase}.jsonl").open("ab") as log:
                        episode(World(self.master), phase, index, worker.exchange, log)
                    expected = worker.checkpoint()
                self.assertEqual(
                    replay_tail(root, self.worker, self.master, plan=plan), expected
                )

    def test_promotion_process_death(self):
        root = self.root / "promotion"
        plan = list(small_schedule())
        run_job(self.worker, "ECN", self.master, plan[:15], root)
        before = verify_checkpoint(root)
        self.assertTrue(json.loads(before)["state"]["shadow"])
        world = World(self.master)
        with Worker(self.worker, "ECN", "inner", before) as worker:
            with (root / "inner.jsonl").open("ab") as log:

                def capture(raw):
                    response = worker.exchange(raw)
                    if b'"step":31' in raw and b'"kind":"stimulus"' in raw:
                        self.pending = worker.checkpoint()
                    if b'"step":31' in raw and b'"kind":"observed"' in raw:
                        self.promoted = worker.checkpoint()
                    return response

                episode(world, "inner", 7, capture, log)
            completed = worker.checkpoint()
        self.assertEqual(len(json.loads(self.promoted)["state"]["active"]), 1)
        lines = (root / "inner.jsonl").read_bytes().splitlines(keepends=True)
        for cut, expected in ((3, self.pending), (2, self.promoted), (0, completed)):
            with self.subTest(cut=cut):
                target = root / "inner.jsonl"
                target.write_bytes(b"".join(lines[:-cut] if cut else lines))
                self.assertEqual(
                    replay_tail(root, self.worker, self.master, plan=plan), expected
                )
        self.assertEqual(before, verify_checkpoint(root))

    def test_empty_edit_after_kill(self):
        k = World(self.master)
        reset, events = k.start("fit", 0)
        with (
            self.assertRaisesRegex(ValueError, "worker failure"),
            Worker(self.worker, "ECN", "fit") as worker,
        ):
            worker.exchange(encode(reset))
            for _ in range(32):
                worker.exchange(encode(next(events)))
                _, obs = next(events)
                response = worker.exchange(encode(obs))
                if not obs["edits"]:
                    checkpoint = worker.checkpoint()
                    worker.process.kill()
                    break
            else:
                self.fail("empty edit missing")
        with Worker(self.worker, "ECN", "fit", checkpoint) as restored:
            self.assertEqual(restored.exchange(encode(obs)), response)
            self.assertEqual(restored.checkpoint(), checkpoint)
            restored.abort()
