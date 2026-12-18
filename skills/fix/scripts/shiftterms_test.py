"""shiftterms_test: Shift, Freeze and Pick-up are each observed by code that exists, and coverage points at it."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coverage  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]


class ShiftTerms(unittest.TestCase):
    def evidence(self, term):
        row = next(r for r in coverage.table(ROOT) if r["id"] == f"term:{term}")
        return row["observable"], row["evidence"]

    def test_SHIFT_1_shift_is_observed_by_the_line_its_end_writes(self):
        self.assertEqual(self.evidence("Shift"), ("finding", "skills/fix/scripts/shiftwrite.py::line_for"))

    def test_SHIFT_2_freeze_is_observed_by_the_scan(self):
        self.assertEqual(self.evidence("Freeze"), ("finding", "skills/fix/scripts/frozen.py::scan"))

    def test_SHIFT_3_pick_up_is_observed_by_its_check(self):
        self.assertEqual(self.evidence("Pick-up"), ("finding", "skills/fix/scripts/pickup.py::check"))


if __name__ == "__main__":
    unittest.main()
