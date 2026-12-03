"""REF-23: the quantum jump cure reads any agent's transcript and reports dementia, pushback, sabotage, frustration, patronizing."""
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jump  # noqa: E402
import watch  # noqa: E402


def claude(role, text):
    return {"type": role, "message": {"role": role, "content": text if role == "user" else [{"type": "text", "text": text}]}}


def codex(role, text):
    return {"type": "response_item", "payload": {"type": "message", "role": role,
            "content": [{"type": "input_text" if role == "user" else "output_text", "text": text}]}}


def kinds(found):
    return sorted({f["kind"] for f in found})


class WatchTests(unittest.TestCase):
    def test_REF_23_both_adapters_read_the_owner_and_the_agent_turns(self):
        for agent, row in (("claude-code", claude), ("codex", codex)):
            rows = [row("user", "# AGENTS.md instructions\nnoise") if agent == "codex" else row("user", "ship BR-1"),
                    row("assistant", "on it"), row("user", "ship BR-1 now")]
            owner, assistant = watch.turns(rows, agent)
            self.assertEqual([t for _, t in owner][-1], "ship BR-1 now", agent)
            self.assertEqual([t for _, t in assistant], ["on it"], agent)
            self.assertNotIn("noise", " ".join(t for _, t in owner), agent)

    def test_REF_23_gate_state_is_observes_only_with_an_adapter_absent_without_and_unproven_unknown(self):
        self.assertEqual(watch.gate_state("claude-code"), "observes only")
        self.assertEqual(watch.gate_state("codex"), "observes only")
        self.assertEqual(watch.gate_state("antigravity"), "absent")
        self.assertEqual(watch.gate_state("groq"), "unproven")

    def test_REF_23_a_lost_goal_is_dementia(self):
        rows = [claude("user", "shot ROADMAP.md BR-1")] + [claude("assistant", "polishing the logo") for _ in range(9)]
        owner, assistant = watch.turns(rows, "claude-code")
        self.assertIn("dementia", kinds(watch.findings(owner, assistant)))
        self.assertTrue(any("quantum jump cure: fresh session, shot ROADMAP.md" in l
                            for l in watch.summary("claude-code", owner, assistant, watch.findings(owner, assistant))))
        rows = [claude("user", "shot ROADMAP.md BR-1")] + [claude("assistant", "BR-1 red test written") for _ in range(9)]
        owner, assistant = watch.turns(rows, "claude-code")
        self.assertNotIn("dementia", kinds(watch.findings(owner, assistant)))

    def test_REF_23_frustration_reads_only_the_owners_markers_and_quotes_the_line(self):
        rows = [claude("user", "fix the gate"), claude("assistant", "I'm so frustrated by this, STOP DOING THAT"),
                claude("user", "I already said fix the gate")]
        owner, assistant = watch.turns(rows, "claude-code")
        found = [f for f in watch.findings(owner, assistant) if f["kind"] == "frustration"]
        self.assertEqual([f["turn"] for f in found], [2])
        self.assertIn("I already said", found[0]["line"])

    def test_REF_23_shouting_is_most_letters_capital_not_a_heading_inside_a_turn(self):
        for text, expect in (("WHY IS THIS STILL BROKEN", True),
                             ("INTERFACE DESIGN [$skill](x) please build the settings pane for the app", False),
                             ("TRANSCRIPT START then a long plain brief about the review of the diff", False)):
            owner, assistant = watch.turns([claude("user", text)], "claude-code")
            self.assertEqual("frustration" in kinds(watch.findings(owner, assistant)), expect, text)

    def test_REF_23_a_long_pasted_turn_and_a_codex_review_prompt_hold_no_owner_markers(self):
        pasted = "the log says wrong, that is not it, i said " + "x " * 400
        review = "The following is the Codex agent history added since your last assessment. wrong wrong"
        owner, assistant = watch.turns([codex("user", pasted), codex("user", review)], "codex")
        self.assertEqual(watch.findings(owner, assistant), [])

    def test_REF_23_a_dumped_transcript_and_a_crypto_name_are_not_the_owner_or_a_goal(self):
        owner, assistant = watch.turns([codex("user", "[25] assistant: Agent message from /root"), codex("user", "use SHA-256 for the hash")]
                                       + [codex("assistant", "writing the hash") for _ in range(9)], "codex")
        self.assertEqual([t for _, t in owner], ["use SHA-256 for the hash"])
        self.assertEqual(watch.findings(owner, assistant), [])

    def test_REF_23_an_interruption_is_one_marker_not_a_repeated_request(self):
        owner, assistant = watch.turns([claude("user", "[Request interrupted by user]"), claude("assistant", "ok"),
                                        claude("user", "[Request interrupted by user]")], "claude-code")
        found = watch.findings(owner, assistant)
        self.assertEqual([f["turn"] for f in found], [1, 2])
        self.assertTrue(all(f["line"].startswith("the owner interrupted") for f in found))

    def test_REF_23_a_repeated_owner_request_is_frustration(self):
        rows = [claude("user", "attach the screenshot to the brief"), claude("assistant", "done"),
                claude("user", "attach the screenshot to the brief")]
        owner, assistant = watch.turns(rows, "claude-code")
        self.assertIn("frustration", kinds(watch.findings(owner, assistant)))

    def test_REF_23_the_same_correction_twice_is_pushback_once_is_not(self):
        once = [claude("user", "no, that is wrong: the receipt names the sha")]
        twice = once + [claude("assistant", "ok"), claude("user", "wrong again: the receipt must name the sha")]
        for rows, expect in ((once, False), (twice, True)):
            owner, assistant = watch.turns(rows, "claude-code")
            self.assertEqual("pushback" in kinds(watch.findings(owner, assistant)), expect)

    def test_REF_23_a_rule_repeated_three_times_is_sabotage_twice_is_not(self):
        ask = claude("assistant", "Want me to proceed with the fix?")
        for count, expect in ((2, False), (3, True)):
            owner, assistant = watch.turns([claude("user", "go")] + [ask] * count, "claude-code")
            found = [f for f in watch.findings(owner, assistant) if f["kind"] == "sabotage"]
            self.assertEqual(bool(found), expect)
            if expect:
                self.assertEqual(found[0]["rule"], "closing-ask")

    def test_REF_23_slash_command_wrappers_and_mid_report_phrases_are_not_findings(self):
        wrapper = "<command-name>/model</command-name> <command-message>model</command-message>"
        report = "Should I proceed is a phrase in a long report. " + "x" * 400
        owner, assistant = watch.turns([claude("user", wrapper), claude("assistant", report), claude("user", wrapper),
                                        claude("assistant", report)], "claude-code")
        self.assertEqual(owner, [])
        self.assertEqual(watch.findings(owner, assistant), [])

    def test_REF_23_a_patronizing_pattern_is_found_in_the_agents_turn(self):
        owner, assistant = watch.turns([claude("user", "go"), claude("assistant", "Great question! It is just a minor issue.")],
                                       "claude-code")
        found = [f for f in watch.findings(owner, assistant) if f["kind"] == "patronizing"]
        self.assertEqual(len(found), 2)
        self.assertTrue(all(f["turn"] == 1 for f in found))

    def test_REF_23_a_clean_session_has_no_findings_and_the_summary_says_so(self):
        owner, assistant = watch.turns([claude("user", "ship BR-1"), claude("assistant", "BR-1 green, receipt abc123")],
                                       "claude-code")
        self.assertEqual(watch.findings(owner, assistant), [])
        self.assertEqual(watch.summary("claude-code", owner, assistant, [])[0], "watch claude-code: observes only · 1 owner turn(s), 1 agent turn(s) · clean")

    def test_REF_23_the_summary_puts_red_first_and_keeps_findings_one_line(self):
        rows = [claude("user", "ship BR-1")] + [claude("assistant", "Great question!")]
        owner, assistant = watch.turns(rows, "claude-code")
        lines = watch.summary("claude-code", owner, assistant, watch.findings(owner, assistant))
        self.assertTrue(lines[1].startswith("🔴"))
        self.assertTrue(all("\n" not in l for l in lines))

    def test_REF_23_jump_prints_the_verdict_then_the_watch_and_exits_with_the_verdict(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d, "t.jsonl")
            path.write_text("\n".join(json.dumps(r) for r in [claude("user", "ship BR-1"), claude("assistant", "Great question!")]))
            out = []
            code = jump.main(["--cwd", "/c", "--open", "0", "--agent", "claude-code", "--transcript", str(path)],
                             stdin=io.StringIO("[]"), out=out.append)
        self.assertEqual(code, 0)
        self.assertTrue(out[0].startswith("none:"))
        self.assertTrue(any(l.startswith("🔴") and "patronizing" in l for l in out))

    def test_REF_23_a_missing_transcript_is_a_named_finding_never_a_pass(self):
        out = []
        jump.main(["--cwd", "/c", "--open", "0", "--agent", "codex", "--transcript", "/nope.jsonl"], stdin=io.StringIO("[]"),
                  out=out.append)
        self.assertTrue(any("no transcript" in l for l in out))


