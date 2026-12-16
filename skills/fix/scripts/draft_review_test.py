import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import draft_review as dr  # noqa: E402


def repo(d, author="author"):
    subprocess.run(["git", "init", "-q", d], check=True)
    (Path(d) / "mod.draft.py").write_text("print('hi')\n")
    subprocess.run(["git", "-C", d, "add", "."], check=True)
    subprocess.run(["git", "-C", d, "-c", f"user.name={author}", "-c", "user.email=a@a", "commit", "-q", "-m", "x"], check=True)


class DraftReviewTests(unittest.TestCase):
    def test_DRAFT_1_the_blind_brief_shows_the_file_and_nothing_about_its_author(self):
        with tempfile.TemporaryDirectory() as d:
            repo(d, author="Secret Author")
            brief = dr.brief(Path(d), "mod.draft.py", test="python3 mod.draft.py")
            self.assertIn("print('hi')", brief)
            self.assertIn("python3 mod.draft.py", brief)
            self.assertNotIn("Secret Author", brief)

    def test_DRAFT_2_a_passing_test_and_verdict_promote_the_draft_and_log_the_review(self):
        with tempfile.TemporaryDirectory() as d:
            repo(d)
            got = dr.promote(Path(d), "mod.draft.py", reviewer="genius-1", test="python3 mod.draft.py", verdict="pass")
            self.assertEqual(got, 0)
            self.assertTrue((Path(d) / "mod.py").is_file())
            self.assertFalse((Path(d) / "mod.draft.py").exists())
            self.assertIn("genius-1", (Path(d) / ".harness/evals/drafts.tsv").read_text())

    def test_DRAFT_3_a_failing_test_or_verdict_keeps_the_draft(self):
        with tempfile.TemporaryDirectory() as d:
            repo(d)
            self.assertEqual(dr.promote(Path(d), "mod.draft.py", reviewer="g", test="python3 -c 'raise SystemExit(1)'", verdict="pass"), 1)
            self.assertEqual(dr.promote(Path(d), "mod.draft.py", reviewer="g", test="python3 mod.draft.py", verdict="fail"), 1)
            self.assertTrue((Path(d) / "mod.draft.py").is_file())
            self.assertEqual((Path(d) / ".harness/evals/drafts.tsv").read_text().count("\n"), 2)

    def test_DRAFT_4_the_author_cannot_review_their_own_draft_and_a_non_draft_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            repo(d, author="same")
            self.assertEqual(dr.promote(Path(d), "mod.draft.py", reviewer="same", test="true", verdict="pass"), 1)
            self.assertTrue((Path(d) / "mod.draft.py").is_file())
            (Path(d) / "plain.py").write_text("x")
            self.assertEqual(dr.promote(Path(d), "plain.py", reviewer="g", test="true", verdict="pass"), 2)


if __name__ == "__main__":
    unittest.main()
