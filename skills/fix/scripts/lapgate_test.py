"""lapgate_test: a lost goal is a `fail`, a held goal a `pass`; the Stop hook logs it and never blocks (audit)."""
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lapgate  # noqa: E402

ASK = "migrate the homelab contract and sign the first release for the campus"


def transcript(d, agent_texts):
    rows = [{"type": "user", "message": {"role": "user", "content": ASK}}]
    for i, t in enumerate(agent_texts):
        rows.append({"type": "assistant", "message": {"role": "assistant", "id": str(i), "content": [{"type": "text", "text": t}]}})
    p = Path(d) / "sess1234.jsonl"
    p.write_text("\n".join(json.dumps(r) for r in rows))
    return p


class LapGate(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = Path(tmp.name)

    def test_LAP_1_a_lost_goal_is_a_fail(self):
        p = transcript(self.d, ["tuning printer margins and sidebar colors"] * 10)
        self.assertEqual(lapgate.verdict(p)[0], "fail")

    def test_LAP_2_a_held_goal_is_a_pass(self):
        p = transcript(self.d, ["sign the release", "check the homelab contract"] * 5)
        self.assertEqual(lapgate.verdict(p)[0], "pass")

    def test_LAP_3_the_hook_logs_the_fail_and_never_blocks(self):
        p = transcript(self.d, ["tuning printer margins and sidebar colors"] * 10)
        out = io.StringIO()
        rc = lapgate.hook(stdin=io.StringIO(json.dumps({"cwd": str(self.d), "session_id": "s1", "transcript_path": str(p)})), out=out)
        self.assertEqual((rc, out.getvalue()), (0, ""))
        row = json.loads((self.d / ".harness/gates/lapgate/audit.jsonl").read_text().splitlines()[-1])
        self.assertEqual((row["session"], row["verdict"]), ("s1", "fail"))

    def test_LAP_4_a_missing_transcript_is_logged_not_raised(self):
        self.assertEqual(lapgate.hook(stdin=io.StringIO(json.dumps({"cwd": str(self.d), "transcript_path": "/nope"})), out=io.StringIO()), 0)


if __name__ == "__main__":
    unittest.main()
