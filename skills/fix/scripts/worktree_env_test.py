import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import worktree_env as we  # noqa: E402


def git(*a, cwd):
    subprocess.run(["git", "-c", "user.email=a@b", "-c", "user.name=x", *a], cwd=cwd, check=True, capture_output=True)


class WorktreeEnv(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = Path(tmp.name)
        self.main = self.d / "main"
        (self.main / "tool").mkdir(parents=True)
        (self.main / ".gitignore").write_text(".venv/\nnode_modules/\n*.log\n")
        (self.main / "tool/run.py").write_text("print(1)\n")
        git("init", "-q", "-b", "main", cwd=self.main)
        git("add", "-A", cwd=self.main)
        git("commit", "-qm", "init", cwd=self.main)
        (self.main / "tool/.venv/bin").mkdir(parents=True)
        (self.main / "tool/.venv/bin/python").write_text("#!/bin/sh\n")
        (self.main / "node_modules/x").mkdir(parents=True)
        (self.main / "build.log").write_text("noise")
        self.wt = self.d / "wt"
        git("worktree", "add", "-q", "-b", "feat", str(self.wt), cwd=self.main)

    def test_WTENV_1_the_ignored_environments_of_the_main_checkout_are_found_and_logs_are_not(self):
        self.assertEqual(sorted(we.envs(self.main)), ["node_modules", "tool/.venv"])

    def test_WTENV_2_a_fresh_worktree_has_none_of_them_and_check_names_each(self):
        missing = we.missing(self.main, self.wt)
        self.assertEqual(sorted(missing), ["node_modules", "tool/.venv"])
        self.assertFalse((self.wt / "tool/.venv").exists())

    def test_WTENV_3_link_makes_each_one_resolve_to_the_main_checkout_and_the_tool_runs(self):
        done = we.link(self.main, self.wt)
        self.assertEqual(sorted(done), ["node_modules", "tool/.venv"])
        self.assertEqual((self.wt / "tool/.venv").resolve(), (self.main / "tool/.venv").resolve())
        self.assertTrue((self.wt / "tool/.venv/bin/python").exists())
        self.assertEqual(we.missing(self.main, self.wt), [])

    def test_WTENV_4_link_never_replaces_an_environment_the_worktree_already_has(self):
        (self.wt / "tool/.venv").mkdir(parents=True)
        (self.wt / "tool/.venv/own").write_text("mine")
        we.link(self.main, self.wt)
        self.assertTrue((self.wt / "tool/.venv/own").is_file())
        self.assertFalse((self.wt / "tool/.venv").is_symlink())

    def test_WTENV_5_prunable_worktrees_are_the_ones_whose_directory_is_gone(self):
        gone = self.d / "gone"
        git("worktree", "add", "-q", "-b", "g", str(gone), cwd=self.main)
        subprocess.run(["rm", "-rf", str(gone)], check=True)
        self.assertEqual([Path(p).name for p in we.prunable(self.main)], ["gone"])

    def test_WTENV_6_environments_inside_other_worktrees_nested_in_the_main_checkout_are_not_the_mains_own(self):
        (self.main / ".claude/worktrees/agent-x/tool/.venv").mkdir(parents=True)
        self.assertEqual(sorted(we.envs(self.main)), ["node_modules", "tool/.venv"])

    def test_WTENV_7_only_narrows_the_search_to_one_kind_of_environment(self):
        self.assertEqual(we.envs(self.main, only=(".venv",)), ["tool/.venv"])

    def test_WTENV_8_a_venv_that_ignores_itself_with_its_own_gitignore_is_still_an_environment(self):
        (self.main / "tool2/.venv/bin").mkdir(parents=True)
        (self.main / "tool2/.venv/.gitignore").write_text("*\n")  # what uv and python -m venv write
        (self.main / "tool2/.venv/bin/python").write_text("#!/bin/sh\n")
        self.assertIn("tool2/.venv", we.envs(self.main))


if __name__ == "__main__":
    unittest.main()
