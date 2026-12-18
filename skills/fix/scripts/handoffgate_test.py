"""handoffgate_test: one Goliath line in the handoff; a reply that names another goal is logged, never blocked (audit)."""
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import handoffgate  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
HANDOFF = "# Handoff\n\nGoliath: 2026-12-17 migrate the homelab PC to the contract and sign its first release\n\n## Rest\n"


class HandoffGate(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = Path(tmp.name)
        (self.d / ".harness").mkdir()
        (self.d / ".harness/handoff.md").write_text(HANDOFF)

    def test_HANDOFF_1_the_goliath_line_is_read_with_its_date(self):
        self.assertEqual(handoffgate.goliath(self.d), ("2026-12-17", "migrate the homelab PC to the contract and sign its first release"))

    def test_HANDOFF_2_no_goliath_line_is_a_missing_verdict_not_a_pass(self):
        (self.d / ".harness/handoff.md").write_text("# Handoff\n")
        self.assertIsNone(handoffgate.goliath(self.d))
        self.assertEqual(handoffgate.verdict(None, "anything")[0], "missing")

    def test_HANDOFF_3_a_reply_that_names_another_goal_is_a_mismatch(self):
        v, _ = handoffgate.verdict(handoffgate.goliath(self.d), "I refactored the sidebar colors and tuned the printer margins")
        self.assertEqual(v, "mismatch")

    def test_HANDOFF_4_a_reply_that_names_the_goal_passes(self):
        v, _ = handoffgate.verdict(handoffgate.goliath(self.d), "Next: sign the first release so the homelab contract holds")
        self.assertEqual(v, "pass")

    def test_HANDOFF_5_the_hook_logs_and_never_blocks(self):
        out = io.StringIO()
        rc = handoffgate.main(stdin=io.StringIO(json.dumps({"cwd": str(self.d), "session_id": "s1", "last_assistant_message": "printer margins"})), out=out)
        self.assertEqual((rc, out.getvalue()), (0, ""))
        row = json.loads((self.d / ".harness/gates/handoffgate/audit.jsonl").read_text().splitlines()[-1])
        self.assertEqual((row["session"], row["verdict"]), ("s1", "mismatch"))

    def test_HANDOFF_6_resume_links_the_goal_and_never_restates_it(self):
        text = (ROOT / ".harness/resume.md").read_text()
        self.assertNotRegex(text, r"(?m)^Goliath:")
        self.assertIn(".harness/handoff.md", text)
        self.assertRegex((ROOT / ".harness/handoff.md").read_text(), r"(?m)^Goliath: \d{4}-\d\d-\d\d ")


if __name__ == "__main__":
    unittest.main()
