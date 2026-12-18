import json
import subprocess
import sys
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
LONG = "Teammate note from the LAB: burn down the roots. " + "Source and goal follow. " * 12


def run(message, tool="SendMessage"):
    event = {"tool_name": tool, "tool_input": {"to": "local_x", "message": message}}
    return subprocess.run([sys.executable, str(HERE / "babysitgate.py")], input=json.dumps(event), capture_output=True, text=True)


class BabysitGate(unittest.TestCase):
    def test_BABY_1_a_long_coaching_message_with_no_echo_request_is_refused(self):
        result = run(LONG)
        self.assertEqual(result.returncode, 2)
        self.assertIn("Reply with", result.stderr)

    def test_BABY_2_the_same_message_with_an_echo_request_goes(self):
        self.assertEqual(run(LONG + " Reply with the first step you will run and its deciding check, then run it in this turn.").returncode, 0)

    def test_BABY_3_a_short_message_other_tools_and_bad_input_pass(self):
        self.assertEqual(run("ok, go ahead").returncode, 0)
        self.assertEqual(run(LONG, tool="Bash").returncode, 0)
        bad = subprocess.run([sys.executable, str(HERE / "babysitgate.py")], input="not json", capture_output=True, text=True)
        self.assertEqual(bad.returncode, 0)  # a read error allows the call

    def test_BABY_4_a_message_that_orders_the_peer_to_nest_goldfish_is_refused(self):
        # owner facepalm, 2026-12-16: goldfish are nested sessions on the sidebar and goldfishgate already enforces it
        result = run("Nest the goldfish under you and start PC-21. Reply with the first step you will run and its deciding check.")
        self.assertEqual(result.returncode, 2)
        self.assertIn("goldfishgate", result.stderr)

    def test_BABY_5_naming_a_goldfish_without_ordering_the_nesting_goes(self):
        self.assertEqual(run("PC-21 goldfish report is due. Reply with the first step you will run and its deciding check.").returncode, 0)


class NoCardOrder(unittest.TestCase):
    """2026-12-16: every goldfish the CTO started on a turn the LAB opened became a card the owner had to click."""

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import babysitgate as gate

    def test_the_lab_messages_that_made_cards_are_refused_and_a_cancel_passes(self):
        send = lambda text: self.gate.verdict({"tool_name": "SendMessage", "tool_input": {"message": text}})
        for text in ("2. Make one click enough: replace the Mesa card with one Genius card whose brief is the queue.",
                     "On yes, merge through dev-gate and then propose the next Genius card."):
            self.assertIn("card", send(text), text)
        self.assertEqual(send("CTO: cancel the approval card; the LAB briefs the owner."), "")


class RunNow(unittest.TestCase):
    ECHO_ONLY = LONG + " Reply with the first step you will run and its deciding check."

    def test_BABY_6_an_echo_that_lets_the_peer_stop_at_a_plan_is_refused(self):
        result = run(self.ECHO_ONLY)
        self.assertEqual(result.returncode, 2)
        self.assertIn("run it in this turn", result.stderr)

    def test_BABY_7_an_echo_that_orders_the_step_run_now_goes(self):
        self.assertEqual(run(self.ECHO_ONLY + " Then run it in this turn; stop only when the check has run.").returncode, 0)

    def test_BABY_8_a_note_that_asks_for_no_action_needs_no_echo(self):
        self.assertEqual(run(LONG + " No action and no reply.").returncode, 0)


if __name__ == "__main__":
    unittest.main()
