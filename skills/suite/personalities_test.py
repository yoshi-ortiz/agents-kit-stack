import csv
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPECS = ("Golden Retriever", "Snob", "Subservient", "Poka-Yoke")
BUDGET = 900  # tokens, about four characters each: the cost of carrying the characters in context


def rows():
    raw = (ROOT / "skills/suite/personalities.md").read_text()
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
        blocks = (ROOT / "context/blocks.csv").read_text()
        for name in SPECS:
            self.assertIn(f"spec,{name},", blocks)

    def test_PERSONA_3_the_characters_stay_inside_the_context_budget(self):
        raw, _ = rows()
        self.assertLessEqual(len(raw) / 4, BUDGET, "the runbook weighs more than the budget")


if __name__ == "__main__":
    unittest.main()
