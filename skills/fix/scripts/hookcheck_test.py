"""hookcheck_test: a session says at its first line how many of the gates are live in its own folder, and how to fix it."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import register_hooks as rh  # noqa: E402


class HookCheckTests(unittest.TestCase):
    def test_a_folder_with_no_hooks_says_zero_and_names_the_command_that_fixes_it(self):
        import hookcheck
        with tempfile.TemporaryDirectory() as d:
            line = hookcheck.status(d)
        self.assertIn(f"0 of {len(rh.HOOKS)}", line)
        self.assertIn("register_hooks.py --write", line)

    def test_a_folder_with_every_hook_says_all_and_stays_quiet_about_fixing(self):
        import hookcheck
        with tempfile.TemporaryDirectory() as d:
            rh.write(d)
            line = hookcheck.status(d)
        self.assertIn(f"{len(rh.HOOKS)} of {len(rh.HOOKS)}", line)
        self.assertNotIn("--write", line)

    def test_a_frozen_peer_session_is_named_with_its_reset_so_silence_is_never_read_as_idle(self):
        import hookcheck
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as projects:
            Path(projects, "aaaa1111.jsonl").write_text(json.dumps({"type": "assistant", "message": {"role": "assistant", "content": [{"type": "text", "text": "You've hit your 5-hour limit · resets 4:50pm (America/Mexico_City)"}]}}))
            line = hookcheck.status(d, projects=projects)
        self.assertIn("frozen: aaaa1111 (resets 4:50pm", line)

    def test_the_session_start_hook_prints_one_json_context_line_and_never_blocks(self):
        import hookcheck
        import io
        with tempfile.TemporaryDirectory() as d:
            out = io.StringIO()
            rc = hookcheck.main(stdin=io.StringIO(json.dumps({"cwd": d})), out=out)
        self.assertEqual(rc, 0)
        self.assertIn("gates live here", json.loads(out.getvalue())["hookSpecificOutput"]["additionalContext"])


if __name__ == "__main__":
    unittest.main()
