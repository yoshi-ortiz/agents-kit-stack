import unittest
import prosegate

REAL = ("Both transcripts show the same thing: the LAB chat titled \"COOKING\" never did any cooking. " + "It spent the day relaying to the campus CTO and each relay moved the CTO's focus. " * 12 + "\n\nTLDR: Nada se cocinó.")
RESULT = "Committed `1d76174`.\n\n- 11 of 11 pass\n- 0 false alarms\n\nTLDR: Listo."


class ProseGate(unittest.TestCase):
    def test_PROSE_1_transcript_9ad0f63c_a_long_prose_paragraph_is_blocked(self):
        self.assertIn("prose", prosegate.verdict({"last_assistant_message": REAL}))

    def test_PROSE_2_a_result_with_bullets_and_a_tldr_passes(self):
        self.assertEqual(prosegate.verdict({"last_assistant_message": RESULT}), "")

    def test_PROSE_3_code_tables_and_a_second_stop_pass(self):
        self.assertEqual(prosegate.verdict({"last_assistant_message": "```\n" + "x " * 200 + "\n```"}), "")
        self.assertEqual(prosegate.verdict({"last_assistant_message": REAL, "stop_hook_active": True}), "")


if __name__ == "__main__":
    unittest.main()
