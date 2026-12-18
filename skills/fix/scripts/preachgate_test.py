import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import preachgate  # noqa: E402

ROWS = [{"kind": "term", "name": "Hallucination", "scope": "observer", "observable": "none"},
        {"kind": "term", "name": "Campus", "observable": "none"},
        {"kind": "term", "name": "Waste", "observable": "metric"},
        {"kind": "fence", "name": "skills/x.md#1", "observable": "none"},
        {"kind": "term", "name": "Id", "observable": "none"}]


class PreachGate(unittest.TestCase):
    def test_PREACH_1_an_enforcement_claim_on_an_unobserved_behavior_is_found(self):
        found = preachgate.claims("Hallucination is gated at the tool boundary.", ROWS)
        self.assertEqual([n for n, _ in found], ["Hallucination"])

    def test_PREACH_1_an_observed_behavior_a_plain_mention_and_a_short_name_pass(self):
        for text in ("Waste is enforced by pits.py.", "The Hallucination row lists a false fact.", "Id is gated.", "A Campus is gated on ids.", "skills/x.md#1 is gated."):
            self.assertEqual(preachgate.claims(text, ROWS), [], text)

    def test_PREACH_1_code_and_quoted_text_are_not_claims(self):
        self.assertEqual(preachgate.claims("```\nHallucination is gated\n```\nSay `Hallucination is enforced`.", ROWS), [])

    def test_PREACH_3_a_hook_claim_is_a_preach_until_its_script_is_wired(self):
        text = "Dementia is gated and cooking is enforced."
        self.assertEqual(sorted(n for n, _ in preachgate.claims(text, [], wired=lambda s: False)), ["Cooking", "Dementia"])
        self.assertEqual(preachgate.claims(text, [], wired=lambda s: True), [])

    def test_PREACH_4_the_claim_needs_the_proof_level_its_verb_names(self):
        rows = [{"kind": "rule", "name": "Reuse", "observable": "audit"}]
        no = lambda s: False  # noqa: E731
        self.assertEqual(preachgate.claims("Reuse is detected by an audit.", rows, wired=no), [])  # observed is enough to say observed
        self.assertEqual([n for n, _ in preachgate.claims("Reuse is enforced.", rows, wired=no)], ["Reuse"])  # enforced needs a gate
        self.assertEqual([n for n, _ in preachgate.claims("Reuse is proven.", rows, wired=no)], ["Reuse"])  # proven needs a kept verdict
        self.assertEqual(preachgate.claims("Reuse is proven.", rows, wired=no, kept={"Reuse"}), [])

    def test_PREACH_5_a_negated_block_is_not_a_claim(self):
        rows = [{"kind": "rule", "name": "Reuse", "observable": "none"}]
        self.assertEqual(preachgate.claims("Reuse never blocks the jump.", rows, wired=lambda s: True), [])

    def test_PREACH_6_a_runbook_is_logic_only_when_every_gate_has_a_check(self):
        rows = [{"kind": "fence", "name": "skills/suite/a.md#1", "observable": "audit"},
                {"kind": "fence", "name": "skills/suite/b.md#1", "observable": "none"},
                {"kind": "fence", "name": "skills/suite/b.md#2", "observable": "audit"}]
        self.assertEqual(preachgate.runbooks(rows), {"skills/suite/a.md": (1, 1), "skills/suite/b.md": (1, 2)})
        self.assertEqual(preachgate.prose_runbooks(rows), ["skills/suite/b.md"])

    def test_PREACH_6_a_blocked_stop_counts_the_runbooks_still_in_prose_and_does_not_list_them(self):
        d = Path(tempfile.mkdtemp())
        (d / "guardrail.toml").write_text("")
        t = d / "t.jsonl"
        t.write_text(json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": "Hallucination is enforced."}]}}) + "\n")
        rows = ROWS + [{"kind": "fence", "name": "skills/suite/b.md#1", "observable": "none"}]
        reason = preachgate.verdict({"cwd": str(d), "transcript_path": str(t)}, rows)
        self.assertRegex(reason, r"\d+ runbook\(s\) still in prose")  # the same list every time costs tokens and changes nothing
        self.assertIn("preachgate.py runbooks", reason)
        self.assertNotIn("skills/suite/b.md", reason)

    def test_PREACH_2_the_stop_event_blocks_once_and_only_in_a_campus(self):
        d = Path(tempfile.mkdtemp())
        (d / "guardrail.toml").write_text("")
        t = d / "t.jsonl"
        t.write_text(json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": "Hallucination is enforced."}]}}) + "\n")
        ev = {"cwd": str(d), "transcript_path": str(t)}
        self.assertIn("Hallucination", preachgate.verdict(ev, ROWS))
        self.assertEqual(preachgate.verdict({**ev, "stop_hook_active": True}, ROWS), "")
        self.assertEqual(preachgate.verdict({**ev, "cwd": tempfile.mkdtemp()}, ROWS), "")


def turn(say, *tools, ask="do it"):
    rows = [{"type": "user", "message": {"content": ask}}]
    for name, arg in tools:
        key = "command" if name == "Bash" else "file_path"
        rows.append({"type": "assistant", "message": {"id": "m1", "usage": {"input_tokens": 10, "cache_read_input_tokens": 90, "output_tokens": 5},
                                                      "content": [{"type": "tool_use", "name": name, "input": {key: arg}}]}})
        rows.append({"type": "user", "message": {"content": [{"type": "tool_result", "content": "ok"}]}})
    rows.append({"type": "assistant", "message": {"id": "m2", "usage": {"input_tokens": 1, "output_tokens": 2}, "content": [{"type": "text", "text": say}]}})
    return rows


def write(rows):
    p = Path(tempfile.mkdtemp()) / "t.jsonl"
    p.write_text("".join(json.dumps(r) + "\n" for r in rows))
    return p


class DoneWithoutProof(unittest.TestCase):
    """POKA: a claim of done needs something run after the last change. Logged, never blocked."""

    def found(self, say, *tools):
        return [c for t in preachgate.turns(write(turn(say, *tools))) for c in preachgate.unbacked(t)]

    def test_POKA_1_done_with_nothing_run_is_unbacked(self):
        self.assertEqual(len(self.found("The editor is fixed.")), 1)
        self.assertEqual(len(self.found("All tests pass.", ("Bash", "python3 x_test.py"), ("Edit", "/a.py"))), 1)  # changed after the run

    def test_POKA_2_a_run_after_the_last_change_backs_it(self):
        self.assertEqual(self.found("The editor is fixed.", ("Edit", "/a.py"), ("Bash", "python3 a_test.py")), [])
        self.assertEqual(self.found("Verified.", ("Bash", "sed -i '' s/a/b/ x.py && python3 -m unittest x_test.py")), [])

    def test_POKA_3_denials_plans_code_and_quotes_are_not_claims(self):
        for say in ("It is not fixed.", "Nothing is verified yet.", "Once it is done I will say so.", "Is it fixed?", "Say `all tests pass`.",
                    "TLDR: listo.", "I did not check whether it works."):
            self.assertEqual(self.found(say), [], say)

    def test_POKA_5_words_used_as_adjectives_or_stories_are_not_claims(self):
        for say in ("Most of it is Codex's own fixed overhead.", "Try 10 mm steps inside the verified envelope.", "Scope the gate to shipped families.",
                    "What actually fixed it was opening the images.", "I passed that to the CEO."):
            self.assertEqual(self.found(say), [], say)
        for say in ("Fixed.", "## Sync: done, 22/22", "Both halves fixed.", "Yes, the skill is fixed now.", "The context test passes.", "I fixed the picker."):
            self.assertEqual(len(self.found(say)), 1, say)

    def test_POKA_4_the_log_records_the_claim_and_the_tokens_and_never_blocks(self):
        log = Path(tempfile.mkdtemp()) / "log.jsonl"
        t = write(turn("Shipped.", ("Edit", "/a.py")))
        d = t.parent
        (d / "guardrail.toml").write_text("")
        out = preachgate.record({"cwd": str(d), "transcript_path": str(t), "session_id": "s1"}, log)
        row = json.loads(log.read_text())
        self.assertEqual(out, "")
        self.assertEqual((row["session"], row["claims"], row["tokens_in"], row["tokens_out"]), ("s1", ["Shipped."], 101, 7))
        preachgate.record({"cwd": tempfile.mkdtemp(), "transcript_path": str(t)}, log)
        self.assertEqual(len(log.read_text().splitlines()), 1)  # only inside a campus


if __name__ == "__main__":
    unittest.main()
