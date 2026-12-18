"""avalanchegate_test: with a spec in the project, a long reply that names no artifact is logged as `avalanche`; nothing is blocked."""
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import avalanchegate  # noqa: E402

TALK = "we should think about how the work fits together and what matters most for people " * 14  # about 200 words, no artifact


class AvalancheGate(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = Path(tmp.name)
        (self.d / "spec").mkdir()

    def test_AVAL_1_a_200_word_reply_with_no_artifact_is_an_avalanche(self):
        v, n = avalanchegate.verdict(self.d, TALK)
        self.assertEqual(v, "avalanche")
        self.assertGreater(n, 120)

    def test_AVAL_2_the_same_reply_citing_a_commit_hash_passes(self):
        self.assertEqual(avalanchegate.verdict(self.d, TALK + " Done in 4000115.")[0], "pass")

    def test_AVAL_3_a_path_a_test_result_or_a_row_id_each_count_as_an_artifact(self):
        for cite in ("See skills/fix/scripts/prosegate.py.", "6 of 6 pass.", "Ran 5 tests, OK.", "Row CTX-1 moved.", "Row model:Lap gate moved."):
            self.assertEqual(avalanchegate.verdict(self.d, TALK + " " + cite)[0], "pass", cite)

    def test_AVAL_4_a_short_reply_passes(self):
        self.assertEqual(avalanchegate.verdict(self.d, "Nothing to report yet.")[0], "pass")

    def test_AVAL_5_a_project_with_no_spec_passes(self):
        (self.d / "spec").rmdir()
        self.assertEqual(avalanchegate.verdict(self.d, TALK)[0], "pass")

    def test_AVAL_6_a_goal_file_counts_as_a_spec(self):
        (self.d / "spec").rmdir()
        (self.d / "GOAL.md").write_text("goal")
        self.assertEqual(avalanchegate.verdict(self.d, TALK)[0], "avalanche")

    def test_AVAL_7_the_hook_logs_the_word_count_and_never_blocks(self):
        out = io.StringIO()
        rc = avalanchegate.main(stdin=io.StringIO(json.dumps({"cwd": str(self.d), "session_id": "s1", "last_assistant_message": TALK})), out=out)
        self.assertEqual((rc, out.getvalue()), (0, ""))
        row = json.loads((self.d / ".harness/gates/avalanchegate/audit.jsonl").read_text().splitlines()[-1])
        self.assertEqual((row["session"], row["verdict"]), ("s1", "avalanche"))
        self.assertGreater(row["words"], 120)

    def test_AVAL_8_a_bad_event_exits_zero(self):
        self.assertEqual(avalanchegate.main(stdin=io.StringIO("not json"), out=io.StringIO()), 0)


if __name__ == "__main__":
    unittest.main()
