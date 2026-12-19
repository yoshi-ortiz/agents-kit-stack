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

    def test_dispatch_creates_waits_and_returns_reply_for_qa(self):
        states = iter(["RUN_STATE_RUNNING", "RUN_STATE_IDLE"])
        slept = []
        cid, reply = W.dispatch(
            "proj-1", "QA task", "do work", "127.0.0.1:1", "tok",
            create=lambda: "conv-99",
            existing=lambda: [],
            fetch=lambda c: next(states),
            read_reply=lambda c: f"reply from {c}",
            sleep=slept.append,
        )
        self.assertEqual(cid, "conv-99")
        self.assertEqual(reply, "reply from conv-99")
        self.assertEqual(len(slept), 1)

    def test_dispatch_refuses_a_second_thread_when_the_project_has_open_ones(self):
        made = []
        cid, reply = W.dispatch("p", "t", "x", "a", "t", create=lambda: made.append(1) or "c2",
                                existing=lambda: [("c1", "CTO", "RUN_STATE_IDLE")])
        self.assertEqual(cid, "")
        self.assertIn("c1", reply)
        self.assertEqual(made, [])
        cid, _ = W.dispatch("p", "t", "x", "a", "t", new=True, create=lambda: "c2", fetch=lambda c: "RUN_STATE_IDLE",
                            read_reply=lambda c: "ok", existing=lambda: [("c1", "CTO", "RUN_STATE_IDLE")])
        self.assertEqual(cid, "c2")


if __name__ == "__main__":
    unittest.main()
