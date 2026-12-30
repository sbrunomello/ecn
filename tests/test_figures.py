from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import json
import importlib.util

from ecn.figures import plots, paired


class Figures(unittest.TestCase):
    def test_pairing(self):
        rows = json.loads(Path("evidence/goal-02/conformance.json").read_bytes())[
            "methods"
        ]
        pairs = paired(rows)
        self.assertAlmostEqual(
            pairs["B4"], rows["B4"]["frozen"]["loss"] - rows["ECN"]["frozen"]["loss"]
        )
        del rows["B4"]
        with self.assertRaises(ValueError):
            paired(rows)

    @unittest.skipUnless(
        importlib.util.find_spec("matplotlib"), "offline plotting environment"
    )
    def test_repeat(self):
        result = json.loads(Path("evidence/goal-02/conformance.json").read_bytes())[
            "methods"
        ]
        with TemporaryDirectory() as root:
            paths = [Path(root) / name for name in ("a", "b")]
            for path in paths:
                plots([result], path, "conformance")
            self.assertEqual(
                (paths[0] / "paired.png").read_bytes(),
                (paths[1] / "paired.png").read_bytes(),
            )
            self.assertTrue((paths[0] / "chart-data.json").exists())
            with self.assertRaises(ValueError):
                plots([result], Path(root) / "pilot", "pilot")