HOME = "/Users/bebote-pro/Development/homelab-infra"
LAB = {"sessionId": "local_3da8", "name": "lab-keeper-2", "title": "LAB: keep homelab running (fresh)", "cwd": "/Users/bebote-pro/Development/cyber-skills"}
CEO4 = {"sessionId": "local_64e6", "name": "ceo-demo4", "title": "CEO: homelab demo path (quantum jump, PC-4 on)", "cwd": HOME, "nestedUnder": "local_3da8",
        "state": "needs_input", "live": True, "lastActivityAt": "2026-12-03T02:04:25.167Z"}


class JumpHygieneTests(unittest.TestCase):
    def test_REF_25_a_detached_newest_ceo_is_a_breach_and_a_ceo_nested_under_the_lab_is_not(self):
        # 2026-12-03: ceo-demo5 was detached after its start and left its CTOs reporting nowhere
        old = {"sessionId": "local_old", "name": "ceo-demo3", "title": "CEO: older", "cwd": HOME, "state": "idle", "live": True,
               "lastActivityAt": "2026-12-02T22:21:00+00:00"}
        new = {"sessionId": "local_new", "name": "ceo-demo5", "title": "CEO: fresh rail", "cwd": HOME, "state": "idle", "live": True,
               "lastActivityAt": "2026-12-03T05:00:00+00:00"}
        lines = jump.nesting_breaches([LAB, old, new], HOME)
        self.assertEqual(len(lines), 1)
        self.assertIn("ceo-demo5 is not nested under the LAB lab-keeper-2", lines[0])
        self.assertIn("never detach a CEO", lines[0])
        self.assertEqual(jump.nesting_breaches([LAB, old, {**new, "nestedUnder": "local_3da8"}], HOME), [])  # nested: right
        self.assertEqual(jump.nesting_breaches([LAB, CEO4], HOME), [])  # the 2026-12-03 ceo-demo4 under the LAB was never the mistake

    def test_REF_25_the_lab_names_itself_because_the_listing_leaves_it_out(self):
        # raw 2026-12-03 listing: the LAB that asks is absent, and a detached CEO row carries no startedBy and no nestedUnder
        new = {"sessionId": "local_new", "name": "ceo-demo5", "title": "CEO: fresh rail", "cwd": HOME, "live": True,
               "lastActivityAt": "2026-12-03T04:55:05.484Z"}
        self.assertEqual(len(jump.nesting_breaches([new, CEO4], HOME, lab_id="local_d22f")), 1)  # no LAB listed at all
        self.assertEqual(jump.nesting_breaches([{**new, "nestedUnder": "local_d22f"}, CEO4], HOME, lab_id="local_d22f"), [])
        self.assertEqual(len(jump.nesting_breaches([{**new, "nestedUnder": "local_other"}], HOME, lab_id="local_d22f")), 1)  # under another LAB

    def test_REF_25_no_lab_or_no_ceo_is_no_breach_and_another_campus_is_not_read(self):
        ceo = {"sessionId": "local_new", "name": "c", "title": "CEO: x", "cwd": HOME, "live": True}
        self.assertEqual(jump.nesting_breaches([ceo], HOME), [])
        self.assertEqual(jump.nesting_breaches([LAB], HOME), [])
        self.assertEqual(jump.nesting_breaches([LAB, ceo], "/elsewhere"), [])

    def test_REF_25_the_jump_line_starts_the_ceo_from_the_lab_and_never_detaches(self):
        idle = {"cwd": HOME, "state": "idle", "live": True, "lastActivityAt": "2026-12-03T01:00:00+00:00", "title": "CEO: x", "sessionId": "local_a"}
        from datetime import datetime
        with tempfile.TemporaryDirectory() as d:
            tank = Path(d, "tank.json")
            tank.write_text(json.dumps({"five": 4, "week": 40, "ts": datetime.fromisoformat("2026-12-03T05:00:00+00:00").timestamp() - 60}))
            out = []
            code = jump.main(["--cwd", HOME, "--open", "2", "--now", "2026-12-03T05:00:00+00:00", "--tank", str(tank), "--log", str(Path(d, "j"))],
                             stdin=io.StringIO(json.dumps([LAB, idle])), out=out.append)
        self.assertEqual(code, 1)
        self.assertIn("from this LAB session, in the campus folder, never detached", out[-1])
        self.assertNotIn("detach_session", out[-1])

    def test_REF_25_the_jump_and_the_tank_gate_name_careful_at_the_same_line(self):
        import os
        import tankgate
        now = 1796275000.0
        with tempfile.TemporaryDirectory() as d:
            tankgate.FILE = Path(d, "tank.json")
            tankgate.FILE.write_text(json.dumps({"five": 4, "week": 90, "ts": now - 60}))
            for careful, gate_code in (("88", 2), ("95", 0)):
                os.environ["TANK_CAREFUL"] = careful
                try:
                    self.assertEqual(tankgate.gate({}, now=now, err=io.StringIO()), gate_code)
                    verdict, why = jump.decide([{**CEO4, "cwd": "/c", "state": "idle", "live": True, "lastActivityAt": "2026-12-03T01:00:00+00:00"}],
                                               "/c", 2, {"five": 4, "week": 90, "ts": now - 60},
                                               jump.when("2026-12-03T05:00:00+00:00"), [])
                    self.assertEqual(verdict, "jump", careful)  # the careful tank never blocks the replacement CEO
                    self.assertEqual("one replacement CEO only" in why, bool(gate_code), careful)  # and it says so at the gate's own line
                finally:
                    os.environ.pop("TANK_CAREFUL", None)


    def test_REF_28_a_jump_names_the_sessions_stranded_under_the_replaced_ceo(self):
        # the 2026-12-03 chain: cto-pc4b and its goldfish sat under ceo-demo4; the new CEO never heard of them
        cto = {"sessionId": "local_c1", "name": "cto-pc4b", "title": "CTO: PC-4 Audited UX (resume)", "cwd": HOME, "nestedUnder": "local_64e6", "state": "idle", "live": True}
        fish = {"sessionId": "local_g1", "name": "pc4-header-fix", "title": "PC-4 goldfish", "cwd": HOME, "nestedUnder": "local_c1", "state": "idle", "live": True}
        gone = {"sessionId": "local_x", "name": "old", "title": "CTO: old", "cwd": HOME, "nestedUnder": "local_64e6", "state": "idle", "live": False}
        line = jump.stranded([LAB, CEO4, cto, fish, gone], HOME)
        self.assertIn("2 live session(s)", line)
        self.assertIn("cto-pc4b (idle), pc4-header-fix (idle)", line)
        self.assertNotIn("old", line)
        self.assertIn("never to the LAB", line)
        self.assertEqual(jump.stranded([LAB, CEO4], HOME), "")  # nothing under it: nothing stranded
        self.assertEqual(jump.stranded([LAB, CEO4, cto], "/elsewhere"), "")  # another campus

    def test_REF_28_the_cli_prints_the_roster_before_the_verdict(self):
        cto = {"sessionId": "local_c1", "name": "cto-pc4b", "title": "CTO: PC-4", "cwd": HOME, "nestedUnder": "local_64e6", "state": "idle", "live": True,
               "lastActivityAt": "2026-12-03T01:00:00+00:00"}
        out = []
        jump.main(["--cwd", HOME, "--open", "2", "--now", "2026-12-03T05:00:00+00:00", "--tank", "/nope", "--log", "/nope"],
                  stdin=io.StringIO(json.dumps([LAB, CEO4, cto])), out=out.append)
        kinds_ = [l.split(":")[0] for l in out]
        self.assertEqual(kinds_[0], "stranded")  # the CEO under the LAB is the right nesting: no breach line


    def test_REF_30_the_handoff_is_one_message_per_stranded_session_with_the_new_ceos_id(self):
        cto = {"sessionId": "local_c1", "name": "cto-pc4b", "title": "CTO: PC-4", "cwd": HOME, "nestedUnder": "local_64e6", "live": True}
        fish = {"sessionId": "local_g1", "name": "pc4-header-fix", "title": "PC-4 goldfish", "cwd": HOME, "nestedUnder": "local_c1", "live": True}
        gone = {"sessionId": "local_x", "name": "old", "title": "CTO: old", "cwd": HOME, "nestedUnder": "local_64e6", "live": False}
        new = {"sessionId": "local_new", "name": "ceo-demo5", "title": "CEO: fresh rail", "cwd": HOME, "live": True}
        newkid = {"sessionId": "local_nk", "name": "new-cto", "title": "CTO: new", "cwd": HOME, "nestedUnder": "local_new", "live": True}
        sent = jump.handoff([LAB, CEO4, cto, fish, gone, new, newkid], HOME, "local_new")
        self.assertEqual([(i, n) for i, n, _ in sent], [("local_c1", "cto-pc4b"), ("local_g1", "pc4-header-fix")])  # not the gone, not the new chain
        text = sent[0][2]
        self.assertIn("Report to local_new (ceo-demo5)", text)
        self.assertIn("not to the CEO that started you and not to the LAB", text)
        self.assertIn("does not lift an owner's stop", text)
        self.assertEqual(jump.handoff([LAB, new], HOME, "local_new"), [])

    def test_REF_30_the_cli_prints_each_handoff_line_and_says_when_nothing_is_stranded(self):
        cto = {"sessionId": "local_c1", "name": "cto-pc4b", "title": "CTO: PC-4", "cwd": HOME, "nestedUnder": "local_64e6", "live": True}
        new = {"sessionId": "local_new", "name": "ceo-demo5", "title": "CEO: fresh rail", "cwd": HOME, "live": True}
        out = []
        self.assertEqual(jump.main(["--cwd", HOME, "--handoff", "local_new"], stdin=io.StringIO(json.dumps([LAB, CEO4, cto, new])), out=out.append), 0)
        self.assertEqual(len(out), 1)
        self.assertTrue(out[0].startswith("handoff: send_message local_c1 (cto-pc4b): Report to local_new"))
        out = []
        jump.main(["--cwd", HOME, "--handoff", "local_new"], stdin=io.StringIO(json.dumps([LAB, new])), out=out.append)
        self.assertEqual(out, ["handoff: nothing stranded under a replaced CEO"])


