"""LaTeX 质量检查与发布决策，隔离外部编译器，使用真实的项目与构建清单。"""

import importlib.util
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPT = (Path(__file__).resolve().parents[2] /
          "plugins/math-modeling/skills/math-modeling/tools/latex/scripts/latex_paper.py")
spec = importlib.util.spec_from_file_location("latex_paper", SCRIPT)
latex = importlib.util.module_from_spec(spec)
spec.loader.exec_module(latex)


class LatexPaperTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        template = self.root / "short.tex"
        template.write_text(r"\documentclass{article}\begin{document}Result: 42.\end{document}")
        project = latex.prepare_project(self.root / "paper", template_path=template)
        self.main = Path(project["main_tex"])
        self.pdf = self.root / "paper.pdf"

    def test_short_paper_and_explicit_constraints(self):
        for contest in latex.CONTESTS:
            with self.subTest(contest=contest):
                report = latex.inspect_paper(
                    self.main, contest=contest, quality_checks=True,
                    require_pdf=False, override_reason="source draft",
                )
                self.assertTrue(report["passed"], report["issues"])
                self.assertEqual(report["metrics"]["figures"], 0)
                self.assertTrue(report["warnings"])
        for limits in ({"min_figures": 1}, {"min_tables": 1}, {"min_content_units": 50},
                       {"min_equations": 1}, {"questions": ["q1"]}, {"max_pages": 20},
                       {"min_image_dpi": 150}, {"quality_checks": True}):
            with self.subTest(limits=limits):
                self.assertFalse(latex.inspect_paper(self.main, **limits)["passed"])

    def test_bound_resource_drift(self):
        data = self.root / "data.csv"
        copy = self.main.parent / "data.csv"
        data.write_text("value\n42\n")
        copy.write_bytes(data.read_bytes())
        self.assertFalse(latex.inspect_paper(self.main)["passed"])
        latex.bind_resource(self.main, data, copy.name)
        self.assertTrue(latex.inspect_paper(self.main)["passed"])
        data.write_text("value\n43\n")
        self.assertFalse(latex.inspect_paper(self.main)["passed"])

    def test_invalid_content(self):
        for body in ("", r"\cite{absent}", r"\includegraphics{missing.png}", "TODO"):
            with self.subTest(body=body):
                self.main.write_text(r"\begin{document}" + body + r"\end{document}")
                self.assertFalse(latex.inspect_paper(self.main)["passed"])

    def build_with_log(self, log, **options):
        def compile_tex(command, *, cwd, **kwargs):
            (cwd / "build/main.pdf").write_bytes(b"%PDF fixture")
            (cwd / "build/main.log").write_text(log)
            return subprocess.CompletedProcess(command, 0, "", "")

        with patch.object(latex.shutil, "which", side_effect=lambda name: name), \
             patch.object(latex, "_tool_version", return_value="test"), \
             patch.object(latex.subprocess, "run", side_effect=compile_tex):
            return latex.build_paper(self.main, publish_path=self.pdf, **options)

    def test_warning_policy_and_pdf_binding(self):
        log = r"Underfull \hbox (badness 1700)"
        self.assertFalse(self.build_with_log(log, strict_warnings=True)["passed"])
        self.assertFalse(self.pdf.exists())
        built = self.build_with_log(log)
        self.assertTrue(built["passed"])
        self.assertIn(log, built["warnings"])
        self.assertTrue(self.pdf.is_file())
        digest = latex.source_bundle_sha256(self.main)
        self.assertFalse(latex._verify_pdf_binding(self.main, self.pdf, digest)[1])
        self.pdf.write_bytes(b"changed")
        self.assertTrue(latex._verify_pdf_binding(self.main, self.pdf, digest)[1])

    def test_fatal_diagnostics_prevent_publication(self):
        for log in ("LaTeX Warning: Reference 'fig:one' on page 1 undefined.",
                    "Missing character: There is no ...", "! LaTeX Error: Failed."):
            with self.subTest(log=log):
                self.assertFalse(self.build_with_log(log)["passed"])
                self.assertFalse(self.pdf.exists())
