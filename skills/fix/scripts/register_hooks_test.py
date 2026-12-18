import json
import subprocess
import os
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import register_hooks as rh  # noqa: E402


def commands(settings):
    return [h["command"] for groups in settings.get("hooks", {}).values() for g in groups for h in g["hooks"]]


class RegisterHooks(unittest.TestCase):
    def test_HOOK_1_an_empty_settings_file_gets_every_gate_once(self):
        out = rh.merge({})
        for script in ("proposalgate.py", "drift_gate.py", "uigate.py", "preachgate.py", "askgate.py", "grantgate.py"):
            self.assertEqual(sum(script in c for c in commands(out)), 2 if script == "preachgate.py" else 1, script)

    def test_HOOK_2_it_is_idempotent_and_keeps_what_was_there(self):
        mine = {"model": "x", "hooks": {"Stop": [{"hooks": [{"type": "command", "command": "echo mine"}]}]}}
        once = rh.merge(mine)
        self.assertEqual(rh.merge(once), once)
        self.assertEqual(once["model"], "x")
        self.assertIn("echo mine", commands(once))

    def test_HOOK_3_check_names_what_is_missing_and_is_clean_after_merge(self):
        self.assertIn("proposalgate.py", " ".join(rh.missing({})))
        self.assertEqual(rh.missing(rh.merge({})), [])

    def test_HOOK_4_every_hook_points_inside_this_repo_never_at_an_installed_copy(self):
        for c in commands(rh.merge({})):
            self.assertIn("$CLAUDE_PROJECT_DIR/skills/fix/scripts/", c)
            self.assertNotIn(".agents", c)

    def test_HOOK_5_write_creates_the_project_settings_and_leaves_valid_json(self):
        with tempfile.TemporaryDirectory() as d:
            path = rh.write(Path(d))
            self.assertEqual(rh.missing(json.loads(path.read_text())), [])

    def test_HOOK_6_the_command_quotes_only_the_path_so_a_shell_finds_the_script_with_its_arguments(self):
        self.assertEqual(rh.command("drift_gate.py --claude-hook"), 'python3 "$CLAUDE_PROJECT_DIR/skills/fix/scripts/drift_gate.py" --claude-hook')
        self.assertEqual(rh.command("uigate.py"), 'python3 "$CLAUDE_PROJECT_DIR/skills/fix/scripts/uigate.py"')

    def test_HOOK_7_a_command_written_the_broken_way_is_replaced_not_kept(self):
        broken = {"hooks": {"PreToolUse": [{"matcher": "Edit|Write|NotebookEdit|Bash", "hooks": [{"type": "command", "command": 'python3 "$CLAUDE_PROJECT_DIR/skills/fix/scripts/drift_gate.py --claude-hook"'}]}]}}
        fixed = rh.merge(broken)
        self.assertNotIn('drift_gate.py --claude-hook"', " ".join(commands(fixed)))
        self.assertEqual(sum("drift_gate.py" in c for c in commands(fixed)), 1)
        self.assertEqual(rh.missing(fixed), [])

    def test_HOOK_8_every_registered_command_runs_through_a_shell_and_finds_its_script(self):
        import subprocess
        for c in commands(rh.merge({})):
            line = c.replace("$CLAUDE_PROJECT_DIR", str(rh.ROOT))
            for payload in ("{}", json.dumps({"session_id": "new", "cwd": str(rh.ROOT), "transcript_path": str(rh.ROOT / "nope.jsonl"), "hook_event_name": "Stop"})):
                done = subprocess.run(line, shell=True, input=payload, capture_output=True, text=True, cwd=rh.ROOT)
                self.assertNotIn("can't open file", done.stderr, c)  # the failure the first registration had
                self.assertNotIn("Traceback", done.stderr, f"{c} crashes on a new session: the host reports 'a hook gave no usable answer'")
                self.assertIn(done.returncode, (0, 2), c)


class ResumeAtStart(unittest.TestCase):
    """2026-12-17: a cold CLI session picked nothing up and the owner typed every request again."""

    def test_a_new_session_reads_the_resume_file_from_dev_on_any_branch(self):
        root = Path(__file__).resolve().parents[3]
        hooks = json.loads((root / ".claude/settings.json").read_text())["hooks"].get("SessionStart", [])
        cmds = [h["command"] for g in hooks for h in g["hooks"] if ".harness/resume.md" in h["command"]]
        self.assertEqual(len(cmds), 1)
        out = subprocess.run(cmds[0], shell=True, capture_output=True, text=True, env={**os.environ, "CLAUDE_PROJECT_DIR": str(root)}).stdout
        self.assertIn("# Resume: start here", out)


if __name__ == "__main__":
    unittest.main()
