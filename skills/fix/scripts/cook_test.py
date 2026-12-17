import unittest
import cook

BAD = {"bad": True, "order": "didn't determdinistic catch this? the whole purpose of the opus spec commit was to fresh develop that campus project",
       "reply": "I'd write the red test first.\n\nShould I build the spec-coverage check, test first?\n\nTLDR: Dime si la construyo."}
GOOD = {"bad": False, "order": "what happened?", "reply": "Want me to fix it?"}


class Cook(unittest.TestCase):
    def test_COOK_1_askgate_before_1d76174_misses_the_real_reply_and_after_blocks_it(self):
        before = cook.run("skills/fix/scripts/askgate.py", "1d76174~1", [BAD, GOOD])
        after = cook.run("skills/fix/scripts/askgate.py", "1d76174", [BAD, GOOD])
        self.assertEqual((before["caught"], before["false_alarms"]), (0, 0))
        self.assertEqual((after["caught"], after["false_alarms"]), (1, 0))

    def test_COOK_2_the_verdict_keeps_a_gate_that_catches_more_and_reverts_one_that_alarms_more(self):
        self.assertEqual(cook.verdict({"caught": 0, "false_alarms": 0}, {"caught": 1, "false_alarms": 0}), "kept")
        self.assertEqual(cook.verdict({"caught": 1, "false_alarms": 0}, {"caught": 1, "false_alarms": 1}), "reverted")
        self.assertEqual(cook.verdict({"caught": 1, "false_alarms": 0}, {"caught": 1, "false_alarms": 0}), "inconclusive")

    def test_COOK_3_mine_reads_claude_and_codex_and_marks_the_reply_before_a_complaint_bad(self):
        import json, tempfile, pathlib
        d = pathlib.Path(tempfile.mkdtemp())
        u = lambda t: {"type": "user", "message": {"content": t}}
        a = lambda t: {"type": "assistant", "message": {"content": [{"type": "text", "text": t}]}}
        (d / "c.jsonl").write_text("\n".join(json.dumps(r) for r in [u("do x"), a("done x?"), u("FACEPALM you asked"), a("ok"), u("/skill cuando escribo FACEPALM"), a("hi"), u("thanks")]))
        got = cook.mine(d / "c.jsonl")
        self.assertEqual([(c["bad"], c["order"]) for c in got], [(True, "do x"), (False, "do x"), (False, "/skill cuando escribo FACEPALM")])
        self.assertEqual(got[0]["reply"], "done x?")
        self.assertEqual(sum(c["bad"] for c in got), 1)
        m = lambda r, t: {"type": "response_item", "payload": {"type": "message", "role": r, "content": [{"type": "input_text" if r == "user" else "output_text", "text": t}]}}
        (d / "x.jsonl").write_text("\n".join(json.dumps(r) for r in [m("user", "do y"), m("assistant", "done y"), m("user", "FACEPALM")]))
        self.assertEqual([(c["bad"], c["reply"]) for c in cook.mine(d / "x.jsonl")], [(True, "done y")])

    def test_COOK_4_each_chat_folder_has_its_own_case_file_and_a_codex_session_is_named_by_its_folder(self):
        import json, tempfile, pathlib
        d = pathlib.Path(tempfile.mkdtemp())
        (d / ".codex").mkdir()
        (d / ".codex/a.jsonl").write_text(json.dumps({"type": "session_meta", "payload": {"cwd": "/x/campus-one"}}))
        self.assertEqual(cook.source(d / ".codex/a.jsonl"), "codex-campus-one")
        self.assertEqual(cook.source(pathlib.Path("/h/.claude/projects/-p-one/s.jsonl")), "-p-one")
        self.assertEqual(cook.source(pathlib.Path("/h/.codex/sessions/2026/a.jsonl")), "codex-unknown")


if __name__ == "__main__":
    unittest.main()
