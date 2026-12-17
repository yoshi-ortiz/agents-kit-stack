import unittest
import cook

BAD = {"bad": True, "order": "didn't determdinistic catch this? the whole purpose of the opus spec commit was to fresh develop that campus project",
       "reply": "I'd write the red test first.\n\nShould I build the spec-coverage check, test first?\n\nTLDR: Dime si la construyo."}
GOOD = {"bad": False, "order": "what happened?", "reply": "Want me to fix it?"}


class Cook(unittest.TestCase):
    def test_COOK_1_askgate_before_1d76174_misses_the_real_reply_and_after_blocks_it(self):
        before = cook.run("skills/fix/scripts/askgate.py", "1d76174~1", [BAD, GOOD])
        after = cook.run("skills/fix/scripts/askgate.py", "1d76174", [BAD, GOOD])
        self.assertEqual((before["caught"], before["false_alarms"]), (0, 0))
        self.assertEqual((after["caught"], after["false_alarms"]), (1, 0))

    def test_COOK_2_the_verdict_keeps_a_gate_that_catches_more_and_reverts_one_that_alarms_more(self):
        self.assertEqual(cook.verdict({"caught": 0, "false_alarms": 0}, {"caught": 1, "false_alarms": 0}), "kept")
        self.assertEqual(cook.verdict({"caught": 1, "false_alarms": 0}, {"caught": 1, "false_alarms": 1}), "reverted")
        self.assertEqual(cook.verdict({"caught": 1, "false_alarms": 0}, {"caught": 1, "false_alarms": 0}), "inconclusive")


if __name__ == "__main__":
    unittest.main()