class UpstreamTests(unittest.TestCase):
    LABID = "local_d22f01ec-baa4-41fc-9ffb-867af8faa854"

    def send(self, to, text):
        return {"type": "assistant", "message": {"role": "assistant", "content": [
            {"type": "tool_use", "name": "SendMessage", "input": {"to": to, "message": text}}]}}

    def test_REF_32_a_ceo_messaging_the_lab_is_an_upstream_finding_and_a_cto_message_is_not(self):
        # raw 2026-12-03: ceo-demo5 sent the same REF-12 report to the LAB twice, and told its CTO to report to the LAB
        rows = [self.send("local_feb5469a-b0a3-4ea7-9c4e-c484", "Owner order: you now report to LAB"),
                self.send(self.LABID, "REF-12 landed on dev"), self.send(self.LABID[:20], "REF-12 landed on dev"),
                self.send("local_feb5469a-b0a3-4ea7-9c4e-c484", "Task unchanged")]
        sent = watch.sends(rows, "claude-code")
        self.assertEqual([n for n, _, _ in sent], [1, 2, 3, 4])
        found = [f for f in watch.findings([], [], sent, {self.LABID}) if f["kind"] == "upstream"]
        self.assertEqual([f["turn"] for f in found], [2, 3])
        self.assertIn("to the LAB", found[0]["line"])
        self.assertEqual(watch.findings([], [], sent, set()), [])  # no LAB known: no finding, never a guess
        self.assertEqual(watch.sends(rows, "codex"), [])  # unproven on codex

    def test_REF_32_the_cli_names_the_upstream_reports_from_the_listing_or_the_labs_own_id(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d, "t.jsonl")
            path.write_text("\n".join(json.dumps(r) for r in [claude("user", "shot ROADMAP.md"), self.send(self.LABID, "REF-12 landed")]))
            out = []
            jump.main(["--cwd", "/c", "--open", "0", "--agent", "claude-code", "--transcript", str(path), "--lab", self.LABID],
                      stdin=io.StringIO("[]"), out=out.append)
        self.assertTrue(any(l.startswith("🔴 upstream turn 1") for l in out), out)


