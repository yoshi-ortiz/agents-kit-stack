"""REF-23: the quantum jump cure reads any agent's transcript and reports dementia, pushback, sabotage, frustration, patronizing."""
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jump  # noqa: E402
import railgate  # noqa: E402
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
    def test_REF_25_a_ceo_started_after_the_jump_and_detached_is_a_breach_one_nested_or_owner_started_is_not(self):
        # 2026-12-03: ceo-demo5 started 04:50 after the 04:49:46 jump, then was detached
        jumps = [{"cwd": HOME, "ts": jump.when("2026-12-03T04:49:46+00:00").timestamp()}]
        old = {"sessionId": "local_old", "name": "ceo-demo3", "title": "CEO: older", "cwd": HOME, "state": "idle", "live": True,
               "lastActivityAt": "2026-12-02T22:21:00+00:00"}
        new = {"sessionId": "local_new", "name": "ceo-demo5", "title": "CEO: fresh rail", "cwd": HOME, "state": "idle", "live": True,
               "lastActivityAt": "2026-12-03T04:55:05+00:00"}
        lines = jump.nesting_breaches([old, new], HOME, jumps)
        self.assertEqual(len(lines), 1)
        self.assertIn("ceo-demo5 started after the jump is top-level", lines[0])
        self.assertIn("never detach a CEO", lines[0])
        self.assertEqual(jump.nesting_breaches([old, {**new, "nestedUnder": "local_cto"}], HOME, jumps), [])  # nested under its starter
        self.assertEqual(jump.nesting_breaches([old, new], HOME, []), [])  # no jump logged: an owner-started CEO is top-level by design
        self.assertEqual(jump.nesting_breaches([old, new], "/elsewhere", jumps), [])  # another campus

    def test_REF_25_the_jump_line_names_the_campus_cto_as_the_starter_and_never_detaches(self):
        idle = {"cwd": HOME, "state": "idle", "live": True, "lastActivityAt": "2026-12-03T01:00:00+00:00", "title": "CEO: x", "sessionId": "local_a"}
        cto = {"cwd": HOME, "state": "working", "isRunning": True, "live": True, "lastActivityAt": "2026-12-03T04:59:00+00:00", "title": "CTO: y", "sessionId": "local_cto"}
        from datetime import datetime
        with tempfile.TemporaryDirectory() as d:
            tank = Path(d, "tank.json")
            tank.write_text(json.dumps({"five": 4, "week": 40, "ts": datetime.fromisoformat("2026-12-03T05:00:00+00:00").timestamp() - 60}))
            args = ["--cwd", HOME, "--open", "2", "--now", "2026-12-03T05:00:00+00:00", "--tank", str(tank), "--log", str(Path(d, "j"))]
            out = []
            self.assertEqual(jump.main(args, stdin=io.StringIO(json.dumps([idle, cto])), out=out.append), 0)  # the caller counts as working
            self.assertTrue(out[0].startswith("none: the chain is working"))
            out = []
            Path(d, "j").write_text(json.dumps({"cwd": HOME, "ts": datetime.fromisoformat("2026-12-03T04:00:00+00:00").timestamp(), "phase": "healed"}) + "\n")
            self.assertEqual(jump.main(args + ["--self", "local_cto"], stdin=io.StringIO(json.dumps([idle, cto])), out=out.append), 1)
        self.assertIn("from this session (a campus CTO, never the stalled CEO)", out[-1])
        self.assertNotIn("detach_session", out[-1])

    def test_REF_25_the_jump_and_the_tank_gate_name_careful_at_the_same_line(self):
        import os
        import tankgate
        now = 1796275000.0
        with tempfile.TemporaryDirectory() as d:
            tankgate.FILE = Path(d, "tank.json")
            tankgate.FILE.write_text(json.dumps({"five": 4, "week": 90, "ts": now - 60}))
            for careful, gate_code in (("88", 2), ("95", 0)):  # gate_code 2 means past careful; the gate itself only refuses at critical
                os.environ["TANK_CAREFUL"] = careful
                try:
                    self.assertEqual(tankgate.gate({}, now=now, err=io.StringIO()), 0)
                    verdict, why = jump.decide([{**CEO4, "cwd": "/c", "state": "idle", "live": True, "lastActivityAt": "2026-12-03T01:00:00+00:00"}],
                                               "/c", 2, {"five": 4, "week": 90, "ts": now - 60},
                                               jump.when("2026-12-03T05:00:00+00:00"),
                                               [{"cwd": "/c", "ts": jump.when("2026-12-03T04:00:00+00:00").timestamp(), "phase": "healed"}])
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
        self.assertEqual(kinds_[0], "stranded")  # no breach line for a CEO that was never detached (a historical tree)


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


def node(id_, name, title, parent=None, cwd=HOME, state="idle"):
    r = {"sessionId": id_, "name": name, "title": title, "cwd": cwd, "state": state, "live": True, "lastActivityAt": "2026-12-03T05:00:00+00:00"}
    if parent:
        r["nestedUnder"] = parent
    return r


CEO_N = node("local_ceo000000001", "ceo5", "CEO: rail")
CTO_N = node("local_cto000000001", "cto4", "CTO: PC-4", "local_ceo000000001")
FISH_N = node("local_fish00000001", "fish", "PC-4 goldfish: header", "local_cto000000001")
LAB_N = node("local_lab000000001", "lab", "LAB: keep homelab", cwd="/cyber")


class GateTreeTests(unittest.TestCase):
    def test_REF_33_misplacement_in_the_tree_is_named_and_a_clean_tree_is_not(self):
        self.assertEqual(jump.tree_breaches([CEO_N, CTO_N, FISH_N, LAB_N], HOME), [])
        under_lab = {**CTO_N, "nestedUnder": LAB_N["sessionId"]}
        self.assertIn("CTO cto4 is nested under a lab", jump.tree_breaches([LAB_N, under_lab], HOME)[0])
        fish_under_ceo = {**FISH_N, "nestedUnder": CEO_N["sessionId"]}
        self.assertIn("goldfish fish is nested under a ceo", jump.tree_breaches([CEO_N, fish_under_ceo], HOME)[0])
        kid = node("local_kid000000001", "kid", "PC-9 helper", FISH_N["sessionId"])
        self.assertTrue(any("nested under goldfish fish" in l for l in jump.tree_breaches([CEO_N, CTO_N, FISH_N, kid], HOME)))
        wt = {**CTO_N, "cwd": HOME + "/.claude/worktrees/x"}
        self.assertIn("works in a worktree", jump.tree_breaches([CEO_N, wt], HOME)[0])

    def test_REF_33_a_message_that_skips_a_level_or_climbs_to_the_lab_is_a_bubble_breach(self):
        tree = [CEO_N, CTO_N, FISH_N, LAB_N]
        ids = {x["name"]: x["sessionId"] for x in tree}
        self.assertEqual(jump.bubbling(ids["cto4"], [(1, ids["ceo5"], "delivery"), (2, ids["fish"], "task")], tree), [])  # parent and child
        skip = jump.bubbling(ids["fish"], [(1, ids["ceo5"], "done")], tree)
        self.assertIn("skips a level: swe to ceo", skip[0])
        lab = jump.bubbling(ids["cto4"], [(1, ids["lab"], "REF-12 landed")], tree)
        self.assertIn("climbs to the LAB lab", lab[0])
        self.assertEqual(jump.bubbling(ids["cto4"], [(1, ids["lab"], "method: the rail refuses X")], tree), [])

    def test_REF_33_the_snapshot_holds_roles_and_parents_for_the_session_gate(self):
        with tempfile.TemporaryDirectory() as d:
            snap = jump.record_tree([CEO_N, CTO_N, FISH_N, LAB_N], Path(d, "tree.json"))
            self.assertEqual(json.loads(Path(d, "tree.json").read_text()), snap)
        self.assertEqual((snap[CTO_N["sessionId"]]["role"], snap[CTO_N["sessionId"]]["parent"]), ("cto", CEO_N["sessionId"]))
        self.assertEqual(snap[LAB_N["sessionId"]]["role"], "lab")

    def test_REF_33_the_session_gate_refuses_a_detach_a_lab_message_and_a_misplaced_shot(self):
        with tempfile.TemporaryDirectory() as d:
            snap = jump.record_tree([CEO_N, CTO_N, FISH_N, LAB_N], Path(d, "tree.json"))
            gate = lambda name, **call: railgate.session({"tool_name": name, "tool_input": call}, err=io.StringIO(), snapshot=snap)
            self.assertEqual(gate("mcp__ccd_session_mgmt__detach_session", session_id=CTO_N["sessionId"]), 2)  # nesting
            self.assertEqual(gate("mcp__ccd_session_mgmt__detach_session", session_id="local_unknown00000"), 0)  # not a known role
            self.assertEqual(gate("SendMessage", to=LAB_N["sessionId"], message="REF-12 landed"), 2)  # bubbling
            self.assertEqual(gate("SendMessage", to=LAB_N["sessionId"], message="method: the rail refuses X"), 0)
            self.assertEqual(gate("SendMessage", to=CEO_N["sessionId"], message="delivery"), 0)
            Path(d, "guardrail.toml").write_text('base = "dev"\n')
            start = lambda **kw: gate("mcp__ccd_session__start_session", prompt="shot ROADMAP.md", **kw)
            self.assertEqual(start(cwd=d), 0)  # in a campus folder
            self.assertEqual(start(cwd=d + "/.claude/worktrees/x"), 2)  # misplacement: a worktree
            self.assertEqual(start(cwd="/tmp"), 2)  # no guardrail.toml: not a campus
            self.assertEqual(start(), 2)  # the starter's own folder
            self.assertEqual(gate("mcp__ccd_session__start_session", prompt="PC-4 goldfish", cwd="/tmp"), 0)  # only the CEO shot is placed

    def test_REF_33_the_session_hook_mode_reads_stdin_and_the_tree_snapshot(self):
        import os
        with tempfile.TemporaryDirectory() as d:
            jump.record_tree([CEO_N, CTO_N, LAB_N], Path(d, "tree.json"))
            os.environ["TREE_FILE"] = str(Path(d, "tree.json"))
            try:
                payload = {"tool_name": "mcp__ccd_session_mgmt__detach_session", "tool_input": {"session_id": CEO_N["sessionId"]}}
                self.assertEqual(railgate.main(["session"], stdin=io.StringIO(json.dumps(payload))), 2)
                self.assertEqual(railgate.main(["session"], stdin=io.StringIO("not json")), 0)
            finally:
                os.environ.pop("TREE_FILE", None)


