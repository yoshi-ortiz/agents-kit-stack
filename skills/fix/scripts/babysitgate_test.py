import json
import subprocess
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
        self.assertEqual(run(LONG + " Reply with the first step you will run and its deciding check.").returncode, 0)

    def test_BABY_3_a_short_message_other_tools_and_bad_input_pass(self):
        self.assertEqual(run("ok, go ahead").returncode, 0)
        self.assertEqual(run(LONG, tool="Bash").returncode, 0)
        bad = subprocess.run([sys.executable, str(HERE / "babysitgate.py")], input="not json", capture_output=True, text=True)
        self.assertEqual(bad.returncode, 0)  # a read error allows the call


if __name__ == "__main__":
    unittest.main()