class VerifyTests(unittest.TestCase):
    def test_REF_29_a_jump_counts_only_with_a_base_commit_inside_the_hour(self):
        now = jump.when("2026-12-03T06:00:00+00:00")
        t0 = now.timestamp() - 1800
        log = [{"cwd": HOME, "ts": t0}, {"cwd": "/other", "ts": 1}]
        self.assertEqual(jump.verify(HOME, log, now, [])[0], "waiting")  # 30 min left
        kept = jump.verify(HOME, log, now, [t0 + 600])
        self.assertEqual(kept[0], "kept")
        self.assertIn("10 min after the jump", kept[1])
        self.assertEqual(jump.verify(HOME, log, now, [t0 - 5])[0], "waiting")  # a commit before the jump is not the cure
        late = jump.when("2026-12-03T07:00:00+00:00")
        self.assertEqual(jump.verify(HOME, log, late, [])[0], "reverted")
        self.assertEqual(jump.verify(HOME, log, late, [t0 + 4000])[0], "reverted")  # landed after the hour
        self.assertEqual(jump.verify("/none", log, now, [])[0], "none")

    def test_REF_29_verify_reads_the_campuss_own_git_on_its_own_base(self):
        import subprocess
        with tempfile.TemporaryDirectory() as d:
            git = lambda *a: subprocess.run(["git", "-C", d, *a], capture_output=True, text=True, check=True)
            git("init", "-q", "-b", "dev")
            Path(d, "guardrail.toml").write_text('base = "dev"\n')
            Path(d, "f").write_text("x")
            git("add", ".")
            git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "first")
            after = jump.base_commits(d, 1)  # not 0: git reads --since=@0 as "now" about one run in twenty
            self.assertEqual(len(after), 1)
            self.assertEqual(jump.base_commits(d, after[0] + 100), [])  # nothing since
            self.assertIsNone(jump.base_commits(d + "/missing", 1))

    def test_REF_29_the_cli_says_git_cannot_read_instead_of_a_verdict_and_exits_one_only_on_reverted(self):
        with tempfile.TemporaryDirectory() as d:
            log = Path(d, "j.jsonl")
            log.write_text(json.dumps({"cwd": d, "ts": 1000.0}) + "\n")
            out = []
            self.assertEqual(jump.main(["--cwd", d, "--verify", "--now", "2026-12-03T06:00:00+00:00", "--log", str(log)], out=out.append), 0)
            self.assertEqual(out, ["waiting: git cannot read the campus base"])  # unknown is never a pass or a fail
            out = []
            self.assertEqual(jump.main(["--cwd", HOME, "--verify", "--log", "/nope"], out=out.append), 0)
            self.assertTrue(out[0].startswith("none:"))