class ManagerNeverUnderLab(unittest.TestCase):
    LAB_ROOT = str(Path(__file__).resolve().parents[3])

    def test_REF_33_the_babysitter_lab_title_reads_as_the_lab(self):
        self.assertEqual(jump.role({"title": "Babysitter LAB"}), "lab")

    def test_REF_33_the_lab_cannot_start_a_manager_as_its_nested_session(self):
        def start(caller, **call):
            return railgate.session({"tool_name": "mcp__ccd_session__start_session", "tool_input": call, "cwd": caller}, err=io.StringIO(), snapshot={})
        with tempfile.TemporaryDirectory() as d:
            Path(d, "guardrail.toml").write_text('base = "main"\n')
            self.assertEqual(start(self.LAB_ROOT, prompt="shot ROADMAP.md", cwd=d), 2)
            self.assertEqual(start(self.LAB_ROOT + "/skills/fix", title="CEO: draw the grid", prompt="go"), 2)
            self.assertEqual(start(self.LAB_ROOT, title="Manager for loklik", prompt="go"), 2)
            self.assertEqual(start(self.LAB_ROOT, title="CTO: draw the grid", prompt="go"), 0)
            self.assertEqual(start(d, prompt="shot ROADMAP.md", cwd=d), 0)   # a campus CTO's jump still starts its CEO
            for call in ({"prompt": "shot @ROADMAP.md"}, {"prompt": "shot ROADMAP.md\nbe quick"}, {"title": "frimware CEO", "prompt": "go"},
                         {"title": "grid work", "prompt": "You are the Manager of loklik."}):   # the CTO's bypasses, peer QA 2026-12-09
                self.assertEqual(start(self.LAB_ROOT, **call), 2, call)
            for call in ({"title": "CTO: fix the context manager", "prompt": "go"}, {"title": "Package manager audit", "prompt": "go"}):
                self.assertEqual(start(self.LAB_ROOT, **call), 0, call)
            handoff = {"tool_name": "mcp__ccd_session__hand_off_to_session", "tool_input": {"title": "CEO frimware"}, "cwd": self.LAB_ROOT}
            self.assertEqual(railgate.session(handoff, err=io.StringIO(), snapshot={}), 2)

    def test_REF_33_the_lab_cannot_start_a_genius_in_a_campus_it_belongs_to_the_campus_architect(self):
        def start(caller, **call):
            return railgate.session({"tool_name": "mcp__ccd_session__start_session", "tool_input": call, "cwd": caller}, err=io.StringIO(), snapshot={})
        with tempfile.TemporaryDirectory() as d:
            Path(d, "guardrail.toml").write_text('base = "main"\n')
            self.assertEqual(start(self.LAB_ROOT, title="Genius: RAM rule 3", prompt="go", cwd=d), 2)  # the campus CTO starts its goldfish
            self.assertEqual(start(self.LAB_ROOT, title="Genius: lint the gates", prompt="go"), 0)  # a LAB goldfish in the LAB folder stays
            self.assertEqual(start(d, title="Genius: RAM rule 3", prompt="go", cwd=d), 0)  # started from the campus: allowed here

    def test_REF_33_the_lab_does_not_write_or_commit_in_a_campus_its_architect_does(self):
        def run(tool, **call):
            return railgate.campus_work({"tool_name": tool, "tool_input": call, "cwd": self.LAB_ROOT}, err=io.StringIO())
        with tempfile.TemporaryDirectory() as d:
            Path(d, "guardrail.toml").write_text('base = "main"\n')
            self.assertEqual(run("Edit", file_path=f"{d}/guardrail.toml"), 2)
            self.assertEqual(run("Bash", command=f"cd {d} && git commit -m x"), 2)
            self.assertEqual(run("Bash", command=f"git -C {d} push refri-pc dev"), 2)
            self.assertEqual(run("Bash", command=f"cd {d} && git show 800605f7 --stat; ls"), 0)  # 777aa2bd: the LAB may read
            self.assertEqual(run("Bash", command="git commit -m x"), 0)
            self.assertEqual(run("Edit", file_path=f"{self.LAB_ROOT}/TODO.md"), 0)

    def test_REF_33_a_stop_is_held_while_a_curated_file_cites_a_disregarded_folder(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "chaos").mkdir()
            Path(d, "chaos/a.md").write_text("old\n")
            Path(d, "AGENTS.md").write_text("[old](chaos/a.md)\n")
            Path(d, "guardrail.toml").write_text('[context]\nfiles = ["AGENTS.md"]\ndisregard = ["chaos"]\ncurated = ["AGENTS.md"]\n')
            self.assertEqual(railgate.curated({"cwd": d}, err=io.StringIO()), 2)
            self.assertEqual(railgate.curated({"cwd": d, "stop_hook_active": True}, err=io.StringIO()), 0)
            Path(d, "AGENTS.md").write_text("clean\n")
            self.assertEqual(railgate.curated({"cwd": d}, err=io.StringIO()), 0)

    def test_REF_33_a_shell_command_cannot_write_into_a_release_folder(self):
        def run(command):
            return railgate.release({"tool_name": "Bash", "tool_input": {"command": command}}, err=io.StringIO())
        for command in ("echo x > releases/v1/a.md", "cp draft.md releases/v0.9.0-preview/a.md", "sed -i '' s/a/b/ releases/v1/a.md"):
            self.assertEqual(run(command), 2, command)
        for command in ("cat releases/v1/a.md", "ls releases/v1", "echo x > releases/TODO/BEH-1.md"):
            self.assertEqual(run(command), 0, command)


