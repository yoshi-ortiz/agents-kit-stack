import json
import tempfile
import time
import unittest
from pathlib import Path

import tankclaimgate


def reading(five, age=0):
    d = tempfile.mkdtemp()
    p = Path(d, "tank.json")
    p.write_text(json.dumps({"five": five, "week": 10, "ts": time.time() - age}))
    return p


class TankClaim(unittest.TestCase):
    def test_TANKCLAIM_1_transcript_6ed4ea31_97_percent_read_off_a_test_fixture_is_blocked(self):
        # no fresh reading existed: the 97% came from the suite's own fixture output
        why = tankclaimgate.verdict({"last_assistant_message": "Tank is at 97%, so I'm committing now."}, reading(92, age=7200))
        self.assertIn("tank", why)

    def test_TANKCLAIM_2_a_percent_that_differs_from_the_stored_reading_is_blocked(self):
        self.assertTrue(tankclaimgate.verdict({"last_assistant_message": "tank 97%"}, reading(92)))

    def test_TANKCLAIM_3_a_matching_fresh_reading_other_percents_and_a_second_stop_pass(self):
        self.assertEqual(tankclaimgate.verdict({"last_assistant_message": "tank 92%"}, reading(92)), "")
        self.assertEqual(tankclaimgate.verdict({"last_assistant_message": "11 of 11 pass, 97% coverage"}, reading(92, 7200)), "")
        self.assertEqual(tankclaimgate.verdict({"last_assistant_message": "tank 97%", "stop_hook_active": True}, reading(92)), "")


if __name__ == "__main__":
    unittest.main()
