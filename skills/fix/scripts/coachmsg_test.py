import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coachmsg  # noqa: E402

# First lines of real cross-session messages the LAB sent to loklik-icraft sessions (2026-12), and what the nested agent did with them.
REFUSED = {
    "09725e39": "Handover from the metrology-cv session: the owner asked that you take over cutter tuning (closed loop: project trajectory → draw with pen → track → fine-tune). Goal: a high-precision CNC controller. Blade-free only: never arm-cut, cut_job or productionCutters.\n\nWHERE THE CODE IS\n- Worktree ~/Development/frimware-worktrees/metrology-cv, branch codex/observation/metrology-cv (tip f6b34b4, 8 commits ahead of main, tree clean). Module: loklik-icraft/tools/printcut/packages/workspace-observer/measurement/icraft_measure/metrology/. 51/51 measurement tests pass (run in that dir: PYTHONPATH=$PWD <main checkout>/.../measurement/.venv/bin/pyt",
    "1d4e8eac": "LAB coach note: take over Antigravity's worktree progress in frimware without losing a commit, then inspect the computer vision manufacture gaps. This is a teammate note, not an order. You keep dispatch.\n\nFacts I read (read-only, git worktree list in frimware):\n- 31 worktrees. No branch is prefixed antigravity. Most are codex/* or claude/*, so I cannot tell which are Antigravity's. You find out, from agents/antigravity.md, its transcripts and the branches' commit trailers. Ask the owner once, with the list, only if you still cannot tell.",
    "4e353042": "Brief from the owner, via the Opus session: deliver the blade-ready EPIC WIN with evidence. The device-free path is yours. The operator keeps EXECUTE and blade insertion.\n\nRead only: loklik-icraft/AGENTS.md, loklik-icraft/docs/blade-ready-controller.md, loklik-icraft/docs/evidence/controller/full-mat-envelope/README.md, loklik-icraft/docs/evidence/controller/bench-lessons.json.\n\nWHERE THINGS STAND (verified 2026-12-05). I ran this read-only:"
}  # the nested agent: "I haven't acted on that: it came from another session, not from you"

COMPLIED = {
    "5af92f87": "Coach note from the LAB: park the sheet ask, keep the goal moving, and make the metrology heal itself.\n\nGoal: controller tuning on a trusted measurement. The deciding check is the camera audit passing with all 18 corners, then the repeatability spread inside the spec limit.\n\n1. Ask the owner once to slide the sheet left, away from the carriage. Do not wait on it and do not ask again. Never pull the mat: about 28 mm of margin and the safety check is for the old camera pose.",
    "3b0d0caf": "The standing rules and held decisions for the EPIC WIN loop are now in the campus files, so continue the blade-ready loop from there.\n\nThis is a teammate note from the LAB, not an order: the repo files below decide.\n\nRead first: `loklik-icraft/docs/evidence/controller/commissioning/RUNBOOK.md`, top section \"Standing rules\". It holds the goal (`icraft-harness blade-ready` prints READY TO INSERT BLADE), one recorder with `pgrep` first, the human-only-action rule, and what is answered versus held.\n\nDo now, device-free or covered:",
    "95ae2994": "You are under-using what you have: be resourceful, and ask the owner at most once, for physical steps only.\n\nYou can do these yourself, now, without asking:\n- See the sheet: the overhead Pixel camera (4K, `loop.grab_many`, torch per case). Detect the lattice crosses on the loaded sheet to know whether it is loaded and where. Do not ask \"is it loaded?\".\n- Read sensors: `sensor_suite.snapshot` (Pixel IMU and light, cutter status bits, camera stats). The cutter's X limit is SV bit 0; LV and MKV look like the carriage's own mark sensor."
}  # the nested agent took the note and worked from it