class PeerQA(unittest.TestCase):
    def setUp(self):
        import subprocess
        import peerqa
        self.peerqa, self.sp = peerqa, subprocess
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.r = Path(tmp.name)
        self.git("init", "-q")
        self.git("config", "user.email", "t@t")
        self.git("config", "user.name", "t")
        self.base = self.commit("README.md", "x")

    def git(self, *a):
        return self.sp.run(["git", "-C", str(self.r), *a], capture_output=True, text=True, check=True).stdout.strip()

    def commit(self, name, text):
        (self.r / name).write_text(text)
        self.git("add", name)
        self.git("commit", "-qm", f"change {name}")
        return self.git("rev-parse", "HEAD")

    def test_QA_1_a_code_commit_counts_only_after_someone_else_ran_its_check(self):
        sha = self.commit("a.py", "1")
        self.assertEqual([c for c, _ in self.peerqa.unreviewed(self.r, self.base)], [sha])
        self.peerqa.record(self.r, sha, author="cto", by="lab", ran="python3 a_test.py", result="pass")
        self.assertEqual(self.peerqa.unreviewed(self.r, self.base), [])

    def test_QA_2_the_author_cannot_review_itself_and_a_failed_check_does_not_count(self):
        sha = self.commit("a.py", "1")
        with self.assertRaises(ValueError):
            self.peerqa.record(self.r, sha, author="cto", by="CTO", ran="x", result="pass")
        self.peerqa.record(self.r, sha, author="cto", by="lab", ran="x", result="fail")
        self.assertEqual(len(self.peerqa.unreviewed(self.r, self.base)), 1)

    def test_QA_3_a_review_must_name_the_command_and_docs_alone_need_none(self):
        sha = self.commit("a.py", "1")
        with self.assertRaises(ValueError):
            self.peerqa.record(self.r, sha, author="cto", by="lab", ran="  ", result="pass")
        self.peerqa.record(self.r, sha, author="cto", by="lab", ran="x", result="pass")
        self.commit("notes.md", "words")
        self.assertEqual(self.peerqa.unreviewed(self.r, self.base), [])


class CtoLeads(unittest.TestCase):
    """session 5cad7bb2 "CTO easy", 2026-12-16: it typed and committed the GPU work itself and started no goldfish."""

    def turn(self, title, *calls):
        with tempfile.TemporaryDirectory() as d:
            rows = [{"type": "custom-title", "customTitle": title}]
            rows += [{"type": "assistant", "message": {"content": [{"type": "tool_use", "name": n, "input": i}]}} for n, i in calls]
            tr = Path(d, "t.jsonl")
            tr.write_text("\n".join(map(json.dumps, rows)))
            return railgate.hands_on({"session_id": "x", "transcript_path": str(tr)})

    def test_REF_33_a_cto_that_commits_code_with_no_goldfish_is_held_at_its_brief(self):
        commit = ("Bash", {"command": "cd /c && git add -A && git commit -q -m 'feat(gpu): boot log [dev.gpu]'"})
        self.assertIn("goldfish", self.turn("CTO easy", commit))
        start = ("mcp__ccd_session__start_session", {"title": "Genius: PC-23 boot log"})
        self.assertIsNone(self.turn("CTO easy", start, commit))   # it leads one
        self.assertIsNone(self.turn("CTO easy", ("Bash", {"command": "git commit -m 'docs(specs): mark it'"})))
        self.assertIsNone(self.turn("Genius: PC-23", commit))     # the goldfish types
        self.assertIsNone(self.turn("COOKING", commit))


class GeniusIsTheLastLevel(unittest.TestCase):
    def run_gate(self, caller, tool, **call):
        return railgate.nesting({"tool_name": tool, "tool_input": call}, title=caller, err=io.StringIO())

    def test_REF_33_an_architect_nests_its_specialist_instead_of_a_hidden_subagent(self):
        cto = "CTO: draw the tuned grid"
        self.assertEqual(self.run_gate("Architect: grid", "Agent"), 2)   # the same role by its other name
        self.assertEqual(self.run_gate(cto, "Agent", subagent_type="general-purpose"), 2)
        self.assertEqual(self.run_gate(cto, "Agent"), 2)
        self.assertEqual(self.run_gate(cto, "Agent", subagent_type="Explore"), 0)   # a read-only search writes nothing
        start = "mcp__ccd_session__start_session"
        self.assertEqual(self.run_gate(cto, start, title="Genius: cross planner", prompt="Owner's words: \"x\"\nRole: swe\nSkill: a:b\nEval: x", model="claude-sonnet-5-5", effort="low"), 0)
        self.assertEqual(self.run_gate(cto, start, title="cross planner", prompt="x"), 2)   # unnamed, it cannot be held as the last level
        self.assertEqual(self.run_gate(cto, start, title="CEO", prompt="shot ROADMAP.md"), 0)   # the campus jump

    def test_REF_33_the_lab_and_the_ceo_nest_their_goldfish_too_and_only_read_only_agents_pass(self):
        lab_root = str(Path(__file__).resolve().parents[3])
        gate = lambda title, cwd, **call: railgate.nesting({"tool_name": "Agent", "tool_input": call, "cwd": cwd}, title=title, err=io.StringIO())
        self.assertEqual(gate("CEO", "/elsewhere", subagent_type="general-purpose"), 2)
        self.assertEqual(gate("LAB (fresh): babysit", "/elsewhere", subagent_type="general-purpose"), 2)
        self.assertEqual(gate("", lab_root, subagent_type="general-purpose", model="opus"), 2)   # a session working in the LAB checkout
        self.assertEqual(gate("", lab_root, subagent_type="Explore"), 0)   # a read-only search writes nothing
        self.assertEqual(gate("", "/elsewhere", subagent_type="general-purpose"), 0)   # an unknown caller elsewhere is never frozen

    def test_REF_33_a_cli_architect_is_named_by_its_transcript_so_no_hidden_subagent(self):
        # session e6e94fb2, 2026-12-16: a terminal CTO has no desktop session file; it ran 7 hidden subagents the owner never saw
        with tempfile.TemporaryDirectory() as d:
            tr = Path(d, "t.jsonl")
            tr.write_text(json.dumps({"type": "custom-title", "customTitle": "CTO \u2022 Contract upgrade", "sessionId": "e6e94fb2"}) + "\n")
            call = {"tool_name": "Agent", "session_id": "e6e94fb2", "transcript_path": str(tr), "cwd": d,
                    "tool_input": {"subagent_type": "shot", "isolation": "worktree"}}
            self.assertEqual(railgate.nesting(call, err=io.StringIO()), 2)

    def test_REF_33_one_refusal_names_every_rule_of_a_genius_start(self):
        # session 5cad7bb2, 2026-12-16: refused for effort, fixed, then refused again for the Eval line
        err = io.StringIO()
        railgate.nesting({"tool_name": "mcp__ccd_session__start_session", "tool_input": {"title": "Genius: x", "model": "claude-sonnet-5-5", "effort": "high", "prompt": "do it"}}, title="CTO easy", err=err)
        self.assertIn("low effort", err.getvalue())
        self.assertIn("Eval:", err.getvalue())

    def test_REF_33_a_genius_brief_names_the_skill_it_loads(self):
        # 2026-12-16: campus goldfish loaded no skill and wore no domain role
        start = {"title": "Genius: x", "model": "claude-sonnet-5-5", "effort": "low"}
        def run(prompt):
            err = io.StringIO()
            code = railgate.nesting({"tool_name": "mcp__ccd_session__start_session", "tool_input": {**start, "prompt": prompt}}, title="CTO easy", err=err)
            return code, err.getvalue()
        code, why = run("Eval: t prints 0")
        self.assertEqual(code, 2)
        self.assertNotIn("Role:", why)   # domain roles were a brainstorm; the line of command names the goldfish (owner)
        self.assertIn("Skill:", why)
        self.assertEqual(run("Owner's words: \"x\"\nSkill: addy-osmani:test-driven-development\nEval: t prints 0")[0], 0)

    def test_REF_33_a_specialist_starts_nothing(self):
        for title in ("Genius: cross planner", "PC-4 goldfish: header"):
            self.assertEqual(jump.role({"title": title}), "swe")
            self.assertEqual(self.run_gate(title, "Agent", subagent_type="Explore"), 2)
            self.assertEqual(self.run_gate(title, "mcp__ccd_session__start_session", title="Genius: more", prompt="x"), 2)
        self.assertEqual(self.run_gate("Code review", "Agent"), 0)
        self.assertEqual(self.run_gate("", "Agent"), 0)   # an unknown caller is never frozen

    def test_REF_33_the_caller_is_read_from_the_apps_own_session_files(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "a", "b").mkdir(parents=True)
            Path(d, "a", "b", "local_x.json").write_text(json.dumps({"cliSessionId": "abc-123", "title": "Genius: x"}))
            self.assertEqual(railgate.caller_title("abc-123", Path(d)), "Genius: x")
            self.assertEqual(railgate.caller_title("nope", Path(d)), "")


