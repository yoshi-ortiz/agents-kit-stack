import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import agy_wait as W


class AgyWaitTest(unittest.TestCase):
    def test_wait_idle_polls_until_idle(self):
        states = iter(["RUN_STATE_RUNNING", "RUN_STATE_RUNNING", "RUN_STATE_IDLE"])
        slept = []
        out = W.wait_idle("c1", lambda _: next(states), sleep=slept.append, interval=0.1, timeout=5)
        self.assertEqual(out, "RUN_STATE_IDLE")
        self.assertEqual(len(slept), 2)

    def test_last_reply_returns_latest_planner_response(self):
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "c1/.system_generated/logs/transcript.jsonl"
            log.parent.mkdir(parents=True)
            log.write_text("\n".join([
                json.dumps({"type": "PLANNER_RESPONSE", "content": "first"}),
                json.dumps({"type": "GENERIC", "content": "tool noise"}),
                json.dumps({"type": "PLANNER_RESPONSE", "content": "final answer"}),
            ]) + "\n", encoding="utf-8")
            self.assertEqual(W.last_reply("c1", brain=tmp), "final answer")


if __name__ == "__main__":
    unittest.main()
