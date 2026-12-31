"""通过 CLI 验证图形审计与复现输入校验。只依赖标准库。"""

import json
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "plugins/math-modeling/skills/math-modeling/references/roles/编程手/scripts"
SVG = '<svg xmlns="http://www.w3.org/2000/svg"><path d="M 0 0 L 5 5"/></svg>'


def sample_png():
    def chunk(kind, payload):
        return (struct.pack(">I", len(payload)) + kind + payload
                + struct.pack(">I", zlib.crc32(kind + payload)))

    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 0, 0, 0, 0))
            + chunk(b"pHYs", struct.pack(">IIB", 3780, 3780, 1))  # 约 96 dpi
            + chunk(b"IDAT", zlib.compress(b"\x00\x00")) + chunk(b"IEND", b""))


class MathFigureTest(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.project = Path(work.name)

    def cli(self, script, *args, status=0):
        result = subprocess.run([sys.executable, SCRIPTS / script, *args], cwd=self.project,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, status, result.stdout + result.stderr)
        return result

    def audit(self, *args, **kwargs):
        result = self.cli("figure_audit.py", ".", "--strict", *args, **kwargs)
        return json.loads(result.stdout)

    def test_single_svg_and_optional_requirements(self):
        (self.project / "result_q1.svg").write_text(SVG)
        report = self.audit("--questions", "q1")
        self.assertTrue(report["ok"])
        self.assertEqual([i["severity"] for i in report["issues"]], ["WARN"])
        self.audit("--require-pair", status=1)
        self.audit("--questions", "q2", status=1)
        self.audit("--min-per-category", "1", status=1)
        for category in ("raw", "process", "result"):
            (self.project / f"{category}_q1.png").write_bytes(sample_png())
        self.audit("--questions", "q1", "--min-per-category", "1")
        self.audit("--min-per-category", "2", status=1)  # 多格式不能凑数

    def test_png_threshold_and_invalid_files(self):
        self.audit(status=1)
        png = sample_png()
        (self.project / "trend_grayscale.png").write_bytes(png)
        self.audit(status=1)
        path = self.project / "trend.png"
        path.write_bytes(png)
        self.assertTrue(self.audit()["ok"])
        self.audit("--min-dpi", "96")
        self.audit("--min-dpi", "300", status=1)
        path.write_bytes(png[:-4])
        self.audit(status=1)
        path.write_bytes(png)
        (self.project / "trend.svg").write_text("<html />")
        self.audit(status=1)

    def test_input_fingerprints(self):
        script = "repro_manifest.py"
        args = ["--project-root", "."]
        data = self.project / "input.csv"
        data.write_text("1\n")
        self.cli(script, *args, "--input", data.name, "--command", "python solve.py")
        manifest = self.project / "results/复现清单.json"
        original = manifest.read_bytes()
        self.cli(script, *args, "--verify")
        data.write_text("2\n")  # 等长改动必须由指纹检出
        self.cli(script, *args, "--verify", status=1)
        data.unlink()
        self.cli(script, *args, "--verify", status=1)
        self.assertEqual(original, manifest.read_bytes())
        manifest.write_text('{"input_files": []}')
        self.cli(script, *args, "--verify", status=1)


if __name__ == "__main__":
    unittest.main()
