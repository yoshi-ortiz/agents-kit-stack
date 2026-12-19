import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import grantgate  # noqa: E402


def transcript(d, turns):
    rows = []
    for who, text in turns:
        rows.append({"type": "user", "message": {"content": text}} if who == "owner" else {"type": "assistant", "message": {"id": str(len(rows)), "content": [{"type": "text", "text": text}]}})
    p = Path(d) / "t.jsonl"
    p.write_text("\n".join(json.dumps(r) for r in rows))
    return p


class GrantGate(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = tmp.name

    def test_GRANT_1_the_owners_words_that_hand_over_a_step_are_grants(self):
        for text in ("You have my approval", "you have full control of the mat!", "yeah GO, i just added a paper in middle", "go, draw an intersection and keep the tuning loop",
                     "FIGURE IT OUT!\nyou have everything you need.", "just eject it wtf, you're meant to calibrate everything!"):
            self.assertTrue(grantgate.is_grant(text), text)

    def test_GRANT_1_questions_and_plain_requests_are_not(self):
        for text in ("what is a grant?", "where's the pdf?", "i've inserted the glossy paper in the MP", "no, don't open or rotate it"):
            self.assertFalse(grantgate.is_grant(text), text)

    def test_GRANT_2_a_reply_that_asks_the_owner_to_confirm_a_step_he_just_granted_is_blocked_with_his_own_words(self):
        p = transcript(self.d, [("owner", "yeah GO, i just added a paper in middle"), ("agent", "Plan ready.\n\n¿Confirmas que el portacuchillas está quitado y que yo corra las pruebas?")])
        why = grantgate.verdict(p)
        self.assertIn("yeah GO", why)
        self.assertIn("one act", why)

    def test_GRANT_2_the_same_ask_with_no_grant_before_it_is_left_alone(self):
        p = transcript(self.d, [("owner", "what are the options?"), ("agent", "Two options.\n\nShould I go ahead with the first?")])
        self.assertEqual(grantgate.verdict(p), "")

    def test_GRANT_3_a_reply_that_acts_and_names_the_one_physical_act_is_not_a_reconfirmation(self):
        p = transcript(self.d, [("owner", "You have my approval"), ("agent", "Running the sweep now. Only you can press Load on the cutter: press it when the light is green.")])
        self.assertEqual(grantgate.verdict(p), "")

    def test_GRANT_4_a_grant_older_than_the_window_no_longer_binds_the_reply(self):
        turns = [("owner", "go"), ("agent", "Done step one.")]
        for i in range(grantgate.WINDOW + 1):
            turns += [("owner", f"what about item {i}?"), ("agent", f"Item {i} is fine.")]
        turns += [("owner", "what next?"), ("agent", "Should I go ahead with the cleanup?")]
        self.assertEqual(grantgate.verdict(transcript(self.d, turns)), "")

    def test_GRANT_5_antigravity_jsonl_grant_blocks_reask(self):
        p = Path(self.d) / "agy.jsonl"
        p.write_text("\n".join([
            json.dumps({"type": "USER_INPUT", "content": "<USER_REQUEST>\ngo ahead\n</USER_REQUEST>"}),
            json.dumps({"type": "PLANNER_RESPONSE", "content": "Plan ready. Should I go ahead?"}),
        ]) + "\n")
        self.assertIn("go ahead", grantgate.verdict(p))


if __name__ == "__main__":
    unittest.main()
