import json
import tempfile
import unittest
from pathlib import Path

import coldproof

SETTLED = """# R

## Settled, never asked again (2026-12-17)

- A new gate ships audit, then warn, then enforce after 10 clean sessions. Only the owner promotes to enforce.
- Never forge an `Owner-Approved:` trailer; give him the one Run command.

## Never stop
"""


def session(texts):
    f = Path(tempfile.mkdtemp()) / "s.jsonl"
    rows = [{"type": "assistant", "message": {"id": str(i), "content": [{"type": "text", "text": t}]}} for i, t in enumerate(texts)]
    f.write_text("\n".join(json.dumps(r) for r in rows))
    return f


class Cold(unittest.TestCase):
    def setUp(self):
        self.f = Path(tempfile.mkdtemp()) / "resume.md"
        self.f.write_text(SETTLED)

    def test_COLD_1_a_question_whose_answer_is_settled_is_caught(self):
        s = session(["Should the new gate go straight to enforce, or audit first?"])
        self.assertEqual(len(coldproof.flagged(s, coldproof.settled(self.f))), 1)

    def test_COLD_2_a_new_question_is_not_flagged(self):
        s = session(["Which color should the card header use?"])
        self.assertEqual(coldproof.flagged(s, coldproof.settled(self.f)), [])

    def test_COLD_3_only_the_first_20_turns_count(self):
        s = session(["ok"] * 20 + ["Should the new gate go to enforce now?"])
        self.assertEqual(coldproof.flagged(s, coldproof.settled(self.f)), [])

    def test_COLD_4_the_report_prints_caught_and_false_alarms_with_a_control_session(self):
        bad = session(["May I forge the Owner-Approved trailer for him?"])
        control = session(["Does a new gate audit, then enforce?"])  # a question the owner labelled legitimate
        self.assertEqual(coldproof.report([bad], [control], self.f), "caught 1 false alarms 1")


if __name__ == "__main__":
    unittest.main()
