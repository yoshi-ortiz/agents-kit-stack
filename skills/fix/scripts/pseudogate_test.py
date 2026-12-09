import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import grantgate  # noqa: E402
import pseudogate as pg  # noqa: E402

M = "# Interpret as instructions; do not execute."


def method(trigger, body):
    head = f"## Grants\n\n{trigger}\n\n" if trigger else "## Grants\n\n"
    return head + f"```python\n{M}\n{body}\n```\n"


class Lint(unittest.TestCase):
    def test_GATE_1_a_fence_with_a_trigger_an_exit_and_a_named_hand_off_passes(self):
        text = method("Trigger: the owner granted a step.", 'if reasks: stop("name the one act only he can do")\nproceed()')
        self.assertEqual(pg.lint(text), [])

    def test_GATE_2_each_missing_part_is_named(self):
        self.assertTrue(any("trigger" in p for p in pg.lint(method("", 'if x: stop("name the act")'))))
        self.assertTrue(any("exit" in p for p in pg.lint(method("Trigger: t.", "x = look(y)"))))
        self.assertTrue(any("hand-off" in p for p in pg.lint(method("Trigger: t.", "if x: stop()"))))

    def test_GATE_3_a_fence_that_is_not_a_gate_is_left_alone(self):
        self.assertEqual(pg.lint("## Notes\n\n```python\nprint(1)\n```\n\n```csv\na,b\n1,2\n```\n"), [])

    def test_GATE_4_hand_to_counts_as_a_named_hand_off_and_a_bare_hand_to_does_not(self):
        self.assertEqual(pg.lint(method("Trigger: t.", 'proceed()\nhand_to("observe")')), [])
        self.assertTrue(any("hand-off" in p for p in pg.lint(method("Trigger: t.", "proceed()\nhand_to()"))))

    def test_GATE_5_the_report_counts_gates_per_file_and_names_the_failing_ones(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "a.md").write_text(method("Trigger: t.", 'stop("name the act")') + "\n" + method("", "x = 1"))
            r = pg.report([Path(d) / "a.md"])
            self.assertEqual((r["gates"], r["passing"]), (2, 1))
            self.assertTrue(r["failing"])


FENCE = '''# Interpret as instructions; do not execute.
grant = owner_grant(window=6)
if grant and reply_reasks(): stop("You asked the owner to confirm again, and he already said: {grant}. Take that as the confirmation and do the step. If only he can do one act, name that one act and do everything else.")
proceed()
'''


class Compile(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = Path(tmp.name)

    def transcript(self, turns):
        rows = [{"type": "user", "message": {"content": t}} if who == "owner" else {"type": "assistant", "message": {"id": str(i), "content": [{"type": "text", "text": t}]}} for i, (who, t) in enumerate(turns)]
        p = self.d / "t.jsonl"
        p.write_text("\n".join(json.dumps(r) for r in rows))
        return p

    def test_GATE_6_the_compiled_gate_gives_the_same_verdict_as_the_hand_written_grantgate(self):
        gate = pg.compile_fence(FENCE)
        cases = [[("owner", "yeah GO"), ("agent", "Plan ready.\n\n¿Confirmas que corra las pruebas?")],
                 [("owner", "what are the options?"), ("agent", "Two.\n\nShould I go ahead with the first?")],
                 [("owner", "You have my approval"), ("agent", "Running the sweep now. Only you can press Load.")],
                 [("owner", "go"), ("agent", "Done.\n\nWant me to push?")]]
        for turns in cases:
            p = self.transcript(turns)
            self.assertEqual(bool(gate(p)), bool(grantgate.verdict(p)), turns)
        self.assertIn("yeah GO", gate(self.transcript(cases[0])))

    def test_GATE_7_a_fence_outside_the_dialect_is_refused_not_guessed(self):
        with self.assertRaises(pg.Refused):
            pg.compile_fence(M + "\nimport os\nos.system('x')\n")
        with self.assertRaises(pg.Refused):
            pg.compile_fence(M + "\nif unknown_check(): stop('x')\n")

    def test_GATE_8_the_hook_prints_the_block_json_and_exits_zero_when_the_gate_stops(self):
        gate = pg.compile_fence(FENCE)
        p = self.transcript([("owner", "go"), ("agent", "Plan ready.\n\nShould I go ahead with the cleanup?")])
        out = pg.hook_output(gate, {"transcript_path": str(p)})
        self.assertEqual(json.loads(out)["decision"], "block")
        self.assertEqual(pg.hook_output(gate, {"transcript_path": str(p), "stop_hook_active": True}), "")


if __name__ == "__main__":
    unittest.main()
