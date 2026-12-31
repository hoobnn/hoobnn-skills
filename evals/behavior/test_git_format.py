"""Exercise both standalone commitlint templates with Husky in disposable Git repos."""

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SKILL = ROOT / "plugins/git-kit/skills/gitmoji-commitlint-setup"
MODULES = ROOT / "node_modules"


@unittest.skipUnless((MODULES / "husky").exists(), "Install repository devDependencies first")
class GitFormatTests(unittest.TestCase):
    def test_templates_and_hook(self):
        node = subprocess.check_output(["node", "-p", "process.execPath"], text=True).strip()
        for style, kind in [("emoji", "commonjs"), ("plain", "module")]:
            with self.subTest(style=style), tempfile.TemporaryDirectory() as temp:
                home = Path(temp)
                repo = home / "test repo"
                repo.mkdir()
                env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "XDG_"))}
                env.update(HOME=temp, HUSKY="1", GIT_CONFIG_NOSYSTEM="1",
                           PATH=str(Path(node).parent) + os.pathsep + env["PATH"])

                def run(*args, check=True):
                    return subprocess.run(args, cwd=repo, env=env, check=check,
                                          text=True, capture_output=True)

                run("git", "init", "--quiet", "--template=")
                (repo / "node_modules").symlink_to(MODULES, target_is_directory=True)
                (repo / "package.json").write_text('{"type": "' + kind + '"}')
                shutil.copyfile(SKILL / f"assets/commitlint.config.{style}.js",
                                repo / "commitlint.config.cjs")
                run(node, MODULES / "husky/bin.js")
                hook = repo / ".husky/commit-msg"
                hook.write_text('commitlint --edit "$1"\n')
                verify = [node, SKILL / "scripts/verify.mjs", style, "--hook"]
                result = run(*verify, check=False)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(run("git", "for-each-ref").stdout, "")
                if style == "plain":
                    hook.write_text("exit 0\n")
                    self.assertNotEqual(run(*verify, check=False).returncode, 0)
