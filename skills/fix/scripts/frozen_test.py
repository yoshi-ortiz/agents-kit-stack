"""frozen_test: a session whose last act was the plan's quota wall is named with its reset time, so a peer's silence is not read as 'idle'."""
import json
import sys
import tempfile
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))


def transcript(d, name, last):
    p = Path(d, name + ".jsonl")
    p.write_text("\n".join(json.dumps(r) for r in (
        {"type": "user", "message": {"role": "user", "content": "LAB order: do the thing"}},
        {"type": "assistant", "message": {"role": "assistant", "content": [{"type": "text", "text": last}]}})))
    return p


class FrozenTests(unittest.TestCase):
    def test_a_session_ending_on_the_quota_wall_is_listed_with_its_reset_and_last_order(self):
        import frozen
        with tempfile.TemporaryDirectory() as d:
            transcript(d, "aaaa1111", "You've hit your 5-hour limit · resets 4:50pm (America/Mexico_City)")
            transcript(d, "bbbb2222", "Done. The check passed.")
            rows = frozen.scan(d)
        self.assertEqual([r["session"] for r in rows], ["aaaa1111"])
        self.assertEqual(rows[0]["resets"], "4:50pm (America/Mexico_City)")
        self.assertIn("LAB order", rows[0]["last_order"])

    def test_a_session_that_mentions_the_wall_but_kept_working_is_not_frozen(self):
        import frozen
        with tempfile.TemporaryDirectory() as d:
            p = transcript(d, "cccc3333", "You've hit your 5-hour limit · resets 4:50pm (America/Mexico_City)")
            with open(p, "a") as f:
                f.write("\n" + json.dumps({"type": "assistant", "message": {"role": "assistant", "content": [{"type": "text", "text": "Back: ran the tests, 12 pass."}]}}))
            self.assertEqual(frozen.scan(d), [])


if __name__ == "__main__":
    unittest.main()
