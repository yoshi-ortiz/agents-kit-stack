import csv
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SPECS = ("Golden Retriever", "Snob", "Subservient", "Poka-Yoke")
BUDGET = 900  # tokens, about four characters each: the cost of carrying the characters in context


def rows():
    raw = (ROOT / "skills/suite/babysitting/personalities.md").read_text()
    block = re.search(r"```csv\n(.*?)```", raw, re.S).group(1)
    return raw, list(csv.DictReader(block.splitlines()))


class Personalities(unittest.TestCase):
    def test_PERSONA_1_each_sketched_spec_is_a_row_with_a_rule_and_a_detector_that_exists(self):
        _, found = rows()
        self.assertEqual(sorted(r["character"] for r in found), sorted(SPECS))
        for r in found:
            for col in ("wears it when", "voice", "does", "never", "example"):
                self.assertTrue(r[col], f"{r['character']} has no {col}")
            self.assertTrue((ROOT / r["detector"]).is_file(), r["detector"])

    def test_PERSONA_2_the_sketch_and_the_runbook_name_the_same_characters(self):
        blocks = (ROOT / "draft/blocks.csv").read_text()
        for name in SPECS:
            self.assertIn(f"spec,{name},", blocks)

    def test_PERSONA_3_the_characters_stay_inside_the_context_budget(self):
        raw, _ = rows()
        self.assertLessEqual(len(raw) / 4, BUDGET, "the runbook weighs more than the budget")


def duet():
    raw = (ROOT / "skills/suite/babysitting/duet.md").read_text()
    block = re.findall(r"```csv\n(.*?)```", raw, re.S)[1]
    return raw, list(csv.DictReader(block.splitlines()))


class Duet(unittest.TestCase):
    def test_PERSONA_4_the_duet_covers_every_stress_signal_and_the_runbook_points_to_it(self):
        _, found = duet()
        self.assertEqual({r["signal"] for r in found}, {"capitals", "repeated ask", "half-ask", "quiet"})
        self.assertIn("duet.md", (ROOT / "skills/suite/babysitting/personalities.md").read_text())

    def test_PERSONA_5_every_staff_line_in_the_duet_passes_the_behavior_gates(self):
        import sys
        sys.path.insert(0, str(ROOT / "skills/fix/scripts"))
        import behavioral_outcomes as bo

        _, found = duet()
        for r in found:
            event = bo.TurnEvent(host="claude", session_id="duet", role="architect", president_prompt=r["president"], draft_reply=r["staff"])
            report = bo.evaluate_turn(event, include_legacy=False)
            self.assertFalse(report.blocked, f"{r['signal']}: {report.reasons}")
            self.assertLessEqual(len(r["staff"].splitlines()), 2)


if __name__ == "__main__":
    unittest.main()