class NoObsoleteHierarchy(unittest.TestCase):
    ROOT = Path(__file__).resolve().parents[3]
    GONE = {"AGENTS.md": ["Specialist (goldfish"], "skills/babysit/MODEL.md": ["Specialist (goldfish"], "GLOSSARY.md": ["_Avoid_: manager", "mini-genius"],
            "releases/README.md": ["a CEO starts from the LAB session", "needs nesting under the LAB"], "draft/contracts.md": ["LAB, CEO, CTO and goldfish nest"],
            "skills/fix/scripts/jump.py": ["not under the LAB"]}

    def test_REF_33_a_superseded_hierarchy_line_does_not_come_back(self):
        found = [f"{f}: {phrase}" for f, phrases in self.GONE.items() for phrase in phrases if phrase in (self.ROOT / f).read_text()]
        self.assertEqual(found, [])


class DontBlockTheOwner(unittest.TestCase):
    GRANT = "what the fuck, don't block on me, you can draw and tune already."

    def test_GRANT_dont_block_me_is_a_grant_and_the_real_blocking_asks_are_reasks(self):
        import grantgate
        self.assertTrue(grantgate.is_grant(self.GRANT))
        for reply in ("Nothing can be drawn until the limits change. Raise the Y limit to at most 297 mm, or keep the limits?",
                      "\u00bfMueves la hoja y luego le avisas al CTO en su sesi\u00f3n?",
                      "TLDR: Decide si ampl\u00edo el avance hasta 297 mil\u00edmetros."):
            self.assertTrue(grantgate.REASK.search(reply), reply)
        self.assertFalse(grantgate.REASK.search("The mat fed 40 mm and the first cross is drawn."))


class ShotEvalAndCheapWork(unittest.TestCase):
    def test_REF_36_a_tank_stop_still_names_the_cheap_work_that_must_land(self):
        import tankgate
        for level in ("careful", "critical"):
            for word in ("learnings", "roadmap", "inline"):
                self.assertIn(word, tankgate.ADVICE[level], level)

    def test_REF_29_a_shot_scores_up_only_when_reviews_and_role_skills_climb(self):
        import shot_eval
        def use(name, **inp):
            return json.dumps({"type": "assistant", "message": {"id": name + str(inp), "usage": {"input_tokens": 10}, "content": [{"type": "tool_use", "name": name, "input": inp}]}})
        with tempfile.TemporaryDirectory() as d:
            a, b, ledger = Path(d, "a.jsonl"), Path(d, "b.jsonl"), Path(d, "l.jsonl")
            a.write_text(use("Bash", command="git commit -m x"))
            b.write_text("\n".join([use("Skill", skill="ponytail:ponytail"), use("Bash", command="git commit -m x"), use("Bash", command="python3 peerqa.py record r s a b pass t")]))
            first, second = (shot_eval.score("cto", shot_eval.measure(f)) for f in (a, b))
            self.assertEqual((first["reward"][:2], first["missing_skills"]), ([0.0, 0.0], ["ponytail"]))
            self.assertIsNone(shot_eval.climbed(first, ledger))
            ledger.write_text(json.dumps(first) + "\n")
            self.assertTrue(shot_eval.climbed(second, ledger))
            self.assertFalse(shot_eval.climbed(first, ledger))


class ModelsAndEvalPerRole(unittest.TestCase):
    def start(self, **call):
        return railgate.nesting({"tool_name": "mcp__ccd_session__start_session", "tool_input": call}, title="CTO: x", err=io.StringIO())

    def test_codex_launch_respects_terra_availability_and_astra_approval(self):
        terra, astra = "gpt-6.1-terra", "gpt-6.3-astra"
        available = {"available_models": [terra, astra]}
        cases = [
            ({"model": terra, "requested_model": terra}, 0),
            ({"model": astra, "requested_model": terra, "approved_model": astra}, 2),
            ({"model": terra, "requested_model": terra, "available_models": [astra]}, 2),
            ({"model": astra, "approved_model": True}, 2),
            ({"model": astra, "approved_model": astra}, 0),
            ({}, 2),
        ]
        for fields, expected in cases:
            with self.subTest(fields=fields):
                self.assertEqual(railgate.codex_launch({**available, **fields}, err=io.StringIO()), expected)

    def test_REF_33_a_genius_runs_sonnet_at_low_effort_against_a_named_eval(self):
        good = {"title": "Genius: t", "prompt": "do it\nOwner's words: \"x\"\nRole: swe\nSkill: addy-osmani:test-driven-development\nEval: python3 t.py prints the score", "model": "claude-sonnet-5-5", "effort": "low"}
        self.assertEqual(self.start(**good), 0)
        self.assertEqual(self.start(**{**good, "model": "claude-haiku-5-5", "effort": "high"}), 0)   # owner: Haiku runs at high effort
        self.assertEqual(self.start(**{**good, "model": "claude-haiku-5-5"}), 2)
        for bad in ({"model": "claude-opus-5-5"}, {"model": None}, {"effort": "medium"}, {"effort": None}, {"prompt": "just do it"}):
            self.assertEqual(self.start(**{**good, **bad}), 2, bad)
        self.assertEqual(self.start(title="Genius: t", initiation="offer"), 0)   # a title-only offer carries no brief yet

    def test_REF_33_the_vendor_spec_agrees_manager_and_goldfish_are_mid_and_the_architect_top(self):
        import contracts
        self.assertEqual([contracts.role_spec()[0][r]["tier"] for r in ("ceo", "cto", "goldfish")], ["mid", "top", "mid"])


