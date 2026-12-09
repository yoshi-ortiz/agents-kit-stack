import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import uigate  # noqa: E402


class UiGate(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        app = self.root / "skills/suite/determdinistic/app"
        app.mkdir(parents=True)
        (app / "review.js").write_text("a")
        (self.root / "skills/suite/determdinistic/editor.py").write_text("e")

    def receipt(self, stamp, passed=True):
        d = self.root / ".bigbang/uitests"
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{stamp}-1.json").write_text(json.dumps({"stamp": stamp, "passed": passed}))

    def test_UI_1_a_claim_about_what_the_board_shows_is_found(self):
        for text in ("After now has the same controls as Before.", "The dotted line is solid now.", "You can now move cards in After.",
                     "The comment cursor no longer blocks the board.", "Facepalms shows beside Master on the map."):
            self.assertTrue(uigate.claims(text), text)

    def test_UI_1_plain_results_code_and_quotes_are_not(self):
        for text in ("Tests pass: 8 of 8.", "I changed `review.js` and ran node --check.", 'The word "solid" is in the spec.', "Nothing is committed."):
            self.assertEqual(uigate.claims(text), [], text)

    def test_UI_2_no_receipt_or_a_stale_one_blocks_a_ui_claim_and_a_passing_fresh_one_lets_it_through(self):
        text = "After now shows the proposal."
        self.assertIn("uigate.py run", uigate.verdict(text, self.root))          # never tested
        self.receipt("old", True)
        self.assertIn("uigate.py run", uigate.verdict(text, self.root))          # tested another version of the app
        self.receipt(uigate.stamp(self.root), False)
        self.assertIn("failed", uigate.verdict(text, self.root))                  # tested this version and it failed
        self.receipt(uigate.stamp(self.root), True)
        self.assertEqual(uigate.verdict(text, self.root), "")

    def test_UI_3_changing_the_app_makes_the_old_receipt_stale(self):
        self.receipt(uigate.stamp(self.root), True)
        self.assertEqual(uigate.verdict("The board now shows it.", self.root), "")
        (self.root / "skills/suite/determdinistic/app/review.js").write_text("changed")
        self.assertIn("uigate.py run", uigate.verdict("The board now shows it.", self.root))

    def test_UI_4_a_reply_without_a_ui_claim_is_never_blocked(self):
        self.assertEqual(uigate.verdict("Added L-10 to the learnings table.", self.root), "")


if __name__ == "__main__":
    unittest.main()
