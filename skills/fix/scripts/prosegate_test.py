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

    def test_PROSE_4_an_emoji_bullet_or_a_bold_label_line_of_70_words_is_not_prose(self):
        body = "word " * 70
        for line in ("🎯 **Scope:** " + body, "✅ " + body, "**Scope:** " + body, "- 🎯 " + body):
            self.assertEqual(prosegate.longest(line), 0, line[:12])
            self.assertEqual(prosegate.verdict({"last_assistant_message": line + "\n\nTLDR: Listo."}), "")

    def test_PROSE_5_a_plain_or_accented_long_paragraph_is_still_prose(self):
        for line in ("word " * 70, "Él " + "word " * 70, "Ñandú " + "word " * 70):
            self.assertGreater(prosegate.longest(line), 60)


if __name__ == "__main__":
    unittest.main()
