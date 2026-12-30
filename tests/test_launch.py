import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from ecn.evaluator.launch import authorize, launch_pilot
from ecn.evaluator.launch import verify_placement, verify_alias, SHARED_PLAN


class Launch(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.config = Path("configs/e01-v2.json")
        self.manifest = self.root / "pilot.json"
        self.data = dict(
            owner="fixture",
            approval="test-only",
            host="fixture",
            backend="AppContainer",
            staging=str(self.root),
            archives=[str(self.root / "a"), str(self.root / "b")],
            reservations=["one", "two"],
            seed_table=str(self.root / "missing.tsv"),
            commitment="a" * 64,
        )
        for path in self.data["archives"]:
            Path(path).mkdir()
        self.manifest.write_text(json.dumps(self.data))

    def test_unapproved(self):
        with self.assertRaises(ValueError):
            launch_pilot(self.config, self.root / "absent.json")
        del self.data["approval"]
        self.manifest.write_text(json.dumps(self.data))
        with self.assertRaises(ValueError):
            authorize(self.config, self.manifest)

    def test_shared_volume(self):
        with patch("ecn.evaluator.launch.node", return_value="fixture"):
            with self.assertRaisesRegex(ValueError, "independent"):
                authorize(self.config, self.manifest)

    def test_shared_disk(self):
        with self.assertRaisesRegex(ValueError, "physical"):
            verify_placement([{0, 1}, {1, 2}])
        verify_placement([{0}, {1}])
        with self.assertRaises(ValueError):
            verify_placement([set(), {1}])

    def test_owner_exception_is_bound_to_four_paths(self):
        self.data["capacity_plan_sha256"] = SHARED_PLAN
        self.manifest.write_text(json.dumps(self.data))
        with patch("ecn.evaluator.launch.node", return_value="fixture"):
            with self.assertRaisesRegex(ValueError, "layout"):
                authorize(self.config, self.manifest)
        verify_placement([{1}] * 4, shared=True)
        with self.assertRaisesRegex(ValueError, "physical"):
            verify_placement([{1}, {1}, {1}, {2}], shared=True)

    def test_owner_exception_charges_both_replicas_and_staging(self):
        from types import SimpleNamespace

        staging = self.root / "stage"
        private = self.root / "private"
        staging.mkdir()
        private.mkdir()
        self.data.update(
            capacity_plan_sha256=SHARED_PLAN,
            staging=str(staging),
            seed_table=str(private / "seeds.tsv"),
        )
        self.manifest.write_text(json.dumps(self.data))
        space = SimpleNamespace(free=(40 << 30) - 1)
        with (
            patch("ecn.evaluator.launch.node", return_value="fixture"),
            patch("ecn.evaluator.launch.STAGING", staging),
            patch("ecn.evaluator.launch.PRIVATE", private),
            patch(
                "ecn.evaluator.launch.ARCHIVES", list(map(Path, self.data["archives"]))
            ),
            patch("ecn.evaluator.launch.disk_usage", return_value=space),
        ):
            with self.assertRaisesRegex(ValueError, "combined capacity"):
                authorize(self.config, self.manifest)
            space.free += 1
            self.assertEqual(
                authorize(self.config, self.manifest)["capacity"], 16 << 30
            )

    def test_alias_control(self):
        self.assertEqual(verify_alias([b"one", b"one"]), True)
        with self.assertRaises(ValueError):
            verify_alias([b"one", b"two"])

    def test_no_entropy_before_probe(self):
        self.data["commitment"] = "draw"
        with (
            patch("ecn.evaluator.launch.authorize", return_value=self.data),
            patch(
                "ecn.evaluator.launch.probe",
                side_effect=ValueError("preflight failure"),
            ),
            patch("ecn.evaluator.launch.urandom") as entropy,
        ):
            with self.assertRaisesRegex(ValueError, "preflight"):
                launch_pilot(self.config, self.manifest)
            entropy.assert_not_called()

    def test_mismatched_plan(self):
        self.data["capacity_plan_sha256"] = "0" * 64
        self.manifest.write_text(json.dumps(self.data))
        with patch("ecn.evaluator.launch.node", return_value="fixture"):
            with self.assertRaisesRegex(ValueError, "plan"):
                authorize(self.config, self.manifest)

    def test_denied_before_seed_read(self):
        with (
            patch("ecn.evaluator.launch.authorize", return_value=self.data),
            patch(
                "ecn.evaluator.launch.probe", side_effect=ValueError("canary failure")
            ),
        ):
            with self.assertRaisesRegex(ValueError, "canary failure"):
                launch_pilot(self.config, self.manifest)
        self.assertFalse((self.root / "missing.tsv").exists())