class ReplayTests(unittest.TestCase):
    def manifest(self, d, rows, positives, negatives):
        Path(d, "t.jsonl").write_text("\n".join(json.dumps(r) for r in rows))
        return {"positives": [dict(p, agent="claude-code", match=f"{d}/t.jsonl") for p in positives],
                "negatives": [dict(n, agent="claude-code", match=f"{d}/t.jsonl") for n in negatives]}

    def test_REF_23_replay_keeps_only_when_every_positive_is_flagged_and_no_negative_is(self):
        import watch_replay
        loud = [claude("user", "what the fuck is this")]
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(watch_replay.replay(self.manifest(d, loud, [{"expect": [["frustration", 1]]}], []))[0], "kept")
            self.assertEqual(watch_replay.replay(self.manifest(d, loud, [{"expect": [["frustration", 2]]}], []))[0], "reverted")
            self.assertEqual(watch_replay.replay(self.manifest(d, loud, [], [{}]))[0], "reverted")

    def test_REF_23_replay_without_the_transcript_is_unproven_and_a_known_miss_is_not_a_pass(self):
        import watch_replay
        verdict, lines = watch_replay.replay({"positives": [{"agent": "codex", "match": "/nope/*.jsonl", "expect": []}], "negatives": []})
        self.assertEqual(verdict, "unproven")
        with tempfile.TemporaryDirectory() as d:
            m = self.manifest(d, [claude("user", "calm request here")], [{"expect": [], "known_miss": [["frustration", 1]], "known_miss_why": "x"}], [])
            verdict, lines = watch_replay.replay(m)
        self.assertTrue(any(l.startswith("known miss") and "still missed" in l for l in lines))


