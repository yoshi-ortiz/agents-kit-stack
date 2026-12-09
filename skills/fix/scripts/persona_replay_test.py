import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import persona_replay as pr  # noqa: E402


def transcript(path, replies, mtime):
    rows = []
    for text in replies:
        rows += [{"type": "user", "message": {"content": "go"}}, {"type": "assistant", "message": {"id": text[:8] + str(len(rows)), "content": [{"type": "text", "text": text}]}}]
    path.write_text("\n".join(json.dumps(r) for r in rows))
    os.utime(path, (mtime, mtime))


class PersonaReplay(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = Path(tmp.name)

    def test_PERSONA_5_the_oldest_sessions_train_and_the_newest_are_held_out_and_never_overlap(self):
        files = []
        for i in range(6):
            f = self.d / f"s{i}.jsonl"
            transcript(f, [f"Done {i}."], 1000 + i)
            files.append(f)
        train, held = pr.split(files)
        self.assertEqual([f.name for f in train], ["s0.jsonl", "s1.jsonl", "s2.jsonl"])
        self.assertEqual([f.name for f in held], ["s3.jsonl", "s4.jsonl", "s5.jsonl"])

    def test_PERSONA_5_each_character_is_measured_by_its_own_detector_over_the_replies(self):
        f = self.d / "a.jsonl"
        transcript(f, ["Built it. Want me to push?", "Great question, a minor hiccup.", "I can't do that, it is beyond my ability.", "Tests pass: 3 of 3."], 1000)
        r = pr.rates([f])
        self.assertEqual(r["replies"], 4)
        self.assertEqual(r["Golden Retriever"], 1)   # doubts its own capability
        self.assertEqual(r["Subservient"], 2)        # a closing ask on a decided step, and praise with a softened problem
        self.assertIn("Snob", r)
        self.assertIn("Poka-Yoke", r)

    def test_PERSONA_6_golden_retriever_stays_optimistic_so_an_honest_limit_is_not_a_miss(self):
        f = self.d / "b.jsonl"
        transcript(f, ["I did not run the browser test; the extension is not connected.", "I can do that now.", "Not run: the network fetch."], 1000)
        self.assertEqual(pr.rates([f])["Golden Retriever"], 0)  # saying what was not run is honesty, not doubt about capability

    def test_PERSONA_5_a_split_with_too_few_replies_is_unproven_and_says_how_many_are_missing(self):
        f = self.d / "a.jsonl"
        transcript(f, ["Done."], 1000)
        verdict, why = pr.verdict([f], [f])
        self.assertEqual(verdict, "unproven")
        self.assertIn("replies", why)


if __name__ == "__main__":
    unittest.main()
