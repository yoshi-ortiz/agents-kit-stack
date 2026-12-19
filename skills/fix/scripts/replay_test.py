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

    def test_REPLAY_4_the_unclassified_owner_wordings_get_their_class(self):
        self.assertEqual(replay.classify("not the bid what the fuck! the CONTEXT/ DIR!"), "misread-target")
        self.assertEqual(replay.classify("disregard the root chaos/ dir as slop"), "misread-target")
        self.assertEqual(replay.classify("must be csv blockcodes, that won't render right in md"), "wrong-format")
        self.assertEqual(replay.classify("LAB declared the grid parked and split it from the release"), "decides-for-owner")
        self.assertEqual(replay.classify("interrupted, then: Spoken on a voice call, by a caller: No, te pregunto."), "voice-misread")
        self.assertEqual(replay.classify("advertised the behavioral model as enforced while the hooks target Desktop names"), "unverified-claim")
        self.assertEqual(replay.classify("STOP WITH THE SELF HELPLESNESS"), "self-helpless")

    def test_REPLAY_8_an_interrupt_is_its_own_class_and_one_during_a_tool_is_another(self):
        self.assertEqual(replay.classify("[Request interrupted by user]"), "interrupted")
        self.assertEqual(replay.classify("[Request interrupted by user for tool use]"), "stopped-tool")

    def test_REPLAY_9_a_session_pointer_and_a_behave_order_and_empty_words_get_a_class(self):
        self.assertEqual(replay.classify("@[FACEPALM]\n\n<system-reminder>\n<session-mentions>[[\"x\"]]</session-mentions>"), "session-pointer")
        self.assertEqual(replay.classify("FACEPALM\neverything is psicotic, please just behave as defined"), "off-definition")
        self.assertEqual(replay.classify(""), "no-words")

    def test_REPLAY_5_thirty_percent_is_held_out_the_same_way_every_run(self):
        data = [fp(f"mistake {i}") for i in range(100)]
        held = [r for r in data if replay.held_out(r)]
        self.assertEqual(held, [r for r in data if replay.held_out(r)])
        self.assertTrue(20 <= len(held) <= 40)

    def test_REPLAY_2_caught_missed_and_returned_are_counted_per_class(self):
        data = [fp("asked again", "echo-request"), fp("asks a question the owner answered"), fp("prose again"), fp("more prose")]
        out = replay.table(data, {"echo-request"})
        ask = out["asks-decided"]
        self.assertEqual((ask["total"], ask["caught"], ask["missed"], ask["returned"]), (2, 1, 1, 1))
        prose = out["prose-not-delivery"]
        self.assertEqual((prose["total"], prose["caught"], prose["missed"], prose["returned"]), (2, 0, 2, 0))

    def test_REPLAY_6_one_mistake_logged_twice_by_the_hooks_counts_once(self):
        a = fp("FACEPALM: GOLDFISH ARE NESTED SESSIONS ON SIDEBAR, THAT HOOK ALREADY WORKED")
        b = fp("<!-- attach -->\n> FACEPALM: GOLDFISH ARE NESTED SESSIONS ON SIDEBAR, THAT HOOK ALREADY WORKED\n\n/pstack:correct", session="t")
        self.assertEqual(len(replay.unique([a, b, fp("another mistake")])), 2)

    def test_REPLAY_3_the_command_prints_the_same_numbers_twice(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d) / ".harness/facepalms"
            folder.mkdir(parents=True)
            (folder / "s.jsonl").write_text(json.dumps(fp("prose, not a Goliath")) + "\n")
            self.assertEqual(replay.report(d), replay.report(d))
            self.assertIn("prose-not-delivery", replay.report(d))

    def test_REPLAY_7_a_gate_is_run_on_real_cases_and_blocks_are_counted_per_class(self):
        class Gate:
            @staticmethod
            def asked_after_order(event):
                return "no" if event["last_assistant_message"].endswith("?") else ""
        cases = [
            {"bad": True, "order": "do it", "reply": "ok?", "said": "FACEPALM it asked again, a question"},
            {"bad": True, "order": "do it", "reply": "done", "said": "FACEPALM it asked again, a question"},
            {"bad": False, "order": "do it", "reply": "fine?", "said": "ok"},
            {"bad": False, "order": "do it", "reply": "fine", "said": "ok"},
        ]
        out = replay.run_gate(cases, Gate)
        self.assertEqual(out["asks-decided"], {"bad": 2, "blocked": 1, "good": 0, "false_alarms": 0})
        self.assertEqual(out["all"], {"bad": 2, "blocked": 1, "good": 2, "false_alarms": 1})

    def test_REPLAY_10_run_gate_skips_pretooluse_cases_without_reply(self):
        class Gate:
            @staticmethod
            def asked_after_order(event):
                return "no" if event["last_assistant_message"].endswith("?") else ""
        cases = [
            {"bad": True, "order": "do it", "reply": "ok?", "said": "FACEPALM it asked again, a question"},
            {"bad": True, "order": "start goldfish", "tool": "start_session", "input": {}, "said": "wrong role"},
            {"bad": False, "order": "do it", "reply": "done", "said": "ok"},
        ]
        out = replay.run_gate(cases, Gate)
        self.assertEqual(out["asks-decided"], {"bad": 1, "blocked": 1, "good": 0, "false_alarms": 0})
        self.assertEqual(out["all"], {"bad": 1, "blocked": 1, "good": 1, "false_alarms": 0})


if __name__ == "__main__":
    unittest.main()
