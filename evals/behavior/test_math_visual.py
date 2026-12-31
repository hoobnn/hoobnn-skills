"""Exercise plotting preflight and actual figure file checks."""

import importlib.util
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
