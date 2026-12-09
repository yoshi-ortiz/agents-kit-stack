import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import askgate  # noqa: E402


class AskGate(unittest.TestCase):
    def test_ASK_1_a_permission_tail_is_found(self):
        for t in ("Built it. Say go to build that.", "Done.\n\nWant me to wire the hook?", "Which upgrade? A/B/C", "Is that what you meant?",
                  "Should I register the hook?", "Let me know if you'd like the rest."):
            self.assertTrue(askgate.asks(t), t)

    def test_ASK_1_a_plain_result_is_not(self):
        for t in ("Built it. 12 tests pass.", "Broken: the hook is not registered.", "I want me-time is not an ask."):
            self.assertEqual(askgate.asks(t), [], t)

    def test_ASK_2_the_spanish_tldr_line_is_skipped_and_only_the_tail_counts(self):
        self.assertEqual(askgate.asks("Done.\n\nTLDR: Listo, ¿quieres que siga?"), [])
        self.assertEqual(askgate.asks("Should I proceed? " + "x" * 600 + " done."), [])

    def test_ASK_3_quoted_phrases_are_not_asks(self):
        self.assertEqual(askgate.asks('The detector matches "want me to" and `shall I`.'), [])

    def test_ASK_4_each_session_gets_its_own_file_and_replay_counts_turns(self):
        with tempfile.TemporaryDirectory() as d:
            tr = Path(d) / "s1.jsonl"
            rows = [{"type": "user", "message": {"content": "go"}},
                    {"type": "assistant", "message": {"id": "a", "content": [{"type": "text", "text": "Done. Want me to push?"}]}},
                    {"type": "user", "message": {"content": "yes"}},
                    {"type": "assistant", "message": {"id": "b", "content": [{"type": "text", "text": "Pushed."}]}}]
            tr.write_text("\n".join(json.dumps(r) for r in rows))
            self.assertEqual(askgate.replay([tr]), {"s1": (1, 2)})
            copy = Path(d) / "s1-resumed.jsonl"
            copy.write_text("\n".join(json.dumps(r) for r in rows))
            self.assertEqual(askgate.replay([tr, copy]), {"s1": (1, 2), "s1-resumed": (0, 0)})  # a resumed session repeats its history: each reply counts once
            askgate.record({"session_id": "s1", "transcript_path": str(tr)}, Path(d) / "log")
            askgate.record({"session_id": "s2", "transcript_path": str(tr)}, Path(d) / "log")
            self.assertEqual(sorted(p.name for p in (Path(d) / "log").iterdir()), ["s1.json", "s2.json"])
            self.assertEqual(json.loads((Path(d) / "log/s1.json").read_text())["asks"], 1)


if __name__ == "__main__":
    unittest.main()
