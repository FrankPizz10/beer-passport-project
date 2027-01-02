"""Isolated tests for worktree policy and non-destructive recovery."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

try:
    from scripts import agent_worktrees as w
except ImportError:
    import agent_worktrees as w


class Policy:
    protected = ("main", "master", "release/2.0")
    enabled = {"create_worktree"}

    def __init__(self):
        self.checked = []

    def check(self, path):
        self.checked.append(path)

    def create(self, repo, dest, branch, base):
        w.git(repo, "worktree", "add", "-b", branch, str(dest), base or "HEAD")
        return {"head_commit": w.revision(dest, "HEAD")}


class WorktreeTests(unittest.TestCase):
    def setUp(self):
        # The fixture is owned by this test and is outside the checkout.
        self.tmp = tempfile.TemporaryDirectory(prefix=".bp-worktree-test-", dir=Path.cwd().parent)
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.repo = self.base / "repo"
        self.repo.mkdir()
        w.git(self.repo, "init", "-b", "main")
        w.git(self.repo, "remote", "add", "origin", "https://github.com/example/repo.git")
        (self.repo / "file").write_text("original\n")
        w.git(self.repo, "add", "file")
        self.commit(self.repo)
        self.root = w.safe_root(self.base / "worktrees", [self.base])
        self.policy = Policy()
        self.common = self.repo / ".git"

    def commit(self, repo):
        w.git(repo, "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-m", "fixture")

    def create(self, name="task", branch="feat/task"):
        with w.locked(self.root):
            return w.create(self.repo, self.common, self.root, name, branch, "HEAD", "agent", self.policy)

    def test_paths_and_identity(self):
        for path in (self.base / ".." / "escape", Path("/private/tmp/agent-worktrees"), Path.home()):
            with self.assertRaises(ValueError):
                w.safe_root(path, [self.base])
        link = self.base / "link"
        link.symlink_to(self.base, target_is_directory=True)
        with self.assertRaises(ValueError):
            w.safe_root(link / "nested", [self.base])
        with self.assertRaises(ValueError):
            w.safe_root(self.repo / "nested", [self.base])
        with self.assertRaises(ValueError):
            w.root_repo(self.repo, "https://github.com/other/repo.git", self.policy)
        self.assertEqual(w.root_repo(self.repo, "git@github.com:example/repo.git", self.policy)[0], self.repo)

    def test_branches_ownership_and_cleanup(self):
        for branch in ("main", "release/2.0", "../escape", "-option"):
            with self.assertRaises(ValueError):
                self.create(branch=branch)
        info = self.create()
        dest = Path(info["path"])
        self.assertIn(dest, self.policy.checked)
        with self.assertRaises(ValueError):
            self.create()
        with self.assertRaises(ValueError):
            w.cleanup(self.repo, self.common, self.root, "task", "other", None, self.policy)
        self.assertFalse(w.cleanup(self.repo, self.common, self.root, "task", "agent", None, self.policy).get("removed", False))
        (dest / "new").write_text("keep")
        with self.assertRaises(ValueError):
            w.cleanup(self.repo, self.common, self.root, "task", "agent", str(dest), self.policy)
        (dest / "new").unlink()
        with self.assertRaises(ValueError):
            w.cleanup(self.repo, self.common, self.root, "task", "agent", "wrong", self.policy)
        self.assertTrue(w.cleanup(self.repo, self.common, self.root, "task", "agent", str(dest), self.policy)["removed"])
        self.assertTrue(w.git(self.repo, "branch", "--list", "feat/task"))

    def test_recovery_preserves_index_worktree_and_untracked(self):
        source = self.base / "legacy"
        w.git(self.repo, "worktree", "add", "-b", "feat/legacy", str(source), "HEAD")
        (source / "file").write_text("staged\n")
        w.git(source, "add", "file")
        (source / "file").write_text("unstaged\n")
        (source / "new").write_bytes(b"binary\0data")
        before = w.snapshot(source)
        plan = w.recover(self.repo, self.common, self.root, source, "recovered", "feat/recovered", "agent", self.policy, False)
        self.assertTrue(plan["staged"] and plan["unstaged"])
        self.assertEqual(plan["untracked_files"], 1)
        self.assertFalse(self.root.exists())
        with w.locked(self.root):
            result = w.recover(self.repo, self.common, self.root, source, "recovered", "feat/recovered", "agent", self.policy, True)
        self.assertEqual(w.snapshot(source), before)
        self.assertEqual(w.snapshot(Path(result["path"])), before)
        with self.assertRaises(ValueError):
            w.cleanup(self.repo, self.common, self.root, "recovered", "agent", result["path"], self.policy)

    def test_recovery_refuses_sensitive_and_symlink_files(self):
        source = self.base / "legacy"
        w.git(self.repo, "worktree", "add", "-b", "feat/legacy", str(source), "HEAD")
        (source / ".env").write_text("test-only")
        with self.assertRaises(ValueError):
            w.snapshot(source)
        (source / ".env").unlink()
        (source / "link").symlink_to(self.repo / "file")
        with self.assertRaises(ValueError):
            w.snapshot(source)

    def test_cleanup_preserves_commits_and_ignored_files(self):
        dest = Path(self.create()["path"])
        (dest / "ignored").write_text("keep")
        exclude = self.common / "info" / "exclude"
        exclude.write_text(exclude.read_text() + "\nignored\n")
        with self.assertRaises(ValueError):
            w.cleanup(self.repo, self.common, self.root, "task", "agent", str(dest), self.policy)
        (dest / "ignored").unlink()
        (dest / ".gitignore").write_text("ignored\n")
        w.git(dest, "add", ".gitignore")
        self.commit(dest)
        with self.assertRaises(ValueError):
            w.cleanup(self.repo, self.common, self.root, "task", "agent", str(dest), self.policy)
        self.assertTrue(dest.exists())

    def test_disabled_tool_and_overlapping_ownership(self):
        self.policy.enabled = {"self_check"}
        with self.assertRaises(ValueError):
            self.create()
        self.assertFalse((self.root / "task").exists())
        self.policy.enabled = {"create_worktree"}
        self.create()
        with self.assertRaises(ValueError):
            self.create(name="task", branch="feat/other")
        with w.locked(self.root):
            with self.assertRaises(BlockingIOError):
                with w.locked(self.root):
                    pass


if __name__ == "__main__":
    unittest.main()