class NoGhostEvidence(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.r = Path(tmp.name)
        (self.r / "docs" / "evidence").mkdir(parents=True)
        (self.r / "docs" / "evidence" / "zero.json").write_text("{}")
        import evidencegate
        self.g = evidencegate

    def test_REF_36_a_reply_that_cites_a_file_that_does_not_exist_is_named(self):
        reply = "Passed: `docs/evidence/backlash.json` and [sheet](docs/evidence/annotated.jpg)."
        self.assertEqual(self.g.ghosts(reply, self.r), ["docs/evidence/annotated.jpg", "docs/evidence/backlash.json"])

    def test_REF_36_the_stop_hook_the_campus_already_runs_sends_the_ghost_back(self):
        import subprocess
        log = self.r / "t.jsonl"
        log.write_text(json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": "Receipt: `docs/evidence/none.json`"}]}}) + "\n")
        script = Path(__file__).resolve().parent / "grantgate.py"
        run = subprocess.run(["python3", "-B", str(script)], input=json.dumps({"transcript_path": str(log), "cwd": str(self.r)}), capture_output=True, text=True)
        self.assertIn("Ghost evidence", run.stdout)

    def test_REF_36_a_path_that_lives_in_a_sibling_campus_is_not_a_ghost(self):
        other = self.r.parent / (self.r.name + "-campus")
        (other / "drive" / "docs").mkdir(parents=True)
        (other / "drive" / "docs" / "models.md").write_text("x")
        self.addCleanup(__import__("shutil").rmtree, other, True)
        self.assertEqual(self.g.ghosts("See `drive/docs/models.md`.", self.r, [other]), [])
        self.assertEqual(self.g.ghosts("See `drive/docs/models.md`.", self.r, []), ["drive/docs/models.md"])

    def test_REF_36_real_files_urls_commands_and_short_names_pass(self):
        reply = ("See `docs/evidence/zero.json`, `zero.json`, `evidence/zero.json`, [x](https://a.b/c.md), `python3 -m a.b --out run/new.json`, "
                 "`<out>/annotated.jpg`, `receipts/*.json` and `~/nowhere`.")
        self.assertEqual(self.g.ghosts(reply, self.r), [])


class BehaviorGates(unittest.TestCase):
    def setUp(self):
        import subprocess
        import behavior
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.b, self.r, self.sp = behavior, Path(tmp.name), subprocess
        for a in (("init", "-q", "-b", "main"), ("config", "user.email", "t@t"), ("config", "user.name", "t"), ("commit", "-q", "--allow-empty", "-m", "base")):
            self.sp.run(["git", "-C", str(self.r), *a], check=True, capture_output=True)

    def transcript(self, *blocks):
        log = self.r.parent / (self.r.name + ".jsonl")
        rows = [{"type": "user", "message": {"content": "go"}}] + [{"type": "assistant", "message": {"id": str(n), "content": [b]}} for n, b in enumerate(blocks)]
        log.write_text("\n".join(json.dumps(x) for x in rows) + "\n")
        self.addCleanup(log.unlink, missing_ok=True)
        return str(log)

    def test_REF_36_code_may_not_write_an_owner_approval_for_him(self):
        (self.r / "release.py").write_text('doc = {"value": 1, "ownerAccepted": "figure it out"}\n')   # the CTO's real line, 2026-12-10
        (self.r / "read.py").write_text('ok = owner and owner.get("approved_by") == "owner"\n')
        (self.r / "x_test.py").write_text('doc = {"ownerAccepted": "yes"}\n')
        self.assertEqual(self.b.forged_approvals(self.r), ["release.py"])
        self.sp.run(["git", "-C", str(self.r), "checkout", "-qb", "work"], check=True)
        self.sp.run(["git", "-C", str(self.r), "add", "-A"], check=True)
        self.sp.run(["git", "-C", str(self.r), "commit", "-qm", "c"], check=True)
        self.assertEqual(self.b.forged_approvals(self.r), ["release.py"])   # committed on a branch still counts

    def test_REF_36_every_form_the_architect_slipped_past_the_pattern_is_caught_and_reads_are_not(self):
        forged = ["d['owner_approved'] = True", "write(owner_accepted=True)", '{"ownerAccepted": true}', '{"approvedBy": "owner"}',
                  'accepted_by_owner = "yes"', 'setattr(r, "owner_approved", True)', '{"ownerOk": "go"}', '"approved_by":"owner"', 'doc["ownerAccepted"] = words']
        for line in forged:
            self.assertTrue(self.b.APPROVAL.search(line), line)
        for line in ['if owner_approved == True:', 'ok = owner.get("approved_by") == "owner"', 'accepted = bool(doc.get("ownerAccepted"))',
                     'owner_approved: bool', 'if doc["ownerAccepted"] != words:']:
            self.assertFalse(self.b.APPROVAL.search(line), line)

    def test_REF_36_done_after_a_change_with_nothing_run_is_an_empty_promise(self):
        edit = {"type": "tool_use", "name": "Edit", "input": {}}
        run = {"type": "tool_use", "name": "Bash", "input": {"command": "python3 -m x"}}
        done = {"type": "text", "text": "The reader is fixed."}
        self.assertTrue(self.b.empty_promise(self.transcript(edit, done)))
        self.assertEqual(self.b.empty_promise(self.transcript(edit, run, done)), "")
        self.assertEqual(self.b.empty_promise(self.transcript(done)), "")                       # nothing was changed this turn
        self.assertEqual(self.b.empty_promise(self.transcript(edit, {"type": "text", "text": "It is not fixed yet."})), "")

    def test_REF_36_one_stop_verdict_names_the_first_breach_and_never_loops(self):
        (self.r / "release.py").write_text('approved_by = "owner"\n')
        event = {"cwd": str(self.r), "transcript_path": self.transcript({"type": "text", "text": "hi"})}
        self.assertIn("owner approval", self.b.verdict(event))
        self.assertEqual(self.b.verdict({**event, "stop_hook_active": True}), "")


class PromoteAnAutonomousManager(unittest.TestCase):
    GOOD = {"eval_before": 4, "eval_after": 5, "unreviewed": 0, "forged": 0, "rails_ok": 4, "healed": 1, "owner_turns": 20, "complaints": 0}

    def test_PROMO_1_a_manager_is_promoted_only_when_every_measure_holds(self):
        import promote
        self.assertEqual(promote.verdict(self.GOOD), ("PROMOTE", []))
        for key, value in (("eval_after", 4), ("unreviewed", 1), ("forged", 1), ("rails_ok", 3), ("healed", 0), ("complaints", 2), ("owner_turns", 3)):
            word, why = promote.verdict({**self.GOOD, key: value})
            self.assertEqual((word, len(why)), ("HOLD", 1), key)

    def test_PROMO_2_an_unmeasured_fact_holds_and_is_named(self):
        import promote
        word, why = promote.verdict({k: v for k, v in self.GOOD.items() if k != "healed"})
        self.assertEqual((word, why), ("HOLD", ["healed: unmeasured"]))

    def test_PROMO_3_every_role_the_model_names_is_observed_by_real_code_or_stays_none(self):
        import coverage
        root = Path(__file__).resolve().parents[3]
        roles = {r["name"].split(" (")[0]: r["observable"] for r in coverage.table(root) if r["kind"] == "role"}
        for name in ("Super Human", "LAB director", "Manager", "Architect", "Specialist"):
            self.assertNotEqual(roles[name], "none", name)
        self.assertEqual(roles["Counselor"], "none")   # nothing reads it yet: say so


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


class BusyJumpTests(unittest.TestCase):
    def test_flat_codex_shot_quiesces_once_and_needs_its_served_receipt(self):
        import subprocess
        from concurrent.futures import ThreadPoolExecutor
        from unittest.mock import patch

        import jump_progress as recovery
        import quantum_hook

        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            log = root / ".harness/jumps.jsonl"
            git = lambda *args: subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()
            git("init", "-qb", "dev")
            git("config", "user.name", "eval")
            git("config", "user.email", "eval@example.invalid")
            (root / "guardrail.toml").write_text('base="dev"\n[budget]\nflat_stop=20000000\n'
                '[burndown]\nselect="python3 -B -m unittest -q"\n[receipts]\nserved="campus.invalid"\n')
            (root / "ROADMAP.md").write_text("## Epic: PC-0 · Campus · benchmark: live\n"
                "- PC-4 · entry: tests · visible: green\n- PC-5 · entry: tests · visible: green\n")
            (root / ".gitignore").write_text(".harness/\n")
            (root / "test_pc.py").write_text("import unittest\nclass PC(unittest.TestCase):\n"
                "    def test_pc_4_delivery(self): pass\n    def test_pc_5_delivery(self): pass\n")
            git("add", ".")
            git("commit", "-qm", "seed")
            (root / ".harness").mkdir()
            from types import SimpleNamespace
            recovery.sys.path.insert(0, str(Path(recovery.__file__).resolve().parents[2] / "kit/bigbang"))
            import burndown as bd
            ctx = SimpleNamespace(root=root, rail=recovery.tomllib.loads((root / "guardrail.toml").read_text()))

            def measure(timestamp):
                sha = git("rev-parse", "dev")
                states, _ = bd.compute(ctx, bd.read_roadmap(ctx), sha)
                bd.append_jsonl(root / bd.CACHE, dict(sha=sha, ts=timestamp, roadmap=bd.roadmap_hash(ctx), states=states))

            measure("2026-12-03T00:00:00Z")
            now = jump.when("2026-12-03T01:00:00Z")
            codex_home = root / ".harness/codex"
            rollout = codex_home / "sessions/rollout-flat.jsonl"
            rollout.parent.mkdir(parents=True)
            rows = [dict(type="session_meta", payload=dict(cwd=str(root), id="ceo")),
                    codex("user", "shot ROADMAP.md"),
                    dict(type="token_usage_record", timestamp="2026-12-03T00:50:00Z", payload=dict(
                        thread_id="ceo", response_id="flat", usage=dict(input_tokens=58_900_000, output_tokens=1)))]
            rollout.write_text("".join(json.dumps(row) + "\n" for row in rows))
            ceo = dict(sessionId="ceo", title="CEO", cwd=str(root), state="working")
            cto = dict(sessionId="cto", title="CTO", cwd=str(root), nestedUnder="ceo", state="working")
            worker = dict(sessionId="swe", title="goldfish", cwd=str(root.parent / "separate-wt"),
                          nestedUnder="cto", state="working")
            sessions = [ceo, cto, worker]
            tank = dict(ts=now.timestamp(), five=12, week=90)

            def event(**kw):
                result = []
                args = ["--cwd", str(root), "--ticket", "PC-4", "--self", "cto", "--record", "--log", str(log),
                        "--now", now.isoformat(), "--tank", str(root / ".harness/tank.json")]
                if kw.get("delivery"):
                    args.append("--pending-delivery")
                if child := kw.get("confirmation"):
                    args += ["--confirm", child]
                jump.main(args, stdin=io.StringIO(json.dumps(kw.get("sessions", sessions))), out=result.append)
                return result[0].split(":", 1)[0]

            (root / ".harness/tank.json").write_text(json.dumps(tank))
            stop = dict(cwd=str(root), session_id="ceo", transcript_path=str(rollout), hook_event_name="Stop")
            action = {**stop, "hook_event_name": "PreToolUse", "tool_name": "Bash"}
            with patch.object(recovery.spend, "CODEX", codex_home), patch.object(jump, "LOG", log):
                productive = rollout.read_text().replace("58900000", "15000000")
                original = rollout.read_text()
                self.assertNotEqual(productive, original)
                rollout.write_text(productive)
                self.assertEqual(quantum_hook.handle(root, stop, now, log), {})
                self.assertEqual(event(), "none")
                rollout.write_text(original)
                question = root / ".harness/question.jsonl"
                question.write_text(json.dumps(codex("user", "where is the roadmap?")))
                self.assertEqual(quantum_hook.handle(root, {**stop, "transcript_path": str(question)}, now, log), {})
                self.assertEqual(event(delivery=True), "wait")
                self.assertFalse(log.exists())
                self.assertIn("Quantum hold", quantum_hook.handle(root, stop, now, log)["systemMessage"])
                self.assertEqual(quantum_hook.handle(root, stop, now, log), {})
                self.assertEqual(quantum_hook.handle(root, action, now, log)["hookSpecificOutput"]["permissionDecision"], "deny")
                self.assertEqual(quantum_hook.handle(root, {**action, "session_id": "cto"}, now, log), {})
                self.assertEqual(event(), "quiesce")
                self.assertIsNotNone(jump.dispatch_hold(root))
                import loop
                output = []
                with patch.object(bd, "budget", return_value=[]):
                    self.assertEqual(loop.ledger_main(root, ["start", "cto", "extra", "other", "PC-5"],
                                                      out=output.append), 1)
                self.assertIn("quantum recovery for PC-4 is quiesce", output[-1])
                ceo["state"] = "idle"
                self.assertEqual(event(), "quiesce")  # working child is in a different worktree
                self.assertEqual(event(sessions=[ceo, cto]), "quiesce")  # partial listing
                worker["state"] = "idle"
                bd.append_jsonl(root / loop.LEDGER, dict(op="start", role="swe", name="old-worker", id="swe"))
                self.assertEqual(event(), "quiesce")  # host idle does not release ownership
                self.assertEqual(loop.ledger_main(root, ["park", "old-worker"], out=lambda _: None), 0)
                with ThreadPoolExecutor(max_workers=2) as pool:
                    self.assertEqual(sorted(pool.map(lambda _: event(), range(2))), ["jump", "wait"])
                start = {"tool_name": "start_session", "session_id": "cto", "tool_input": {
                    "cwd": str(root), "prompt": jump.PROMPT}}
                self.assertFalse(jump.allow_start({**start, "session_id": "stranger"}, log, now.timestamp()))
                self.assertTrue(jump.allow_start(start, log, now.timestamp()))
                self.assertFalse(jump.allow_start(start, log, now.timestamp()))
                child = dict(sessionId="new", title="CEO", cwd=str(root), state="working")
                sessions.append(child)
                self.assertEqual(event(confirmation="new"), "unproven")
                child["nestedUnder"] = "cto"
                self.assertEqual(event(confirmation="new"), "started")
                self.assertIsNone(jump.dispatch_hold(root))
                self.assertEqual(quantum_hook.handle(root, action, now, log)["hookSpecificOutput"]["permissionDecision"], "deny")
                self.assertEqual(quantum_hook.handle(root, {**action, "session_id": "new"}, now, log), {})

            attempt = jump.read_jsonl(log)[-1]
            for n, (ticket, host, expected) in enumerate((("PC-5", "campus.invalid", "waiting"),
                    ("PC-4", "fixture.invalid", "waiting"), ("PC-4", "campus.invalid", "kept")), 1):
                receipt = root / "receipts" / ticket / "journey.md"
                receipt.parent.mkdir(parents=True, exist_ok=True)
                receipt.write_text(host)
                git("add", ".")
                git("commit", "-qm", f"{ticket}: test receipt")
                measure(f"2026-12-03T01:0{n}:00Z")
                self.assertEqual(recovery.verify(attempt, jump.when("2026-12-03T01:30:00Z"))[0], expected)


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
    FIXTURE = Path(__file__).resolve().parents[3] / ".harness/evals/cooking/fixtures/quantum-jump-scenarios.json"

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


class PushbackHealingTests(unittest.TestCase):
    def test_REF_34_pushback_emits_cooking_stub_and_repeat_escalates_to_breach(self):
        rows = [
            claude("user", "no, that is wrong: the receipt names the sha"),
            claude("assistant", "ok"),
            claude("user", "wrong again: the receipt must name the sha"),
        ]
        with tempfile.TemporaryDirectory() as d:
            hist = Path(d, "history.jsonl")
            t1, t2 = Path(d, "sess-1.jsonl"), Path(d, "sess-2.jsonl")
            payload = "\n".join(json.dumps(r) for r in rows)
            t1.write_text(payload)
            t2.write_text(payload)
            first = watch.report("claude-code", t1, history=hist)
            self.assertTrue(any("stub (pushback turn 2): INCIDENTS.md" in l and "draft/learnings.md" in l for l in first), first)
            self.assertFalse(any("🔴 breach " in l for l in first), first)
            second = watch.report("claude-code", t2, history=hist)
            self.assertTrue(any("🔴 breach turn 2 [pushback]: repeat of pushback (first seen in sess-1)" in l for l in second), second)

    def test_REF_34_railgate_refuses_patronizing_brief_and_allows_quoted_reports(self):
        err = io.StringIO()
        code = railgate.brief({"tool_input": {"recap": "Great question! There was just a minor hiccup.", "ask": ""}}, err=err)
        self.assertEqual(code, 2)
        self.assertIn("patronizing phrasing", err.getvalue())
        quoted = io.StringIO()
        ok_code = railgate.brief({"tool_input": {"recap": 'The audit flagged a quoted "great question" in the log.', "ask": ""}}, err=quoted)
        self.assertEqual(ok_code, 0, quoted.getvalue())
        owner, assistant = watch.turns([claude("user", "report"), claude("assistant", 'The fact report quoted "great question" and `minor issue`.')], "claude-code")
        self.assertEqual(watch.findings(owner, assistant), [])

    def test_REF_35_dementia_gate_five_pillars_hold(self):
        import dementia_gate
        repo = Path(__file__).resolve().parents[3]
        # 1. Per-vendor harness audit passes on this aligned repo and fails when a rule file is missing
        for agent in ("claude-code", "codex", "antigravity"):
            self.assertTrue(dementia_gate.audit_harness(repo, agent).ok, agent)
        with tempfile.TemporaryDirectory() as d:
            bad = dementia_gate.audit_harness(d, "claude-code")
            self.assertFalse(bad.ok)
            self.assertTrue(bad.cure.startswith("quantum clean:"))
        # 2. Tank thresholds are 85, 89, 95 and 15-min CEO report cadence + minimize-reader-load hold
        self.assertEqual(dementia_gate.TANK_THRESHOLDS, (79, 89, 95))
        self.assertTrue(dementia_gate.ceo_report_status(1000, now=1800, open_tickets=2).ok)
        self.assertFalse(dementia_gate.ceo_report_status(1000, now=1900, open_tickets=2).ok)
        good_brief = "- ✅ **REF-35:** dementia_gate.py green\n- 📉 **Burndown:** 1/1 live; tank 5h 40%, week 50%"
        self.assertTrue(dementia_gate.check_reader_load(good_brief).ok)
        bad_brief = "Sure thing! Great question!\n- ✅ **REF-35:** done\n  - nested layer"
        self.assertFalse(dementia_gate.check_reader_load(bad_brief).ok)
        # 3 & 4. Never block on human unless board: or summon:
        self.assertTrue(dementia_gate.check_human_block("").ok)
        self.assertTrue(dementia_gate.check_human_block("board: choose v2 scope vs budget").ok)
        self.assertTrue(dementia_gate.check_human_block("summon: plug in the hardware key").ok)
        self.assertFalse(dementia_gate.check_human_block("Should I run the tests?").ok)
        self.assertFalse(dementia_gate.check_human_block("Can you check this log for me?").ok)
        # 5. Aligned LAB slang preserved
        self.assertEqual(dementia_gate.SLANG, ("cooking", "align", "consult", "food quality", "coach"))

    def test_REF_36_blast_radius_pits_pushback_and_atomic_tankgate(self):
        import os
        import threading
        import dementia_gate
        import pits
        import tankgate
        usage_assistant = {
            "type": "assistant",
            "message": {
                "id": "msg-1",
                "role": "assistant",
                "content": [{"type": "text", "text": "BR-1 on it"}],
                "usage": {"input_tokens": 1200, "output_tokens": 80},
            },
        }
        rows_1 = [
            claude("user", "shot ROADMAP.md BR-1\nno, that is wrong: the receipt names the sha"),
            usage_assistant,
            claude("user", "wrong again: the receipt must name the sha"),
        ]
        rows_2 = [dict(rows_1[0]), {**usage_assistant, "message": {**usage_assistant["message"], "id": "msg-2"}}, dict(rows_1[2])]
        with tempfile.TemporaryDirectory() as d:
            subprocess_cwd = os.getcwd()
            try:
                os.chdir(d)
                os.system("git init -q -b main")
                s1, s2 = Path(d, "sess-alpha.jsonl"), Path(d, "sess-beta.jsonl")
                s1.write_text("\n".join(json.dumps(r) for r in rows_1))
                s2.write_text("\n".join(json.dumps(r) for r in rows_2))
                out1 = []
                # Fact 1: first-session pushback logs stub + JSONL row with exit 0 (no false failure on existing callers)
                self.assertEqual(pits.main([str(s1)], out=out1.append), 0, out1)
                self.assertTrue(any("pits: stub (pushback" in l for l in out1), out1)
                ledger = Path(d, ".harness/pushback")  # a folder: one file per session
                self.assertEqual(len(watch.history_rows(ledger)), 1)
                # Idempotent rerun on same session: still 1 ledger row and still exit 0
                out_idem = []
                self.assertEqual(pits.main([str(s1)], out=out_idem.append), 0, out_idem)
                self.assertEqual(len(watch.history_rows(ledger)), 1)
                # Second session repeating the mistake escalates to FAIL (exit 1)
                out2 = []
                self.assertEqual(pits.main([str(s2)], out=out2.append), 1, out2)
                self.assertTrue(any("FAIL: pits: repeat breach [pushback]" in l for l in out2), out2)
            finally:
                os.chdir(subprocess_cwd)
            # Fact 2: concurrent tankgate.record + tankgate.gate never observe a truncated 0-byte tank.json
            old_file, old_alerts = tankgate.FILE, tankgate.ALERTS
            try:
                tankgate.FILE, tankgate.ALERTS = Path(d, "tank.json"), Path(d, "alerts.log")
                payload = lambda pct: {"tool_response": json.dumps({"plan": {"status": "ok", "plan": "Pro", "windows": [
                    {"label": "5-hour limit", "percentUsed": pct}, {"label": "Weekly · all models", "percentUsed": 50}]}})}
                tankgate.record(payload(85), now=1000, err=io.StringIO())
                errors = []
                def writer():
                    for i in range(60):
                        tankgate.record(payload(85 + (i % 3)), now=1001 + i, err=io.StringIO())
                def reader():
                    for _ in range(60):
                        code = tankgate.gate({}, now=1010, err=io.StringIO())
                        if code != 0:
                            errors.append(code)
                threads = [threading.Thread(target=writer), threading.Thread(target=reader), threading.Thread(target=reader)]
                for t in threads:
                    t.start()
                for t in threads:
                    t.join()
                self.assertEqual(errors, [])
                self.assertEqual([p.name for p in Path(d).iterdir() if ".tmp." in p.name], [])
            finally:
                tankgate.FILE, tankgate.ALERTS = old_file, old_alerts
            # Fact 3: closed board:/summon: topics + RAILS-35 plain choice compatibility + foreign autoMode warning
            self.assertFalse(dementia_gate.check_human_block("board:bikeshed: pick a font").ok)
            self.assertEqual(railgate.brief({"tool_input": {"recap": "ok", "ask": "board:bikeshed: pick a font"}}, err=io.StringIO()), 2)
            self.assertEqual(railgate.brief({"tool_input": {"recap": "ok", "ask": "board:scope: cut V2 telemetry?"}}, err=io.StringIO()), 0)
            self.assertEqual(railgate.brief({"tool_input": {"recap": "ok", "ask": "¿Qué título prefieres?"}}, err=io.StringIO()), 0)
            fake_settings = Path(d, "user-settings.json")
            fake_settings.write_text(json.dumps({"autoMode": {"environment": ["**Trusted repo**: /Users/other/cool-brew (private)"]}}))
            repo = Path(__file__).resolve().parents[3]
            res = dementia_gate.audit_harness(repo, "claude-code", user_settings=fake_settings)
            self.assertTrue(res.ok)
            self.assertEqual(len(res.warnings), 1)
            self.assertIn("settings.local.json", res.warnings[0])

    def test_runbook_html_rides_with_the_runbook_edit_that_rebuilt_it(self):
        import versiongate
        self.assertEqual(
            versiongate.check_commit_msg("refactor(suite): tighten the babysitter dementia gate [dev.runbook]\n",
                                         ["skills/suite/babysitting/babysitter.md", ".harness/runbooks.html"]), [])
        self.assertTrue(versiongate.check_commit_msg("refactor(suite): tighten the babysitter dementia gate [dev.runbook]\n",
                                                     ["skills/suite/babysitting/babysitter.md", "skills/fix/scripts/pits.py"]))

    def test_REF_37_versiongate_blocks_agentic_versioning_slop(self):
        import versiongate
        # Branch naming: main, dev, slop, and <type>/<slug> pass; rogue agent and slop-* branches fail
        for ok_branch in ("main", "dev", "slop", "feat/darwin-domains", "fix/tank-atomic", "dev.runbook", "dev.skill/ora", "dev.skill/kit"):
            self.assertIsNone(versiongate.check_branch(ok_branch), ok_branch)
        for bad_branch in ("", "HEAD", "lab-v2", "slop-behavioral", "codex/rails-23-pits", "claude/design-1a3", "wip-test", "dev.other", "dev.skill/", "dev.skill/Ora"):
            self.assertIsNotNone(versiongate.check_branch(bad_branch), bad_branch)
        # Commit messages + suffix & staged-path alignment across all 4 canonical channels
        self.assertEqual(
            versiongate.check_commit_msg(
                "docs(suite): document suite skill exploration notes [dev.docs]\n",
                ["README.md", "SPEC.md", "skills/kit/FRAGMENTS.md", "skills/suite/determdinistic/recipys.md"],
            ),
            [],
        )
        self.assertEqual(
            versiongate.check_commit_msg("feat(kit): add check-only darwin domain manifest [dev.skill]\n", ["skills/kit/SKILL.md", "skills/kit/domains/darwin.toml"]),
            [],
        )
        self.assertEqual(
            versiongate.check_commit_msg("refactor(suite): tighten persona boundary in babysitter [dev.runbook]\n", ["skills/suite/babysitting/babysitter.md", "AGENTS.md", ".harness/evals/cooking/2026-12-03.md"]),
            [],
        )
        self.assertEqual(
            versiongate.check_commit_msg("feat(fix): gate agent commits by domain suffix [dev.performance]\n", ["skills/fix/scripts/versiongate.py", "skills/fix/scripts/watch_test.py", "draft/contracts.md"]),
            [],
        )
        self.assertEqual(versiongate.check_commit_msg("archive: snapshot past versions into slop\n"), [])
        # Missing suffix, unknown suffix, mixed-concern staged files, or WIP slop all fail
        for slop_msg in (
            "feat(fix): align dementia gate without suffix",
            "feat(fix): align dementia gate [dev.unknown]",
            "WIP: preserve Codex pits prototype [dev.performance]",
            "LAB: the campus runs its own jump [dev.runbook]",
            "fix: short [dev.performance]",
            "feat: trailing period. [dev.performance]",
        ):
            self.assertTrue(versiongate.check_commit_msg(slop_msg), slop_msg)
        # Staged file mismatch (e.g., editing skills/fix/ inside a [dev.docs] commit) is rejected
        mismatch = versiongate.check_commit_msg(
            "docs(spec): sneak gate code into docs commit [dev.docs]\n",
            ["SPEC.md", "skills/fix/scripts/versiongate.py"],
        )
        self.assertTrue(any("mismatch `[dev.docs]`" in p for p in mismatch), mismatch)
        # Vendor sources, shared distribution code, tests and rail evidence can ship together.
        vendor_files = ["vendors/openai.md", "skills/kit/specs/vendors/google.md",
                        "skills/kit/bigbang/vendors.toml", "skills/kit/bigbang/shots.py",
                        "skills/kit/bigbang/modules_test.py", "draft/contracts.md",
                        ".harness/evals/cooking/vendor.md"]
        self.assertEqual(versiongate.check_commit_msg(
            "feat(vendor): align model distribution with specifications [dev.vendor]", vendor_files), [])
        for path in vendor_files[:3]:
            self.assertTrue(versiongate.check_commit_msg(
                "docs(vendor): align model specifications [dev.docs]", [path]), path)
        self.assertTrue(versiongate.check_commit_msg(
            "feat(vendor): align model distribution rules [dev.vendor]", ["skills/build/SKILL.md"]))
        # Tags: monotonic semver and the 4 canonical dev.<channel> suffixes pass; regressions and random channels fail
        existing = ("v1.0.0", "v1.2.0", "v0.8.0")
        for ok_tag in ("dev.docs", "dev.skill", "dev.runbook", "dev.performance", "dev.performance.1", "dev.vendor", "dev.vendor.1", "v1.2.1", "v2.0.0"):
            self.assertIsNone(versiongate.check_tag(ok_tag, existing), ok_tag)
        for bad_tag in ("v0.0.4", "v1.2.0", "dev.random", "random-tag"):
            self.assertIsNotNone(versiongate.check_tag(bad_tag, existing), bad_tag)

    def test_REF_38_rsi_closed_loop_reward_proposals_and_expiry_gate(self):
        from datetime import date
        import rsi
        # 1. Exact SPEC.md lexicographic Reward ordering
        base = rsi.Reward(goliath_burn=10.0, waste=40.0)
        self.assertEqual(rsi.evaluate_episode(base, rsi.Reward(8.0, 50.0)), "keep")      # lower burn wins
        self.assertEqual(rsi.evaluate_episode(base, rsi.Reward(10.0, 35.0)), "keep")     # equal burn, lower waste wins
        self.assertEqual(rsi.evaluate_episode(base, rsi.Reward(10.0, 40.0)), "revert")   # no kaizen
        self.assertEqual(rsi.evaluate_episode(base, rsi.Reward(5.0, 10.0, breach="owner as hands")), "revert")  # breach zeroes reward
        self.assertEqual(rsi.evaluate_episode(rsi.Reward(5.0, 10.0, breach="false green"), base), "keep")
        # 2. Automatic weight promotion from .harness/pushback.jsonl -> draft/learnings.md (atomic & idempotent)
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / ".harness").mkdir()
            (root / "draft").mkdir()
            (root / ".harness/evals/cooking").mkdir(parents=True)
            learnings = root / "draft/learnings.md"
            learnings.write_text("# Learnings\n\n```csv\nid,rule,pattern,detector,enforcement,incident,status\nL-1,closing-ask,x,y,z,i,enforced\n```\n")
            ledger = root / ".harness/pushback.jsonl"
            ledger.write_text(
                json.dumps({"session": "s1", "rules": ["sabotage:closing-ask", "patronizing:explain-back"]}) + "\n"
                + json.dumps({"session": "s2", "rules": ["sabotage:closing-ask", "patronizing:explain-back"]}) + "\n"
            )
            rep = rsi.audit(root, today=date(2026, 12, 3))
            self.assertEqual(rep.decision, "heal")
            self.assertEqual([p.rule for p in rep.proposals], ["explain-back"])  # closing-ask already in learnings.md
            self.assertEqual(rep.proposals[0].learning_id, "L-2")
            self.assertEqual(rsi.apply_proposals(learnings, rep.proposals), 1)
            self.assertEqual(rsi.apply_proposals(learnings, rep.proposals), 0)  # idempotent on rerun
            self.assertEqual(rsi.audit(root, today=date(2026, 12, 3)).decision, "clean")
            # 3. Expired provisional cooking record triggers `revert`
            (root / ".harness/evals/cooking/2026-12-01-old.md").write_text(
                "Baseline: a\nChange: b\nWaste: 40 -> 40\nGoliath burn: inf -> inf\nBreach: none\nVerdict: provisional\nExpires: 2026-12-02\n"
            )
            exp = rsi.audit(root, today=date(2026, 12, 3))
            self.assertEqual(exp.decision, "revert")
            self.assertEqual(len(exp.expired), 1)

    def test_REF_10_guardrail_test_command_lists_existing_suites(self):
        import tomllib
        repo = Path(__file__).resolve().parents[3]
        rail = tomllib.loads((repo / "guardrail.toml").read_text())
        self.assertEqual(rail["test"], rail["evidence"]["REF-10"])
        listed = [tok for tok in rail["test"].split() if tok.endswith("_test.py")]
        self.assertGreaterEqual(len(listed), 8)
        for rel in listed:
            self.assertTrue((repo / rel).is_file(), rel)

    def test_REF_15_cold_session_runs_lap_gate_with_zero_repeated_questions(self):
        import importlib.util
        import re
        import contracts
        repo = Path(__file__).resolve().parents[3]
        spec = importlib.util.spec_from_file_location("fix_pits", repo / "skills/fix/scripts/pits.py")
        fix_pits = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(fix_pits)
        cold_records = sorted((repo / ".harness/evals/cold").glob("*.md"))
        self.assertTrue(any(re.search(r"^verdict:\s*pass\b", p.read_text(), re.M | re.I) for p in cold_records))
        rows = [
            claude("user", "shot TODO.md\nWork REF-15: reuse domains.external.md before building."),
            {"type": "assistant", "message": {"id": "m1", "role": "assistant",
             "content": [{"type": "text", "text": "REF-15: checked draft/domains.external.md, proceeding autonomously."}],
             "usage": {"input_tokens": 2000, "output_tokens": 120}}},
            {"type": "assistant", "message": {"id": "m2", "role": "assistant",
             "content": [{"type": "text", "text": "REF-15: green test and committed receipt."}],
             "usage": {"input_tokens": 2400, "output_tokens": 140}}},
        ]
        with tempfile.TemporaryDirectory() as d:
            t = Path(d, "cold.jsonl")
            t.write_text("\n".join(json.dumps(r) for r in rows))
            m = fix_pits.measure(t, end_ids=re.compile(r"\bREF-15\b"))
            self.assertEqual(m["derail"], 0.0)
            self.assertEqual(m["repeated"], [])
            self.assertEqual(contracts.breaches(m), [])

    def test_REF_21_guardrail_lists_all_fix_tests_and_fails_uncovered_gate_scripts(self):
        import dementia_gate
        repo = Path(__file__).resolve().parents[3]
        res = dementia_gate.guardrail_coverage(repo)
        self.assertTrue(res.ok, res.issues)
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "skills/fix/scripts").mkdir(parents=True)
            (root / "skills/fix/scripts/pits_test.py").write_text("import pits\n")
            (root / "skills/fix/scripts/pits.py").write_text("# ok\n")
            for name in ("delivery.py", "railgate.py", "cooking.py"):
                (root / "skills/fix/scripts" / name).write_text("# uncovered\n")
            (root / "guardrail.toml").write_text(
                'test = "python3 -m unittest"\n[burndown]\nselect = "python3 -m unittest"\n[evidence]\nREF-10 = "python3 -m unittest"\n'
            )
            bad = dementia_gate.guardrail_coverage(root)
            self.assertFalse(bad.ok)
            joined = "\n".join(bad.issues)
            for name in ("pits_test.py", "delivery.py", "railgate.py", "cooking.py"):
                self.assertIn(name, joined)


if __name__ == "__main__":
    unittest.main()
