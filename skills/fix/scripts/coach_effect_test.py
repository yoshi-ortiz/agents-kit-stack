import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coach_effect as ce  # noqa: E402

CROSS = '<cross-session-message from="local_x" from-name="LAB">\nLAB coaching: do the thing.\n</cross-session-message>'


def transcript(path, rows):
    out = []
    for kind, text in rows:
        if kind == "owner":
            out.append({"type": "user", "message": {"content": text}})
        else:
            out.append({"type": "assistant", "message": {"content": [{"type": "text", "text": text}]}})
    Path(path).write_text("\n".join(json.dumps(r) for r in out))


class CoachEffect(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = Path(tmp.name)

    def test_EFFECT_1_a_coaching_message_is_a_cross_session_message_from_the_lab_and_nothing_else(self):
        self.assertTrue(ce.is_coaching(CROSS))
        self.assertFalse(ce.is_coaching('<cross-session-message from-name="CUTTER evals">\nplain note\n</cross-session-message>'))
        self.assertFalse(ce.is_coaching("wtf, you have the mat grid"))

    def test_EFFECT_2_the_window_counts_owner_complaints_and_agent_replies_that_end_asking_before_and_after(self):
        rows = [("owner", "wtf"), ("agent", "Want me to push?"), ("owner", "just do it"), ("agent", "Should I go ahead?"),
                ("owner", CROSS),
                ("agent", "Done. 3 tests pass."), ("owner", "thanks"), ("agent", "Pushed."), ("owner", "good")]
        f = self.d / "s.jsonl"
        transcript(f, rows)
        w = ce.windows(f, size=5)[0]
        self.assertEqual((w["before"]["complaints"], w["before"]["asks"]), (2, 2))
        self.assertEqual((w["after"]["complaints"], w["after"]["asks"]), (0, 0))
        self.assertEqual((w["before"]["owner"], w["after"]["owner"]), (2, 2))

    def test_EFFECT_3_a_session_with_no_coaching_message_gives_no_windows(self):
        f = self.d / "s.jsonl"
        transcript(f, [("owner", "hi"), ("agent", "ok")])
        self.assertEqual(ce.windows(f), [])

    def test_EFFECT_4_the_summary_is_a_rate_per_100_turns_before_and_after_with_the_sign_of_each_message(self):
        w = [{"before": {"owner": 10, "complaints": 3, "replies": 10, "asks": 2}, "after": {"owner": 10, "complaints": 1, "replies": 10, "asks": 1}},
             {"before": {"owner": 10, "complaints": 1, "replies": 10, "asks": 1}, "after": {"owner": 10, "complaints": 1, "replies": 10, "asks": 2}},
             {"before": {"owner": 10, "complaints": 2, "replies": 10, "asks": 0}, "after": {"owner": 10, "complaints": 0, "replies": 10, "asks": 0}}]
        s = ce.summary(w)
        self.assertEqual((s["messages"], s["complaints_before"], s["complaints_after"]), (3, 20.0, 6.7))
        self.assertEqual((s["fewer"], s["same"], s["more"]), (2, 1, 0))

    def test_EFFECT_5_the_verdict_is_unproven_below_thirty_turns_each_side_and_never_says_coaching_works_from_a_count_alone(self):
        small = ce.summary([{"before": {"owner": 5, "complaints": 2, "replies": 5, "asks": 0}, "after": {"owner": 5, "complaints": 0, "replies": 5, "asks": 0}}])
        self.assertEqual(ce.verdict(small)[0], "unproven")
        big = ce.summary([{"before": {"owner": 40, "complaints": 4, "replies": 40, "asks": 0}, "after": {"owner": 40, "complaints": 1, "replies": 40, "asks": 0}}])
        self.assertEqual(ce.verdict(big)[0], "measured")

    def test_EFFECT_6_a_message_from_a_peer_session_is_marked_meta_in_the_transcript_and_is_still_found(self):
        f = self.d / "s.jsonl"
        rows = [{"type": "user", "message": {"content": "wtf"}}, {"type": "assistant", "message": {"content": [{"type": "text", "text": "ok"}]}},
                {"type": "user", "isMeta": True, "origin": {"kind": "peer"}, "message": {"content": "Another Claude session sent a message:\n" + CROSS}},
                {"type": "user", "isMeta": True, "message": {"content": "<system-reminder>not the owner</system-reminder>"}},
                {"type": "user", "message": {"content": "thanks"}}]
        f.write_text("\n".join(json.dumps(r) for r in rows))
        w = ce.windows(f, size=5)
        self.assertEqual((len(w), w[0]["before"]["owner"], w[0]["after"]["owner"]), (1, 1, 1))

    def test_EFFECT_7_every_peer_message_can_be_the_anchor_not_only_the_ones_that_open_with_lab(self):
        f = self.d / "s.jsonl"
        peer = '<cross-session-message from-name="Loklik controller tuning">\nYou are under-using what you have.\n</cross-session-message>'
        rows = [{"type": "user", "message": {"content": "wtf"}}, {"type": "user", "isMeta": True, "message": {"content": "Another Claude session sent a message:\n" + peer}}, {"type": "user", "message": {"content": "ok"}}]
        f.write_text("\n".join(json.dumps(r) for r in rows))
        self.assertEqual(ce.windows(f), [])
        self.assertEqual(len(ce.windows(f, kinds=("coach", "peer"))), 1)


if __name__ == "__main__":
    unittest.main()
