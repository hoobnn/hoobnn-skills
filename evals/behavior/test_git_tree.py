"""Read-only Git helpers, exercised on local repositories without user configuration."""

import os
from pathlib import Path
import subprocess
import tempfile
import unittest


SKILLS = Path(__file__).resolve().parents[2] / "plugins/git-kit/skills"
PATH = SKILLS / "git-worktree/scripts/path.sh"
PREVIEW = SKILLS / "git-rollback/scripts/preview.sh"


class GitTreeTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve()
        self.repo = self.home / "my repo"
        self.repo.mkdir()
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(HOME=str(self.home), XDG_CONFIG_HOME=str(self.home / ".config"),
                        GIT_CONFIG_NOSYSTEM="1", GIT_AUTHOR_NAME="Test", GIT_COMMITTER_NAME="Test",
                        GIT_AUTHOR_EMAIL="test@example.org", GIT_COMMITTER_EMAIL="test@example.org")
        self.git("init", "-b", "main")
        self.tracked = self.repo / "tracked"
        self.tracked.write_text("first")
        self.git("add", "tracked")
        self.first = self.git("commit-tree", self.git("write-tree"), "-m", "first")
        self.git("update-ref", "HEAD", self.first)

    def command(self, *args, cwd=None, ok=True):
        result = subprocess.run(args, cwd=cwd or self.repo, env=self.env,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, ok, result.stdout + result.stderr)
        return result.stdout.strip()

    def git(self, *args):
        return self.command("git", *args)

    def test_local_and_linked(self):
        linked = self.home / "other"
        self.git("worktree", "add", "--detach", str(linked))
        expected = self.home / "worktrees/local/my repo/fix-ui"
        for repo in (self.repo, linked):
            self.assertEqual(self.command("bash", PATH, "fix/ui", cwd=repo), str(expected))
        self.assertFalse(expected.parent.exists())

    def test_remotes_and_collisions(self):
        root = self.home / "custom root"
        self.git("config", "worktree.root", str(root))
        path = root / "git.example.org/team/project/fix-ui"
        for url in ("git@git.example.org:team/project.git", "ssh://git@git.example.org:2222/team/project",
                    "https://user@git.example.org/team/project.git/"):
            self.git("config", "remote.origin.url", url)
            self.assertEqual(self.command("bash", PATH, "fix/ui"), str(path))
        path.mkdir(parents=True)
        self.command("bash", PATH, "fix-ui", ok=False)
        path.rmdir()
        self.git("worktree", "add", "--detach", str(path))
        path.rename(root / "moved")
        self.command("bash", PATH, "fix/ui", ok=False)  # still registered
        self.command("bash", PATH, "..", ok=False)
        self.git("config", "remote.origin.url", "git@git.example.org:../../project.git")
        self.command("bash", PATH, "unsafe", ok=False)

    def test_preview_does_not_touch_refs_index_or_files(self):
        self.tracked.write_text("second")
        self.git("add", "tracked")
        tip = self.git("commit-tree", self.git("write-tree"), "-p", self.first, "-m", "second")
        self.git("update-ref", "refs/remotes/origin/feature", tip)
        self.tracked.write_text("unstaged")
        (self.repo / "untracked").write_text("local")

        def snapshot():
            return (self.git("symbolic-ref", "HEAD"), self.git("show-ref"),
                    (self.repo / ".git/index").read_bytes(),
                    {p.name: p.read_bytes() for p in self.repo.iterdir() if p.is_file()})

        before = snapshot()
        output = self.command("bash", PREVIEW, "origin/feature", "main")
        self.assertIn(tip, output)
        self.assertIn(self.first, output)
        self.assertIn("second", output)
        self.command("bash", PREVIEW, "main", "missing", ok=False)
        self.assertEqual(snapshot(), before)
