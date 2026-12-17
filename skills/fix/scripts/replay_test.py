import json
import tempfile
import unittest
from pathlib import Path

import replay


def fp(what, rule="none", ts="2026-12-16", session="s"):
    return {"what": what, "rule": rule, "ts": ts, "session": session}


class Replay(unittest.TestCase):
    def test_REPLAY_1_real_wordings_fall_in_their_class(self):
        self.assertEqual(replay.classify("LAB ended turn after turn with a question the owner had to answer"), "asks-decided")
        self.assertEqual(replay.classify("sessions deliver prose, not a Goliath"), "prose-not-delivery")
        self.assertEqual(replay.classify("GOLDFISH ARE NESTED SESSIONS ON SIDEBAR"), "wrong-role")
        self.assertEqual(replay.classify("claimed what the UI shows without a UI test"), "unverified-claim")
        self.assertEqual(replay.classify("YOU ARE SUPPOSED TO JUST GIVE ME A PRESIDENTIAL BUTTON"), "owner-brief")
        self.assertEqual(replay.classify("something new"), "other")

    def test_REPLAY_2_caught_missed_and_returned_are_counted_per_class(self):
        data = [fp("asked again", "echo-request"), fp("asks a question the owner answered"), fp("prose again"), fp("more prose")]
        out = replay.table(data, {"echo-request"})
        ask = out["asks-decided"]
        self.assertEqual((ask["total"], ask["caught"], ask["missed"], ask["returned"]), (2, 1, 1, 1))
        prose = out["prose-not-delivery"]
        self.assertEqual((prose["total"], prose["caught"], prose["missed"], prose["returned"]), (2, 0, 2, 0))

    def test_REPLAY_3_the_command_prints_the_same_numbers_twice(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d) / ".harness/facepalms"
            folder.mkdir(parents=True)
            (folder / "s.jsonl").write_text(json.dumps(fp("prose, not a Goliath")) + "\n")
            self.assertEqual(replay.report(d), replay.report(d))
            self.assertIn("prose-not-delivery", replay.report(d))


if __name__ == "__main__":
    unittest.main()
