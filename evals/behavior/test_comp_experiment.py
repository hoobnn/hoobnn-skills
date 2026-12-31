"""Check experimental evidence on small, local datasets."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ASSETS = Path(__file__).resolve().parents[2] / "plugins/comp-kit/skills/comp-experiment/assets"


class ExperimentTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def cli(self, script, *args, status=0):
        out = self.root / "result.json"
        out.unlink(missing_ok=True)
        result = subprocess.run([sys.executable, "-B", ASSETS / script, "--out", out, *args],
                                cwd=self.root, text=True, capture_output=True)
        self.assertEqual(result.returncode, status, result.stderr + result.stdout)
        if status:
            self.assertFalse(out.exists())
        else:
            return json.loads(out.read_text())

    def test_thresholds_are_explicit(self):
        args = ["analytic", "accuracy", "--n", "100"]
        result = self.cli("step_resolution.py", *args)
        self.assertEqual(result["step"], 0.01)
        self.assertIsNone(result["gate_min_gain"])
        custom = self.cli("step_resolution.py", "--gain-steps", "2", *args)
        self.assertEqual(custom["gate_min_gain"], 0.02)
        rare = self.cli("step_resolution.py", "analytic", "macro-f1", "--support", "x:1,y:20", "--assumed-f1", "1")
        self.assertEqual(rare["per_class"]["x"]["flip_one"], 0.5)
        self.cli("step_resolution.py", "analytic", "accuracy", "--n", "0", status=1)

    def test_exposure_matches_distinct_ids_and_truth(self):
        (self.root / "a").write_text("id,label\n01,0\n1,0\n")
        (self.root / "b").write_text("id,label\n1,0\n01,1\n")
        truth = self.root / "truth"
        truth.write_text("id,y_true\n1,0\n01,1\n")
        args = ["exposure.py", "--anchor", "a", "--cand", "b", "--truth", "truth"]
        result = self.cli(*args)
        self.assertEqual((result["changed"], result["total"], result["net_equiv_instances"]), (1, 2, 1))
        self.assertIsNone(result["noise_band"])
        truth.write_text("id,y_true\n1,0\n2,1\n")
        self.cli(*args, status=2)

    def test_paired_groups_need_independent_sources(self):
        data = self.root / "dev"
        args = ["paired_bootstrap.py", "--file", "dev", "--group-col", "g", "--true-col", "y",
                "--a-col", "a", "--b-col", "b", "--metric", "mae", "--n-boot", "10"]
        data.write_text("g,y,a,b\n01,1,0,1\n1,2,3,2\n")
        self.assertEqual(self.cli(*args)["ci"], [1, 1])
        data.write_text("g,y,a,b\nx,1,0,1\nx,2,3,2\n")
        self.cli(*args, status=2)

    def test_leak_probe_keeps_related_samples_together(self):
        (self.root / "probe").write_text("group,label,x\n01,0,0\n01,0,0\n1,1,1\n1,1,1\n")
        args = ["leak_probe.py", "--csv", "probe", "--folds"]
        result = self.cli(*args, "2")
        self.assertEqual(result["random_stratified"]["accuracy"], 1)
        self.assertEqual(result["group_kfold"]["accuracy"], 0)
        self.cli(*args, "3", status=2)


if __name__ == "__main__":
    unittest.main()