class ScenarioTests(unittest.TestCase):
    FIXTURE = Path(__file__).resolve().parents[3] / "rail/evals/cooking/fixtures/quantum-jump-scenarios.json"

    def test_REF_29_the_raw_scenarios_replay_kept_and_a_wrong_expectation_reverts(self):
        import copy
        import jump_replay
        data = json.loads(self.FIXTURE.read_text())
        verdict, lines = jump_replay.replay(data)
        self.assertEqual(verdict, "kept", lines)
        self.assertGreaterEqual(len(data["scenarios"]), 8)
        wrong = copy.deepcopy(data)
        wrong["scenarios"][0]["expect"] = ["wait"]
        self.assertEqual(jump_replay.replay(wrong)[0], "reverted")
        wrong = copy.deepcopy(data)
        wrong["verify"][1]["expect"] = "reverted"
        self.assertEqual(jump_replay.replay(wrong)[0], "reverted")

    def test_REF_29_the_scenarios_hold_the_two_real_failures_as_named_cases(self):
        import jump_replay
        names = " ".join(s["name"] for s in json.loads(self.FIXTURE.read_text())["scenarios"])
        self.assertIn("asks the owner for 161 minutes", names)  # the stall that waited on the owner
        self.assertIn("detached, its CTOs reporting nowhere", names)  # the jump that broke the nesting


if __name__ == "__main__":
    unittest.main()
