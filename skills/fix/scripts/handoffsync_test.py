"""handoffsync_test: at session close the branch, worktree and commits not in dev are listed; nothing is deleted or merged."""
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import handoffsync  # noqa: E402


class HandoffSync(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = tmp.name
        self.g("init", "-q", "-b", "dev")
        self.g("commit", "-q", "--allow-empty", "-m", "base")
        self.g("checkout", "-q", "-b", "docs/x")
        for n in "ab":
            self.g("commit", "-q", "--allow-empty", "-m", n)

    def g(self, *a):
        return subprocess.run(["git", "-C", self.d, "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True, capture_output=True, text=True).stdout.strip()

    def test_SYNC_1_the_line_names_branch_path_and_commits_not_in_dev(self):
        line = handoffsync.line(self.d)
        self.assertIn("docs/x", line)
        self.assertIn(str(Path(self.d).resolve()), line)
        self.assertIn("2 commits not in dev", line)

    def test_SYNC_2_a_second_close_replaces_the_branch_line_and_keeps_others(self):
        handoffsync.update(self.d)
        Path(self.d, ".harness/handoff-branches.md").write_text(Path(self.d, ".harness/handoff-branches.md").read_text() + "- other/b · /x · 1 commits not in dev\n")
        self.g("commit", "-q", "--allow-empty", "-m", "c")
        handoffsync.update(self.d)
        text = Path(self.d, ".harness/handoff-branches.md").read_text()
        self.assertEqual(text.count("docs/x ·"), 1)
        self.assertIn("3 commits not in dev", text)
        self.assertIn("other/b", text)

    def test_SYNC_3_it_never_deletes_or_merges_a_branch(self):
        before = self.g("branch", "--list")
        handoffsync.update(self.d)
        self.assertEqual(self.g("branch", "--list"), before)
        self.assertEqual(self.g("rev-parse", "HEAD"), self.g("rev-parse", "docs/x"))

    def test_SYNC_4_the_hook_logs_and_never_blocks_even_outside_git(self):
        with tempfile.TemporaryDirectory() as plain:
            out = io.StringIO()
            rc = handoffsync.main(stdin=io.StringIO(json.dumps({"cwd": plain})), out=out)
        self.assertEqual((rc, out.getvalue()), (0, ""))


if __name__ == "__main__":
    unittest.main()
