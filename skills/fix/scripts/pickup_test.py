"""pickup_test: each frozen session is answered from the handoff with its Goliath and next step, or `missing`; the check only reads."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

HANDOFF = """# Handoff
Goliath: 2026-12-17 migrate the PC
Shift aaaa1111: Goliath: sign the first release | Next: run task release:sign | Check: signed tag verifies
"""


def wall(d, name):
    Path(d, name + ".jsonl").write_text("\n".join(json.dumps(r) for r in (
        {"type": "user", "message": {"role": "user", "content": "order"}},
        {"type": "assistant", "message": {"role": "assistant", "content": [{"type": "text", "text": "You've hit your 5-hour limit · resets 4:50pm (X)"}]}})))


class PickupTests(unittest.TestCase):
    def test_handed_off_session_prints_goal_and_next_and_the_other_prints_missing(self):
        import pickup
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as h:
            wall(d, "aaaa1111-x")
            wall(d, "bbbb2222-y")
            Path(h, "handoff.md").write_text(HANDOFF)
            rows = pickup.check(d, Path(h, "handoff.md"))
        self.assertEqual(rows[0], ("aaaa1111", "sign the first release", "run task release:sign"))
        self.assertEqual(rows[1], ("bbbb2222", "missing", "missing"))

    def test_no_handoff_file_is_missing_for_all(self):
        import pickup
        with tempfile.TemporaryDirectory() as d:
            wall(d, "cccc3333-z")
            self.assertEqual(pickup.check(d, Path(d, "nope.md"))[0][1], "missing")


if __name__ == "__main__":
    unittest.main()
