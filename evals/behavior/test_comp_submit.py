"""Run the submission templates in a disposable contest workspace, without a platform."""

import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

ASSETS = Path(__file__).resolve().parents[2] / "plugins/comp-kit/skills/comp-submit/assets"


class SubmissionTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.src = self.root / "src"
        self.src.mkdir()
        (self.root / "dev.json").write_text('{"dev_metric": 4, "cost_metric": 1, "bottleneck_metric": 2}')
        (self.root / "anchor").write_text("a")
        (self.root / "out").write_text("b")
        self.candidate = ["--dev-pred", "dev.json", "--package", "out", "--anchor-package", "anchor"]

    def cli(self, script, *args, status=0):
        result = subprocess.run([sys.executable, "-B", script, *args], cwd=self.root,
                                text=True, capture_output=True)
        self.assertEqual(result.returncode, status, result.stderr + result.stdout)
        return result.stdout

    def configure(self):
        shutil.copy(ASSETS / "check_submission.py", self.src / "rules.py")
        (self.src / "check_submission.py").write_text("""
import rules
rules.MANIFEST = {"kind": "file", "filename": "out", "entries": {"out": rules.File(max_mb=1)}}
raise SystemExit(rules.main())
""")
        shutil.copy(ASSETS / "gate_candidate.py", self.src)
        (self.src / "evaluate.py").write_text("""
import gate_candidate as gate
import json
gate.ANCHOR.update(package="anchor", dev_metric=3, cost_metric=1, bottleneck_metric=2)
gate.MIN_GAIN = gate.MIN_EXPOSURE = 1
gate.measure_dev = lambda path: json.loads(path.read_text())
gate.measure_exposure = lambda p, a: {"changed": int(p.read_bytes() != a.read_bytes()), "total": 1}
gate.REGRESSION = [{"dev": "dev.json", "pkg": "out", "expect_admitted": False, "note": "same as anchor"}]
raise SystemExit(gate.main())
""")

    def test_templates_do_not_authorize_unconfigured_inputs(self):
        self.cli(ASSETS / "check_submission.py", "out", status=2)
        self.cli(ASSETS / "gate_candidate.py", *self.candidate, status=2)
        self.cli(ASSETS / "gate_candidate.py", "--regression", status=2)
        self.configure()
        self.cli("src/evaluate.py", "--dev-pred", "dev.json", status=2)
        self.cli("src/evaluate.py", "--dev-pred", "dev.json", "--package", "missing", status=2)

    def test_fingerprint_and_admission(self):
        self.configure()
        sha = hashlib.sha256(b"b").hexdigest()
        self.cli("src/check_submission.py", "out", "--expect-sha256", sha)
        self.cli("src/evaluate.py", *self.candidate, "--out", "verdict.json")
        self.assertTrue(json.loads((self.root / "verdict.json").read_text())["admitted"])
        self.cli("src/evaluate.py", "--regression", status=1)
        (self.root / "out").write_text("a")
        self.cli("src/check_submission.py", "out", "--expect-sha256", sha, status=1)
        self.cli("src/evaluate.py", *self.candidate, "--out", "verdict.json", status=1)
        result = json.loads((self.root / "verdict.json").read_text())
        self.assertFalse(result["admitted"])
        self.assertFalse(result["gates"]["exposure"]["pass"])
        self.cli("src/evaluate.py", "--regression")

    def test_csv_and_zip_match_official_sample(self):
        self.configure()
        (self.src / "table.py").write_text("""
import rules, sys
kind = "zip" if sys.argv[1].endswith(".zip") else "file"
spec = rules.Table(columns=["id", "score"], demo="demo.csv", lock_to_demo=["id"], no_nan=["score"])
rules.MANIFEST = {"kind": kind, "filename": sys.argv[1], "entries": {"out.csv": spec}}
raise SystemExit(rules.main())
""")
        correct = "id,score\n01,0.4\n1,0.6\n"
        (self.root / "demo.csv").write_text(correct)
        csv = self.root / "out.csv"
        csv.write_text(correct)
        self.cli("src/table.py", csv.name)
        for invalid in ("id,score\n1,0.4\n1,0.6\n", "id,score\n01,0.4\n1,\n"):
            csv.write_text(invalid)
            self.cli("src/table.py", csv.name, status=1)
        csv.unlink()
        csv.mkdir()
        self.cli("src/table.py", csv.name, status=1)
        package = self.root / "out.zip"
        with zipfile.ZipFile(package, "w") as archive:
            archive.writestr("out.csv", correct)
        self.cli("src/table.py", package.name)
        with zipfile.ZipFile(package, "a") as archive:
            archive.writestr("unwanted.txt", "extra")
        self.cli("src/table.py", package.name, status=1)

    def test_format_rejection_cannot_pass_a_negative_regression(self):
        self.configure()
        (self.root / "out").write_bytes(b"x" * (2**20 + 1))
        self.cli("src/evaluate.py", *self.candidate, status=1)
        self.cli("src/evaluate.py", "--regression", status=1)

    def test_receipt_evidence_and_calibration(self):
        tool = ASSETS / "receipts.py"
        good = {
            "competition": "example", "board": "A", "submitted_at": "2026-01-01T00:00:00Z",
            "artifact": {"path": "out", "sha256": hashlib.sha256(b"b").hexdigest(), "bytes": 1},
            "quota": {"before": 2, "after": 1}, "remote_readback": {"sha256_match": True},
        }
        db = self.root / "docs/receipts.jsonl"
        for change in [{"quota": {}}, {"quota": {"before": 2}}, {"quota": {"before": 2, "after": 2}},
                       {"quota": {"before": 1, "after": False}}, {"remote_readback": {}},
                       {"platform_record": {"visible": False}},
                       {"artifact": {**good["artifact"], "sha256": "abc"}}, {}]:
            with self.subTest(change=change):
                (self.root / "row.json").write_text(json.dumps({**good, **change}))
                self.cli(tool, "add", "row.json")
                self.assertEqual(json.loads(db.read_text().splitlines()[-1])["verifiable"], not change)
        bad = {**good, "quota": {}, "score": 3, "submitted_at": "old", "verifiable": True}
        db.write_text(json.dumps(bad) + "\n" + json.dumps(good) + "\n")
        before = db.read_bytes()
        for score in ("NaN", "inf", "1e999"):
            self.cli(tool, "score", good["submitted_at"], "--score", score, status=2)
            self.assertEqual(db.read_bytes(), before)
        (self.root / "row.json").write_text(json.dumps({**good, "score": float("nan")}))
        self.cli(tool, "add", "row.json", status=2)
        self.assertEqual(db.read_bytes(), before)
        self.cli(tool, "score", good["submitted_at"], "--score", "4")
        report = self.cli(tool, "calibrate")
        self.assertIn(good["submitted_at"][:10], report)
        self.assertNotIn("old", report)


if __name__ == "__main__":
    unittest.main()
