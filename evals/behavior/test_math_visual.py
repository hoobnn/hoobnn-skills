"""Exercise plotting preflight and actual figure file checks."""

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parents[2] / "plugins/math-modeling/skills/math-modeling/tools/figure/scripts"


class VisualChecks(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name)

    def check_status(self, expected, tool, *args):
        result = subprocess.run(
            [sys.executable, SCRIPTS / tool, *args], cwd=self.directory,
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)

    def test_preflight(self):
        self.check_status(0, "validate_figure.py", "--self-test")

    def test_profile_reports_observed_group_sizes(self):
        data = self.directory / "results.csv"
        data.write_text("group,value\nA,0.1\nA,0.2\nB,0.3\nB,0.4\nB,0.5\n")
        command = [sys.executable, SCRIPTS / "profile_data.py", data, "--group", "group"]
        report = json.loads(subprocess.check_output([*command, "--json"], cwd=self.directory))
        self.assertEqual(report["columns"]["group"]["type"], "categorical")
        groups = report["group_summary"]
        self.assertEqual(groups["min_n_per_group"], 2)
        self.assertEqual(groups["median_n_per_group"], 2.5)
        self.assertEqual(groups["max_n_per_group"], 3)
        self.check_status(0, "profile_data.py", data, "--group", "group")
        data.write_text("group,value\n")
        empty = json.loads(subprocess.check_output([*command, "--json"], cwd=self.directory))
        self.assertIsNone(empty["group_summary"])
        self.assertEqual(empty["suggestions"], [])

    def test_directory_requires_a_real_figure(self):
        self.check_status(2, "check_figure.py", ".", "--strict")
        chart = self.directory / "plot.svg"
        chart.write_text('<svg xmlns="http://www.w3.org/2000/svg"><text>OK</text></svg>')
        self.check_status(0, "check_figure.py", ".", "--strict")
        chart.write_text("<svg>")
        self.check_status(2, "check_figure.py", ".", "--strict")

    @unittest.skipUnless(importlib.util.find_spec("PIL"), "Pillow required")
    def test_raster_targets_are_opt_in(self):
        from PIL import Image
        chart = self.directory / "plot.png"
        image = Image.new("RGB", (300, 100))
        image.save(chart)
        self.check_status(0, "check_figure.py", chart, "--strict")
        self.check_status(2, "check_figure.py", chart, "--min-dpi", "100", "--strict")
        image.save(chart, dpi=(300, 100))
        self.check_status(0, "check_figure.py", chart, "--strict")
        self.check_status(2, "check_figure.py", chart, "--min-dpi", "300", "--strict")
        self.check_status(0, "check_figure.py", chart, "--width-in", "1", "--height-in", "1", "--strict")
        self.check_status(2, "check_figure.py", chart, "--width-in", "1", "--height-in", "2", "--strict")
