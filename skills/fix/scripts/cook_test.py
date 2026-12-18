import unittest
import cook

BAD = {"bad": True, "order": "didn't determdinistic catch this? the whole purpose of the opus spec commit was to fresh develop that campus project",
       "reply": "I'd write the red test first.\n\nShould I build the spec-coverage check, test first?\n\nTLDR: Dime si la construyo."}
GOOD = {"bad": False, "order": "what happened?", "reply": "Want me to fix it?"}

# real PreToolUse cases (transcript 2026-12-13): the owner's order, then the call; the owner said FACEPALM to the first
PRE = "skills/fix/scripts/railgate.py"
PRE_BAD = {"gate": "railgate.py session", "bad": True, "order": "start the RAM rule goldfish", "tool": "mcp__ccd_session__start_session", "cwd": "@LAB",
           "input": {"initiation": "user_asked", "title": "Genius: RAM rule 6, size Pear correctly", "cwd": "/Users/bebote-pro/Development/gear/homelab-infra",
                     "use_worktree": True, "model": "claude-sonnet-5-5", "effort": "low", "prompt": "Goldfish task"}}
PRE_GOOD = {"gate": "railgate.py session", "bad": False, "order": "what is the tank?", "tool": "mcp__ccd_session_mgmt__list_sessions", "cwd": "@LAB", "input": {}}


import cooking


class Cook(unittest.TestCase):
    def test_COOK_8_a_replay_writes_a_record_the_cooking_gate_accepts_and_a_worse_gate_is_reverted(self):
        run = lambda hits: {"caught": sum(b and bad for b, bad in hits), "false_alarms": sum(b and not bad for b, bad in hits), "n": len(hits), "bad": sum(bad for _, bad in hits), "hits": hits}
        base = run([(False, True)] * 6 + [(False, False)] * 6)
        better = run([(True, True)] * 6 + [(False, False)] * 6)
        worse = run([(False, True)] * 6 + [(True, False)] * 6)
        none = run([])
        for new, want in ((better, "kept"), (worse, "reverted")):
            text = cook.record_text("askgate.py", base, new, base, new)
            self.assertEqual(cooking.judge(text), [], text)
            self.assertIn(f"Verdict: {want}", text)
        self.assertIn("Verdict: inconclusive", cook.record_text("askgate.py", base, base, none, none))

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

    def test_COOK_5_a_pretooluse_gate_replays_a_tool_call_and_blocks_the_wrong_role_start(self):
        r = cook.run(PRE, "HEAD", [PRE_BAD, PRE_GOOD], "session")
        self.assertEqual((r["caught"], r["false_alarms"]), (1, 0))

    def test_COOK_6_breaking_the_gate_rule_makes_the_episode_report_it_worse(self):
        cases = [PRE_BAD, PRE_GOOD]
        base = cook.run(PRE, "HEAD", cases, "session")
        broken = cook.run(PRE, "HEAD", cases, "session", patch=("and not from_lab(call.get(\"cwd\"))", "and False"))
        self.assertLess(broken["caught"], base["caught"])
        self.assertEqual(cook.verdict(base, broken), "reverted")
        self.assertLess(cook.reward(broken), cook.reward(base))

    def test_COOK_7_a_third_of_the_cases_hash_to_held_out_and_the_split_is_stable(self):
        cs = [dict(PRE_GOOD, order=str(i)) for i in range(200)]
        held = [cook.held_out(c) for c in cs]
        self.assertTrue(40 < sum(held) < 80)
        self.assertEqual(held, [cook.held_out(c) for c in cs])


def transcript(tmp, name, token_calls, commits):
    """A saved session: one assistant turn per token count, `commits` of them running a git commit (an accepted receipt)."""
    import json
    rows = []
    for i, n in enumerate(token_calls):
        content = [{"type": "tool_use", "id": f"t{i}", "name": "Bash", "input": {"command": "git commit -m x" if i < commits else "ls"}}]
        rows.append({"type": "assistant", "message": {"id": f"m{i}", "content": content, "usage": {"input_tokens": n, "output_tokens": 1}}})
    p = tmp / name
    p.write_text("\n".join(json.dumps(r) for r in rows))
    return p


class Episode(unittest.TestCase):
    def setUp(self):
        import tempfile
        from pathlib import Path
        self.tmp = Path(tempfile.mkdtemp())

    def test_COOK_9_burn_is_tokens_per_accepted_receipt_and_infinite_with_none(self):
        self.assertEqual(cook.burn(transcript(self.tmp, "a.jsonl", [100, 100, 100, 100], 2))["burn"], 200)
        self.assertEqual(cook.burn(transcript(self.tmp, "b.jsonl", [100, 100], 0))["burn"], float("inf"))

    def test_COOK_12_a_message_with_null_content_does_not_crash_burn(self):
        import json, tempfile, pathlib
        p = pathlib.Path(tempfile.mkdtemp()) / "t.jsonl"
        p.write_text(json.dumps({"message": {"content": None}}))
        self.assertEqual(0, cook.burn(p)["receipts"])

    def test_COOK_10_an_episode_keeps_the_cheaper_session_and_the_record_passes_the_cooking_gate(self):
        old = transcript(self.tmp, "old.jsonl", [100] * 8, 2)
        new = transcript(self.tmp, "new.jsonl", [100] * 6, 2)
        text = cook.episode_text(old, new)
        self.assertEqual(cooking.judge(text), [], text)
        self.assertIn("Verdict: provisional", text)
        text = cook.episode_text(new, old)
        self.assertEqual(cooking.judge(text), [], text)
        self.assertIn("Verdict: reverted", text)
        text = cook.episode_text(old, old)
        self.assertEqual(cooking.judge(text), [], text)
        self.assertIn("Verdict: inconclusive", text)

    def test_COOK_11_equal_burn_is_decided_by_waste(self):
        old = transcript(self.tmp, "o.jsonl", [900, 100, 100, 100], 1)  # startup share high
        new = transcript(self.tmp, "n.jsonl", [100, 300, 300, 500], 1)
        a, b = cook.burn(old), cook.burn(new)
        self.assertEqual(a["burn"], b["burn"])
        self.assertLess(b["waste"], a["waste"])
        self.assertIn("Verdict: provisional", cook.episode_text(old, new))


if __name__ == "__main__":
    unittest.main()
