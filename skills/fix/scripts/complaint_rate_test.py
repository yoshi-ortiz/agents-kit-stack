import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import complaint_rate as cr  # noqa: E402


def transcript(path, owner_turns, mtime):
    rows = []
    for t in owner_turns:
        rows += [{"type": "user", "message": {"content": t}}, {"type": "assistant", "message": {"content": [{"type": "text", "text": "ok"}]}}]
    path.write_text("\n".join(json.dumps(r) for r in rows))
    os.utime(path, (mtime, mtime))


class ComplaintRate(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = Path(tmp.name)

    def test_RATE_1_a_complaint_is_the_owner_saying_so_in_his_words_not_a_phrase_of_the_agent(self):
        for text in ("wtf, you have the mat grid", "what the fuck is this?", "just eject it", "where's the pdf?", "i didn't ask for md receipts", "you have my approval, again"):
            self.assertTrue(cr.complaint(text), text)
        for text in ("looks good, go", "please add a test", "thanks, that works"):
            self.assertFalse(cr.complaint(text), text)

    def test_RATE_2_the_rate_is_complaints_per_hundred_owner_turns_and_counts_each_turn_once(self):
        f = self.d / "a.jsonl"
        transcript(f, ["wtf"] + ["fine"] * 9, 1000)
        r = cr.rate([f])
        self.assertEqual((r["turns"], r["complaints"], r["per_100"]), (10, 1, 10.0))

    def test_RATE_3_before_and_after_split_on_a_moment_and_never_overlap(self):
        a, b = self.d / "a.jsonl", self.d / "b.jsonl"
        transcript(a, ["wtf", "fine", "fine", "fine"], 1000)
        transcript(b, ["fine"] * 4, 2000)
        before, after = cr.compare([a, b], since=1500)
        self.assertEqual((before["complaints"], after["complaints"]), (1, 0))
        self.assertEqual(before["turns"] + after["turns"], 8)

    def test_RATE_4_a_brief_pasted_as_a_turn_is_not_the_owner_speaking(self):
        f = self.d / "a.jsonl"
        transcript(f, ["wtf " + "x" * 900, "fine"], 1000)
        self.assertEqual(cr.rate([f])["turns"], 1)


if __name__ == "__main__":
    unittest.main()
