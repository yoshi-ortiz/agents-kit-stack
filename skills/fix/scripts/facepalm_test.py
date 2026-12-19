import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import facepalm  # noqa: E402
import register_hooks  # noqa: E402
import rsi  # noqa: E402


class Facepalm(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        register_hooks.write(self.root)  # a rule is a registered gate

    def test_FACE_1_each_session_writes_its_own_file_and_one_line_per_facepalm(self):
        facepalm.log(self.root, "s1", "asked on a decided step", "echo-request")
        facepalm.log(self.root, "s1", "asked again", "echo-request")
        facepalm.log(self.root, "s2", "praised the owner", "ask-after-order")
        files = sorted(p.name for p in (self.root / ".harness/facepalms").iterdir())
        self.assertEqual(files, ["s1.jsonl", "s2.jsonl"])
        self.assertEqual(len((self.root / ".harness/facepalms/s1.jsonl").read_text().splitlines()), 2)

    def test_FACE_2_count_merges_on_read_and_the_same_rule_twice_is_a_breach(self):
        facepalm.log(self.root, "s1", "a", "echo-request")
        facepalm.log(self.root, "s2", "b", "echo-request")
        facepalm.log(self.root, "s2", "c", "ask-after-order")
        out = facepalm.count(self.root)
        self.assertEqual((out["total"], out["by_rule"], out["breaches"]), (3, {"echo-request": 2, "ask-after-order": 1}, ["echo-request"]))

    def test_FACE_3_a_facepalm_with_no_rule_or_an_unknown_rule_opens_a_ticket_to_write_one(self):
        facepalm.log(self.root, "s1", "new mistake", "none")
        facepalm.log(self.root, "s1", "old mistake", "L-9")
        out = facepalm.count(self.root)
        self.assertEqual(sorted(w["what"] for w in out["unruled"]), ["new mistake", "old mistake"])

    def test_FACE_4_a_verdict_needs_enough_facepalms_each_with_a_rule_and_none_repeated(self):
        self.assertEqual(facepalm.verdict(facepalm.count(self.root))[0], "unproven")  # none yet
        for i in range(10):
            facepalm.log(self.root, f"s{i}", f"m{i}", "echo-request" if i < 5 else "ask-after-order")
        self.assertEqual(facepalm.verdict(facepalm.count(self.root))[0], "repeating")  # ten, but a rule broke again
        ten = {f"g{n}" for n in range(1, 11)}
        other = Path(tempfile.mkdtemp())
        with mock.patch.object(facepalm, "rules", lambda root: ten):
            for i in range(10):
                facepalm.log(other, f"s{i}", f"m{i}", f"g{i + 1}")
            self.assertEqual(facepalm.verdict(facepalm.count(other))[0], "learned")
            facepalm.log(other, "s99", "again", "g3")
            self.assertEqual(facepalm.verdict(facepalm.count(other))[0], "repeating")

    def test_FACE_5_a_written_rule_alone_is_not_learned(self):
        (self.root / "draft").mkdir()
        (self.root / "draft/learnings.md").write_text("```csv\nid,rule\nL-8,direct-board-edit\n```\n")
        facepalm.log(self.root, "s1", "edited live", "L-8")
        self.assertEqual(len(facepalm.count(self.root)["unruled"]), 1)

    def test_FACE_13_a_learning_id_counts_through_the_registered_gate_that_enforces_it(self):
        facepalm.log(self.root, "s1", "asked again", "L-1")
        facepalm.log(self.root, "s2", "re-asked a grant", "L-13")
        c = facepalm.count(self.root)
        self.assertEqual((c["unruled"], c["by_rule"]), ([], {"ask-after-order": 1, "no-reask-grant": 1}))

    def test_FACE_6_the_owner_typing_facepalm_logs_it_at_once_and_a_pasted_mention_does_not(self):
        typed = {"session_id": "s1", "prompt": "FACEPALM these goldfish belong on campus and to the CTO!"}
        self.assertIn("gate", facepalm.hook(self.root, typed))
        facepalm.hook(self.root, typed)
        self.assertEqual(facepalm.hook(self.root, {"session_id": "s2", "prompt": '<pasted_content id="1">facepalm.py</pasted_content> fix it'}), "")
        self.assertEqual([r["session"] for r in facepalm.rows(self.root)], ["s1"])

    def test_FACE_9_transcript_19d1f963_the_word_facepalm_inside_an_order_is_not_a_facepalm(self):
        order = "make it disregard chaos for curation only and facepalm reading.\n\ncommit this as the v0.9 starting point"
        self.assertEqual(facepalm.hook(self.root, {"session_id": "s1", "prompt": order}), "")
        self.assertEqual(facepalm.rows(self.root), [])

    def test_FACE_11_a_peer_or_task_message_is_not_the_owners_words(self):
        for tag in ("cross-session-message", "agent-message", "task-notification"):
            relayed = f'Another session sent:\n<{tag} from="x" from-name="FACEPALM fix">\nFACEPALM the log\n</{tag}>'
            self.assertEqual(facepalm.hook(self.root, {"session_id": "s1", "prompt": relayed, "stopped": True}), "", tag)

    def test_FACE_12_a_skill_command_with_pasted_text_naming_facepalm_is_not_a_facepalm(self):
        for prompt in ("/ponytail full\n\nspec\n\ncuando escribo FACEPALM se anota", "> quoted\n\n/pstack:reframe own it\n\nlo que escribo FACEPALM"):
            self.assertEqual(facepalm.hook(self.root, {"session_id": "s1", "prompt": prompt}), "", prompt)

    def test_FACE_14_transcript_13aa8205_a_compound_like_facepalm_only_in_a_report_is_not_a_facepalm(self):
        d = Path(tempfile.mkdtemp())
        self.assertEqual("", facepalm.hook(d, {"session_id": "s1", "prompt": "agy found fails: replace passive FACEPALM-only labels"}))

    def test_FACE_10_a_scan_reads_a_campus_transcript_for_facepalms_and_interrupts(self):
        d = self.root / "projects"
        d.mkdir()
        user = lambda text, ts: json.dumps({"type": "user", "timestamp": ts, "message": {"content": text}})
        (d / "c1.jsonl").write_text("\n".join([user("FACEPALM goldfish on campus", "2026-12-10T10:00:00Z"), user("[Request interrupted by user]", "2026-12-11T10:00:00Z"),
                                               user("no, the other repo", "2026-12-11T10:01:00Z"), user("read the facepalm file", "2026-12-12T10:00:00Z")]))
        self.assertEqual(facepalm.main(["scan", str(d)], root=self.root), 0)
        facepalm.main(["scan", str(d)], root=self.root)
        self.assertEqual([(r["ts"], r["session"]) for r in facepalm.rows(self.root)], [("2026-12-10", "c1"), ("2026-12-11", "c1")])

    def test_FACE_7_an_interrupt_is_logged_with_the_words_that_follow(self):
        t = self.root / "t.jsonl"
        t.write_text(json.dumps({"type": "user", "message": {"content": [{"type": "text", "text": "[Request interrupted by user for tool use]"}]}}) + "\n")
        facepalm.hook(self.root, {"session_id": "s1", "prompt": "no, the other repo", "transcript_path": str(t)})
        self.assertIn("interrupted", facepalm.rows(self.root)[0]["what"])

    def test_FACE_8_the_stop_is_held_once_until_the_facepalm_has_a_gate(self):
        facepalm.log(self.root, "s1", "asked again")
        self.assertIn("gate", facepalm.stop(self.root, {"session_id": "s1"}))
        self.assertEqual(facepalm.stop(self.root, {"session_id": "s1"}), "")
        self.assertEqual(facepalm.main(["learn", "s1", "L-1"], root=self.root), 1)
        self.assertEqual(facepalm.main(["learn", "s1", "ask-after-order"], root=self.root), 0)
        self.assertEqual(facepalm.count(self.root)["unruled"], [])

    def test_LOGIC_8_incidents_parses_dated_entries(self):
        (self.root / "INCIDENTS.md").write_text(
            "# Value Breach Incidents\n\n"
            "## 2026-12-11: Duplicate mini app\n\n"
            "| # | Symptom | Root cause | Repair | Status |\n"
            "| --- | --- | --- | --- | --- |\n"
            "| 1 | Built second app | Bad handoff | Fixed AGENTS.md | owed |\n"
            "| 2 | Missed rule | No read | Quote rule | fixed |\n"
        )
        got = facepalm.incidents(self.root)
        self.assertEqual(len(got), 2)
        self.assertEqual((got[0]["date"], got[0]["title"], got[0]["status"]), ("2026-12-11", "Duplicate mini app", "owed"))
        self.assertEqual((got[1]["symptom"], got[1]["root_cause"], got[1]["repair"]), ("Missed rule", "No read", "Quote rule"))

    def test_LOGIC_0_hallucinations_parses_log_entries(self):
        (self.root / "HALLUCINATIONS.md").write_text(
            "# Hallucinations\n\n"
            "| Claim about | Owner |\n| --- | --- |\n| ticket state | `bigbang` |\n\n"
            "## Log\n\n"
            "| Date | Claim | Truth and source | Rail that now checks it |\n"
            "| --- | --- | --- | --- |\n"
            "| 2026-11-28 | `bigbang` is on PATH | python3 packages.py | runbooks |\n"
            "| 2026-11-27 | `MVP-0a` matches `MVP-[0-9]+` | fails burndown | babysitter |\n"
        )
        got = facepalm.hallucinations(self.root)
        self.assertEqual(len(got), 2)
        self.assertEqual((got[0]["date"], got[0]["claim"], got[0]["rail"]), ("2026-11-28", "`bigbang` is on PATH", "runbooks"))
        self.assertEqual(got[1]["truth_source"], "fails burndown")

    def test_LOGIC_10_obsolete_context_flags_unread_uncited_links(self):
        (self.root / "AGENTS.md").write_text(
            "- [read](spec/read.md)\n"
            "- [cited](spec/cited.md)\n"
            "- [stale](spec/stale.md)\n"
            "- [stale dup](spec/stale.md)\n"
            "- [ext](https://example.com/a.md)\n"
        )
        got = rsi.obsolete_context(self.root, read_files=["spec/read.md"], cited_files=["spec/cited.md"])
        self.assertEqual(got, ["spec/stale.md"])


if __name__ == "__main__":
    unittest.main()