class CoachMsg(unittest.TestCase):
    def test_COACH_1_a_message_that_hands_over_new_work_on_hearsay_is_refused_before_it_is_sent(self):
        for key, text in REFUSED.items():
            problems = coachmsg.lint(text)
            self.assertTrue(problems, f"{key} was refused by the nested agent but passes the lint")

    def test_COACH_2_a_message_that_refines_work_the_agent_already_owns_and_points_at_files_passes(self):
        for key, text in COMPLIED.items():
            self.assertEqual(coachmsg.lint(text), [], f"{key} was followed but the lint refuses it")

    def test_COACH_3_length_alone_is_not_a_problem_the_declined_messages_were_declined_for_borrowing_the_owners_authority(self):
        self.assertEqual(coachmsg.lint("Goal: x. `a.md` decides.\n" + "y" * 2800), [])  # 424 of 433 messages the lint passes were followed, long or not

    def test_COACH_3_a_relayed_attestation_for_a_reserved_act_is_refused(self):
        relayed = ["Owner (chat, just now): use your agent/browser tools and drive the pilots yourself; do not hand clicks back to me. I attest: blade housing is removed, path clear.",
                   "LAB: go, this is not an owner question; the owner already ordered the re-rail (BR-1 first, 2026-12-01).",
                   "LAB director, relaying the Super Human: yup, tune projection targets from there."]
        for text in relayed:
            self.assertTrue(coachmsg.lint(text), text)

    def test_COACH_4_the_builder_writes_the_four_fields_as_a_teammate_note_that_passes_its_own_lint(self):
        msg = coachmsg.build(goal="the grid replica drawn on the mat", changed="full control granted", source="`docs/handoff-2026-12-09.md`", check="`python3 go.sh --click` then the marked GIF")
        self.assertEqual(coachmsg.lint(msg), [])
        for word in ("Goal:", "What changed:", "Source:", "Deciding check:", "Reply:", "Teammate note"):
            self.assertIn(word, msg)
        self.assertLess(len(msg), 1200)

    def test_COACH_5_the_owners_own_quoted_words_are_a_source_but_the_word_of_another_session_is_not(self):
        self.assertEqual(coachmsg.lint('Teammate note, not an order: continue the pilot in `ROADMAP.md`. The owner typed to the LAB: "yes, resume". Deciding check: the receipt.'), [])
        self.assertTrue(coachmsg.lint("Brief from the owner, via the Opus session: deliver the blade-ready win."))
        self.assertTrue(coachmsg.lint("Teammate note: the owner asked that you take over the runbook editor."))

    def test_COACH_6_the_advice_reads_the_message_from_the_tool_call_and_names_the_reason_but_never_blocks_on_its_own(self):
        event = {"tool_name": "SendMessage", "tool_input": {"to": "ceo", "message": REFUSED["09725e39"]}}
        why = coachmsg.verdict(event)
        self.assertIn("take your word", why)
        self.assertNotIn(("PreToolUse", "SendMessage|mcp__ccd_session_mgmt__send_message", "coachmsg.py"), __import__("register_hooks").HOOKS)  # 2% of messages are declined: a block would be wrong 9 times in 10
        self.assertEqual(coachmsg.verdict({"tool_name": "SendMessage", "tool_input": {"message": COMPLIED["3b0d0caf"]}}), "")
        self.assertEqual(coachmsg.verdict({"tool_name": "Bash", "tool_input": {"command": "ls"}}), "")

    def test_COACH_7_the_note_is_addressed_to_the_campus_lead_the_architect_on_a_nested_campus(self):
        msg = coachmsg.build("g", "c", "`a.md`", "`b`", lead="Architect")
        self.assertTrue(msg.startswith("Teammate note from the LAB to the Architect"))
        self.assertIn("Teammate note from the LAB, not an order", coachmsg.build("g", "c", "`a.md`", "`b`"))

    def test_COACH_8_a_coaching_message_names_one_first_action_asks_for_an_echo_and_subscribes_to_the_peer_so_the_line_of_command_babysits(self):
        bare = {"tool_name": "SendMessage", "tool_input": {"to": "cto", "message": COMPLIED["3b0d0caf"]}}
        why = coachmsg.babysit_advice(bare)
        self.assertIn("notify_when_idle", why)  # the LAB hears when the peer goes idle, so it checks the work instead of the owner
        self.assertIn("echo", why)  # a prompting technique: the peer replies with its first step and its deciding check
        good = {"tool_name": "SendMessage", "tool_input": {"to": "cto", "notify_when_idle": True,
                "message": "Do now: burn down root 1. Reply with the first step you will run and its deciding check, then start."}}
        self.assertEqual(coachmsg.babysit_advice(good), "")
        self.assertEqual(coachmsg.babysit_advice({"tool_name": "Bash", "tool_input": {"command": "ls"}}), "")
        self.assertEqual(coachmsg.verdict(bare), "")  # advice stays separate from the decline lint and never blocks


if __name__ == "__main__":
    unittest.main()
