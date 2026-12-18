import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coverage  # noqa: E402
import lapgate  # noqa: E402


def row(role, text, mid=None, usage=None, tools=()):
    content = [{"type": "text", "text": text}] + [{"type": "tool_use", "name": "Bash", "input": {"command": t}} for t in tools]
    msg = {"role": role, "content": content if role == "assistant" else text}
    if role == "assistant":
        msg.update(id=mid, usage=usage or {"input_tokens": 100, "output_tokens": 10})
    return {"type": role, "message": msg}


def transcript(rows):
    f = tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False)
    f.write("\n".join(json.dumps(r) for r in rows))
    f.close()
    return f.name


class Coverage(unittest.TestCase):
    def campus(self, mapping):
        root = Path(tempfile.mkdtemp())
        (root / "GLOSSARY.md").write_text("**Alpha**:\nx\n\n**Beta**:\ny\n")
        (root / "skills/suite/babysitting").mkdir(parents=True)
        (root / "skills/suite/babysitting/babysitter.md").write_text("# B\n")
        (root / "AGENTS.md").write_text("## Behavioral model\n\n- **Lap gate.** x\n\n## Next\n")
        (root / "draft").mkdir()
        (root / "draft/coverage.csv").write_text("id,kind,name,scope,observable,evidence,words,note\n" + mapping)
        (root / "code.py").write_text("def real():\n    pass\n")
        return root

    def test_LOGIC_1_an_unmapped_row_reads_none_and_an_observer_none_fails(self):
        root = self.campus("term:Alpha,term,Alpha,observer,none,,,\n")
        lines, failed = coverage.render_table(coverage.table(root))
        self.assertTrue(failed)
        self.assertIn("FAIL: observer term Alpha is none", lines)
        self.assertEqual({r["id"]: r["observable"] for r in coverage.table(root)}["term:Beta"], "none")

    def test_LOGIC_1_evidence_must_name_a_real_symbol(self):
        root = self.campus("term:Alpha,term,Alpha,other,audit,code.py::real,,\nterm:Beta,term,Beta,other,audit,code.py::ghost,,\n")
        by = {r["id"]: r for r in coverage.table(root)}
        self.assertEqual(by["term:Alpha"]["observable"], "audit")
        self.assertEqual(by["term:Beta"]["observable"], "none")
        self.assertTrue(by["term:Beta"]["note"].startswith("dangling"))

    def test_OBS_1_burn_root_cause_transcript_prose_gate_and_observable_audit_are_observed_by_a_real_function(self):
        root = Path(__file__).resolve().parents[3]
        got = {r["name"]: r["observable"] for r in coverage.table(root)}
        for name in ("Burn", "Root cause", "Transcript", "Prose gate", "Observable audit"):
            self.assertNotEqual(got[name], "none", name)

    def test_LOGIC_1_this_repository_has_no_dangling_evidence(self):
        root = Path(__file__).resolve().parents[3]
        self.assertEqual([r["id"] for r in coverage.table(root) if r["note"].startswith("dangling")], [])

    def test_the_burn_of_a_restated_ask_is_the_tokens_from_its_first_stating(self):
        big = {"input_tokens": 1000, "output_tokens": 0}
        path = transcript([
            row("user", "deploy the staging cluster now please"), row("assistant", "working", "m1", big),
            row("assistant", "still working", "m2", big), row("user", "wtf, deploy the staging cluster now please")])
        owner, assistant, cost = coverage.parse(path)
        ev = [e for e in coverage.events(owner, assistant, cost) if e["kind"] != "interrupt"]
        self.assertEqual([e["burn"] for e in ev], [2000])

    def test_an_interrupt_and_an_environment_label_are_never_ranked(self):
        path = transcript([row("user", "go"), row("assistant", "ok", "m1"), row("user", "[Request interrupted by user]")])
        rows = coverage.table(Path(__file__).resolve().parents[3])
        per, _, _, interrupts, _ = coverage.rank(rows, [path])
        self.assertEqual((per, interrupts[0]), ({}, 1))

    def test_the_ranking_is_the_same_on_every_run(self):
        path = transcript([row("user", "deploy the staging cluster now please"), row("assistant", "a", "m1"),
                           row("user", "wtf, deploy the staging cluster now please")])
        rows = coverage.table(Path(__file__).resolve().parents[3])
        self.assertEqual(coverage.render_rank(*coverage.rank(rows, [path])), coverage.render_rank(*coverage.rank(rows, [path])))

    def test_AUDIT_2_every_gate_fence_without_a_check_prints_one_inconclusive_line(self):
        root = Path(__file__).resolve().parents[3]
        lines = []
        self.assertEqual(coverage.main(["audit", "--root", str(root)], lines.append), 0)
        fences = [r for r in coverage.table(root) if r["kind"] == "fence" and r["observable"] == "none"]
        self.assertEqual(len(lines), len(fences))
        self.assertTrue(all(l.startswith("audit: ") and " inconclusive " in l for l in lines))


class LapGate(unittest.TestCase):
    ASK = "migrate the billing database schema before friday, keep the invoices table intact"

    def test_a_run_that_never_mentions_the_ask_fails_once(self):
        rows = [row("user", self.ASK)] + [row("assistant", "polishing sidebar colors", f"m{i}") for i in range(10)]
        fires = lapgate.scan(lapgate.timeline(transcript(rows)), k=8, w=6)
        self.assertEqual(len(fires), 1)

    def test_a_run_that_names_the_ask_in_a_tool_call_passes(self):
        rows = [row("user", self.ASK)] + [row("assistant", "step", f"m{i}", tools=["psql -c 'alter table invoices'"]) for i in range(10)]
        self.assertEqual(lapgate.scan(lapgate.timeline(transcript(rows)), k=8, w=6), [])

    def test_one_api_message_streamed_as_two_rows_keeps_its_tool_call(self):
        rows = [row("user", self.ASK), row("assistant", "thinking", "m1"), row("assistant", "", "m1", tools=["migrate billing schema"])]
        text = lapgate.timeline(transcript(rows))[1][2]
        self.assertIn("migrate billing schema", text)


class Gates(unittest.TestCase):
    def test_GATE_1_every_gate_with_a_hook_is_registered_in_this_checkout(self):
        root = Path(__file__).resolve().parents[3]
        self.assertEqual([g["id"] for g in coverage.gates(root) if g["event"] and g["status"] != "registered"], [])


if __name__ == "__main__":
    unittest.main()
