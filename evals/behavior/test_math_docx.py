"""Validate actual short DOCX files against explicit requirements and structural mistakes."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

try:
    from docx import Document
except ImportError:
    Document = None


SCRIPT = (Path(__file__).resolve().parents[2] /
          "plugins/math-modeling/skills/math-modeling/tools/docx/scripts/paper_format.py")


@unittest.skipIf(Document is None, "requires python-docx")
class DocxTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "论文.docx"
        self.doc = Document()
        for text in ("产量估计", "摘 要", "以样本均值估计总体均值。", "关键词：估计",
                     "估计方法见文献[1]。", "参考文献", "[1] 测试用参考条目。"):
            self.doc.add_paragraph(text)

    def validate(self, *args, ok=True):
        self.doc.save(self.path)
        result = subprocess.run([sys.executable, str(SCRIPT), "validate", str(self.path), *args],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0 if ok else 1, result.stderr + result.stdout)
        report = json.loads(result.stdout)
        self.assertEqual(report["passed"], ok)
        self.assertEqual(bool(report["issues"]), not ok)
        return report

    def test_short_paper_needs_no_filler(self):
        result = self.validate("--rendered-pages", "2")
        self.assertEqual(result["metrics"]["figures"], 0)
        self.assertEqual(result["warnings"], [])
        self.doc.paragraphs[0].text = "质检样本均值估计"
        self.assertTrue(self.validate("--rendered-pages", "2")["warnings"])

    def test_explicit_requirements(self):
        self.validate("--min-figures", "1", ok=False)
        self.validate("--max-pages", "2", ok=False)
        self.validate("--max-pages", "2", "--rendered-pages", "3", ok=False)
        self.validate("--max-pages", "2", "--rendered-pages", "2")

    def test_missing_reference_and_format_residuals(self):
        for text in ("引用[2]。", "[待补充] 见[1]。", "**均值**的定义见[1]。"):
            with self.subTest(text=text):
                self.doc.paragraphs[4].text = text
                self.validate("--rendered-pages", "2", ok=False)

    def test_uncited_note_and_required_bibliography(self):
        self.doc = Document()
        for text in ("样本均值", "摘要", "关键词: 估计", "均值为 5。"):
            self.doc.add_paragraph(text)
        self.assertTrue(self.validate("--rendered-pages", "1")["warnings"])
        self.validate("--require-references", ok=False)
        self.doc.add_paragraph("估计方法见[1]。")
        self.validate(ok=False)

    def test_english_table_and_body_reference(self):
        self.doc = Document()
        self.doc.add_paragraph("Summary Sheet")
        self.doc.add_paragraph("Table 1. Estimated yield", style="Caption")
        self.doc.add_table(rows=1, cols=1).cell(0, 0).text = "5"
        reference = self.doc.add_paragraph("Table 1 shows the mean.")
        self.validate("--contest", "mcm-icm", "--min-tables", "1")
        reference.text = "See Table 2 for the mean."
        self.validate("--contest", "mcm-icm", ok=False)
