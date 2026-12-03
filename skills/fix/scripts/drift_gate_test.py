"""Tests for drift_gate: runtime dementia refusal and quantum jump cure prompt."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import drift_gate  # noqa: E402


def _agy_turn(step_base, user_text, assistant_text, tokens=1000):
    return [
        {"type": "USER_INPUT", "content": f"<USER_REQUEST>\n{user_text}\n</USER_REQUEST>"},
        {"type": "PLANNER_RESPONSE", "step_index": step_base, "model": "gemini-4-carbon-medium",
         "input_tokens": tokens, "cache_read_tokens": 0, "output_tokens": 50,
         "content": assistant_text},
    ]


class DriftGateTests(unittest.TestCase):
    def _campus(self, root: Path, ceiling: float | None = None, min_turns: int | None = None):
        (root / "ROADMAP.md").write_text("## Epic: CONF-1 · demo\n- CONF-1 · entry: a · visible: b\n")
        rail = 'domains = ["core"]\nbase = "main"\nroadmap = "ROADMAP.md"\n[ids]\npattern = "[A-Z]+-[0-9]+"\n'
        if ceiling is not None:
            rail += f"\n[budget]\nderail_ceiling = {ceiling}\n" + (f"derail_min_turns = {min_turns}\n" if min_turns else "")
        (root / "guardrail.toml").write_text(rail)

    def test_allows_when_active_ticket_stated_and_under_ceiling(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._campus(root)
            t = root / "transcript.jsonl"
            rows = _agy_turn(1, "shot ROADMAP.md", "CONF-1 · visible: green tests") + _agy_turn(2, "next", "CONF-1 · done")
            t.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
            v = drift_gate.evaluate(root, t)
            self.assertEqual(v.decision, "allow")
            self.assertEqual(v.derail, 0.0)
            self.assertTrue(v.turn_stated)

    def test_denies_when_current_turn_skips_active_ticket_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._campus(root)
            t = root / "transcript.jsonl"
            rows = _agy_turn(1, "shot ROADMAP.md", "CONF-1 · visible: green tests") + _agy_turn(2, "polish logs", "tweaking formatting")
            t.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
            v = drift_gate.evaluate(root, t)
            self.assertEqual(v.decision, "deny")
            self.assertIn("quantum jump cure", v.reason)
            self.assertFalse(v.turn_stated)

    def test_denies_when_derail_exceeds_fixed_ceiling_even_if_latest_turn_restates(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._campus(root, ceiling=0.40, min_turns=4)
            t = root / "transcript.jsonl"
            rows = (
                _agy_turn(1, "shot ROADMAP.md", "CONF-1 start", tokens=1000)
                + _agy_turn(2, "go 2", "wandering", tokens=1000)
                + _agy_turn(3, "go 3", "still wandering", tokens=4000)
                + _agy_turn(4, "go 4", "CONF-1 back", tokens=1000)
            )
            t.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
            v = drift_gate.evaluate(root, t)
            self.assertEqual(v.decision, "deny")
            self.assertIn("exceeds 40% ceiling", v.reason)
            self.assertIn("quantum jump cure", v.reason)

    def test_one_slip_among_restating_turns_is_not_dementia(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._campus(root)
            t = root / "transcript.jsonl"
            rows = (_agy_turn(1, "shot ROADMAP.md", "CONF-1 start", tokens=1000)
                    + _agy_turn(2, "ok", "one loose turn", tokens=1000)
                    + _agy_turn(3, "go", "CONF-1 back", tokens=4000)
                    + _agy_turn(4, "go", "CONF-1 done", tokens=4000))
            t.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
            self.assertEqual(drift_gate.evaluate(root, t).decision, "allow")

    def test_the_denial_names_the_exact_cure_call(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._campus(root)
            t = root / "transcript.jsonl"
            t.write_text("\n".join(json.dumps(r) for r in _agy_turn(1, "shot ROADMAP.md", "no id here")) + "\n")
            v = drift_gate.evaluate(root, t)
            self.assertEqual(v.decision, "deny")
            self.assertIn("start_session with initiation own_initiative", v.reason)
            self.assertIn("`shot ROADMAP.md`", v.reason)

    def test_a_short_session_is_never_denied_for_derail(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._campus(root, ceiling=0.40)
            t = root / "transcript.jsonl"
            rows = (_agy_turn(1, "shot ROADMAP.md", "CONF-1 start", tokens=1000)
                    + _agy_turn(2, "go", "tool only", tokens=4000) + _agy_turn(3, "go", "tool only", tokens=4000))
            t.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
            self.assertEqual(drift_gate.evaluate(root, t, require_turn_id=False).decision, "allow")

    def test_hook_mode_reads_antigravity_env_and_outputs_json_decision(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._campus(root)
            app_dir = root / "agy"
            cid = "sess-123"
            log = app_dir / "brain" / cid / ".system_generated" / "logs" / "transcript.jsonl"
            log.parent.mkdir(parents=True)
            rows = _agy_turn(1, "shot ROADMAP.md", "no ticket id here")
            log.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
            env = {
                "PATH": "",
                "ANTIGRAVITY_CONVERSATION_ID": cid,
                "ANTIGRAVITY_APP_DATA_DIR": str(app_dir),
            }
            done = subprocess.run(
                [sys.executable, str(Path(__file__).resolve().parent / "drift_gate.py"), "--hook", "--root", str(root)],
                input=json.dumps({"cwd": str(root)}),
                text=True,
                capture_output=True,
                env=env,
            )
            self.assertEqual(done.returncode, 0, done.stderr)
            out = json.loads(done.stdout)
            self.assertEqual(out["decision"], "deny")
            self.assertIn("quantum jump cure", out["reason"])

    def test_the_claude_hook_is_retired_and_always_allows(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._campus(root, ceiling=0.1, min_turns=1)
            rows = _agy_turn(1, "shot ROADMAP.md", "no id") + _agy_turn(2, "go", "none") + _agy_turn(3, "go", "none")
            path = root / "t.jsonl"
            path.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
            done = subprocess.run([sys.executable, str(Path(__file__).resolve().parent / "drift_gate.py"), "--claude-hook"],
                                  input=json.dumps({"cwd": str(root), "transcript_path": str(path)}), text=True, capture_output=True)
            self.assertEqual((done.returncode, done.stderr), (0, ""))  # a 100% derail no longer denies

    def test_campus_without_roadmap_is_gated_on_the_id_the_first_prompt_named(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)  # no ROADMAP.md, no guardrail.toml: the mac-toys eval that drained the tank
            t = root / "transcript.jsonl"
            rows = _agy_turn(1, "CONF-1 · visible: a green build", "CONF-1 start") + _agy_turn(2, "keep going", "polishing logs")
            t.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
            v = drift_gate.evaluate(root, t)
            self.assertEqual(v.decision, "deny")
            self.assertIn("quantum jump cure", v.reason)

    def test_a_question_is_not_a_shot_and_is_never_gated(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._campus(root)
            t = root / "transcript.jsonl"
            rows = _agy_turn(1, "how is audio eq implemented?", "reading the code")
            t.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
            self.assertEqual(drift_gate.evaluate(root, t).decision, "allow")


if __name__ == "__main__":
    unittest.main()
