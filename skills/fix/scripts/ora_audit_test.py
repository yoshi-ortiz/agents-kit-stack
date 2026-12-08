import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ora_audit  # noqa: E402

GOOD = "- ✅ Listo.\n- ❓ ¿Sigo?\n\nTLDR: está listo; falta tu sí para seguir."


class OraAudit(unittest.TestCase):
    def test_ORA_1_one_message_with_bullets_and_a_closing_tldr_passes(self):
        self.assertEqual(ora_audit.judge([GOOD], 0), [])

    def test_ORA_2_a_missing_long_or_trailing_tldr_fails(self):
        self.assertIn("no closing", ora_audit.judge(["- ✅ Listo."], 0)[0])
        self.assertIn("no closing", ora_audit.judge([GOOD + "\nAlgo más."], 0)[0])
        self.assertIn("longer than 25", ora_audit.judge([GOOD.replace("está listo", "está " + "muy " * 30 + "listo")], 0)[0])

    def test_ORA_3_a_second_message_or_a_tool_call_or_a_language_question_fails(self):
        self.assertIn("2 messages", ora_audit.judge([GOOD, GOOD], 0)[0])
        self.assertIn("tool call", ora_audit.judge([GOOD], 1)[0])
        self.assertIn("which language", " ".join(ora_audit.judge(["Which language should I use? Tell me.\n\nTLDR: pregunto."], 0)))

    def test_ORA_4_a_bullet_needs_its_emoji(self):
        self.assertIn("emoji", ora_audit.judge(["- sin emoji\n\nTLDR: listo."], 0)[0])


if __name__ == "__main__":
    unittest.main()
