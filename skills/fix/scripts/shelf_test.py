"""shelf_test: Eureka, Snob and Shelf read three facts from git and a command; none of them blocks anything."""
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shelf  # noqa: E402

PASS, FAIL = f"{sys.executable} -c pass", f"{sys.executable} -c 'raise SystemExit(1)'"


class Delivery(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = tmp.name
        self.g("init", "-q", "-b", "main")
        Path(self.d, "a.txt").write_text("a")
        self.g("add", "a.txt")
        self.g("commit", "-qm", "a")

    def g(self, *a):
        subprocess.run(["git", "-C", self.d, "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True, capture_output=True)

    def test_EUREKA_1_a_committed_file_with_a_passing_named_check_is_ready(self):
        self.assertTrue(shelf.eureka(self.d, "a.txt", PASS))

    def test_EUREKA_2_an_uncommitted_file_a_dirty_file_a_failing_or_missing_check_are_not(self):
        Path(self.d, "b.txt").write_text("b")
        self.assertFalse(shelf.eureka(self.d, "b.txt", PASS))
        self.assertFalse(shelf.eureka(self.d, "a.txt", FAIL))
        self.assertFalse(shelf.eureka(self.d, "a.txt", ""))
        Path(self.d, "a.txt").write_text("changed")
        self.assertFalse(shelf.eureka(self.d, "a.txt", PASS))

    def test_SNOB_1_the_score_counts_the_three_facts_from_zero_to_three(self):
        self.assertEqual(shelf.snob(self.d, "a.txt", PASS), 3)
        self.assertEqual(shelf.snob(self.d, "a.txt", FAIL), 2)
        self.assertEqual(shelf.snob(self.d, "a.txt", ""), 1)
        self.assertEqual(shelf.snob(self.d, "none.txt", ""), 0)

    def test_SHELF_1_only_a_commit_reachable_from_main_is_on_the_shelf(self):
        self.assertTrue(shelf.on_shelf(self.d, "HEAD"))
        self.g("checkout", "-q", "-b", "side")
        self.g("commit", "-q", "--allow-empty", "-m", "s")
        self.assertFalse(shelf.on_shelf(self.d, "HEAD"))
        self.assertFalse(shelf.on_shelf(self.d, "nothing"))

    def test_SNOB_2_the_command_line_prints_an_audit_line_and_exits_zero_even_when_not_ready(self):
        lines = []
        self.assertEqual(shelf.main(["--root", self.d, "a.txt", FAIL], out=lines.append), 0)
        self.assertIn("eureka no", lines[0])
        self.assertIn("snob 2/3", lines[0])


if __name__ == "__main__":
    unittest.main()
