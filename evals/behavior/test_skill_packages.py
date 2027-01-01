"""Catch stale paths and missing trigger cases after merging or moving skills."""

import re
import unittest
from pathlib import Path
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[2]
ENTRIES = list(ROOT.glob("plugins/*/skills/*/SKILL.md"))


class SkillPackages(unittest.TestCase):
    def test_trigger_sets_match_installed_names(self):
        names = [entry.parent.name for entry in ENTRIES]
        cases = [case.stem for case in (ROOT / "evals/trigger").glob("*.json")]
        self.assertCountEqual(names, cases)

    def test_local_links_work_in_standalone_skills(self):
        for entry in ENTRIES:
            skill = entry.parent
            for doc in skill.rglob("*.md"):
                # Ignore code examples and display math such as f[x0,x1](x-x0).
                prose = re.sub(r"```.*?```|\$\$.*?\$\$", "", doc.read_text(), flags=re.S)
                for link in re.findall(r"\[[^\]\n]*\]\(([^)\s]+)\)", prose):
                    url = urlsplit(link)
                    if url.scheme or url.netloc or not url.path:
                        continue
                    with self.subTest(doc=doc.relative_to(ROOT), link=link):
                        path = (doc.parent / unquote(url.path)).resolve()
                        self.assertTrue(path.is_relative_to(skill) and path.exists(), path)
