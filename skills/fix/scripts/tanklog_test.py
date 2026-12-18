"""tanklog_test: every tank reading is logged per subscription, and session start names the one with the most room."""
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hookcheck  # noqa: E402
import tankgate  # noqa: E402

PAYLOAD = {"session_id": "s9", "tool_response": '{"plan": "Pro", "windows": [{"label": "5-hour", "percentUsed": 41, "resetsAt": "4:50pm"}, {"label": "Weekly", "percentUsed": 12}]}'}


class TankLog(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = Path(tmp.name)
        env = {"TANK_FILE": str(self.d / "tank.json"), "TANK_LEDGER": str(self.d / "l.jsonl"), "TANK_ALERTS": str(self.d / "a.log"), "TANK_LOG": str(self.d / "tanks.jsonl")}
        p = mock.patch.dict(os.environ, env)
        p.start()
        self.addCleanup(p.stop)
        for n in ("FILE", "ALERTS"):
            q = mock.patch.object(tankgate, n, Path(env["TANK_FILE" if n == "FILE" else "TANK_ALERTS"]))
            q.start()
            self.addCleanup(q.stop)

    def read(self):
        return [json.loads(l) for l in (self.d / "tanks.jsonl").read_text().splitlines()]

    def test_TANK_1_a_reading_appends_one_line_with_subscription_percent_reset_and_session(self):
        with mock.patch.dict(os.environ, {"CLAUDE_CODE_ENTRYPOINT": "cli"}):
            tankgate.record(PAYLOAD, now=1000, err=io.StringIO())
        row = self.read()[-1]
        self.assertEqual((row["subscription"], row["label"], row["five"], row["week"], row["resets"], row["session"]), ("CLI", "Pro", 41, 12, "4:50pm", "s9"))

    def test_TANK_2_session_start_names_the_subscription_with_the_most_room(self):
        rows = [{"ts": 1, "subscription": "Desktop", "label": "Pro", "five": 96, "week": 40, "resets": "4:50pm", "session": "a"},
                {"ts": 2, "subscription": "CLI", "label": "Pro", "five": 20, "week": 30, "resets": "", "session": "b"}]
        (self.d / "tanks.jsonl").write_text("\n".join(json.dumps(r) for r in rows))
        self.assertIn("most room: CLI (30% used)", hookcheck.room())

    def test_TANK_3_no_log_says_unread_and_never_raises(self):
        self.assertIn("unread", hookcheck.room())


if __name__ == "__main__":
    unittest.main()
