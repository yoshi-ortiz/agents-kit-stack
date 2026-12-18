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

    def test_global_gates_from_a_checkout_behind_dev_are_named_with_the_count(self):
        import hookcheck
        import subprocess
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as root:
            g = lambda *a: subprocess.run(["git", "-C", d, "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True, capture_output=True)
            g("init", "-q", "-b", "dev")
            for n in "ab":
                Path(d, n).write_text(n)
                g("add", n)
                g("commit", "-qm", n)
            g("checkout", "-q", "-b", "old", "HEAD~1")
            Path(d, "skills/fix").mkdir(parents=True)
            self.assertIn("1 commits behind dev", hookcheck.status(root, installed=Path(d, "skills/fix")))
            self.assertEqual(hookcheck.behind(Path(root, "a/b")), 0)

    def test_ENV_1_the_line_names_the_subscription_branch_and_base_commit(self):
        import hookcheck
        import os
        import subprocess
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            g = lambda *a: subprocess.run(["git", "-C", d, "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True, capture_output=True)
            g("init", "-q", "-b", "docs/x")
            g("commit", "-q", "--allow-empty", "-m", "a")
            for entry, want in (("claude-desktop", "Desktop"), ("cli", "CLI"), ("", "unknown")):
                with mock.patch.dict(os.environ, {"CLAUDE_CODE_ENTRYPOINT": entry}):
                    line = hookcheck.status(d)
                self.assertIn(f"subscription: {want}", line)
            self.assertIn("branch docs/x @ ", line)

    def test_ENV_2_a_peer_on_the_other_subscription_is_named_by_the_wall_it_stands_at(self):
        import hookcheck
        with tempfile.TemporaryDirectory() as d:
            self.assertIn("separate 5-hour limits", hookcheck.status(d))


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
