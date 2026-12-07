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
            self.assertTrue(any("stub (pushback turn 2): INCIDENTS.md" in l and "context/learnings.md" in l for l in first), first)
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
        self.assertEqual(dementia_gate.TANK_THRESHOLDS, (85, 89, 95))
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
                ledger = Path(d, ".bigbang/pushback.jsonl")
                self.assertEqual(len(ledger.read_text().splitlines()), 1)
                # Idempotent rerun on same session: still 1 ledger row and still exit 0
                out_idem = []
                self.assertEqual(pits.main([str(s1)], out=out_idem.append), 0, out_idem)
                self.assertEqual(len(ledger.read_text().splitlines()), 1)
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
            versiongate.check_commit_msg("refactor(suite): tighten persona boundary in babysitter [dev.runbook]\n", ["skills/suite/babysitter.md", "AGENTS.md", "rail/evals/cooking/2026-12-03.md"]),
            [],
        )
        self.assertEqual(
            versiongate.check_commit_msg("feat(fix): gate agent commits by domain suffix [dev.performance]\n", ["skills/fix/scripts/versiongate.py", "skills/fix/scripts/watch_test.py", "context/contracts.md"]),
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
        # Tags: monotonic semver and the 4 canonical dev.<channel> suffixes pass; regressions and random channels fail
        existing = ("v1.0.0", "v1.2.0", "v0.8.0")
        for ok_tag in ("dev.docs", "dev.skill", "dev.runbook", "dev.performance", "dev.performance.1", "v1.2.1", "v2.0.0"):
            self.assertIsNone(versiongate.check_tag(ok_tag, existing), ok_tag)
        for bad_tag in ("v0.0.4", "v1.2.0", "dev.random", "random-tag"):
            self.assertIsNotNone(versiongate.check_tag(bad_tag, existing), bad_tag)


if __name__ == "__main__":
    unittest.main()
    def test_runbook_html_rides_with_the_runbook_edit_that_rebuilt_it(self):
        import versiongate
        self.assertEqual(
            versiongate.check_commit_msg("refactor(suite): tighten the babysitter dementia gate [dev.runbook]\n",
                                         ["skills/suite/babysitter.md", "rail/runbooks.html"]), [])
        self.assertTrue(versiongate.check_commit_msg("refactor(suite): tighten the babysitter dementia gate [dev.runbook]\n",
                                                     ["skills/suite/babysitter.md", "skills/fix/scripts/pits.py"]))

