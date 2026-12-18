"""mergegate_test: facepalm b5d9410b. A `git merge` in a turn where the owner did not ask for one is logged (audit); nothing is blocked."""
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mergegate  # noqa: E402

REMINDER = "<system-reminder>The first line after this note came from a voice call.</system-reminder>\n"


def transcript(d, owner_text):
    p = Path(d) / "t.jsonl"
    p.write_text(json.dumps({"type": "user", "message": {"role": "user", "content": REMINDER + owner_text}}) + "\n")
    return p


class MergeGate(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = Path(tmp.name)

    def event(self, cmd, owner):
        return {"tool_name": "Bash", "tool_input": {"command": cmd}, "transcript_path": str(transcript(self.d, owner)), "cwd": str(self.d), "session_id": "s1"}

    def test_MERGE_1_a_merge_when_the_owner_asked_to_send_a_job_is_unrequested(self):
        ev = self.event("cd wt && git merge --no-edit dev.docs/lab-layers | tail -3", "mándale a tu goldfish el trabajo del glosario y del essay")
        self.assertEqual(mergegate.verdict(ev)[0], "unrequested")

    def test_MERGE_2_a_merge_the_owner_asked_for_is_requested(self):
        ev = self.event("git merge dev.docs/lab-layers", "haz el merge de lab-layers en la rama")
        self.assertEqual(mergegate.verdict(ev)[0], "requested")

    def test_MERGE_3_other_git_commands_and_abort_are_not_merges(self):
        for cmd in ("git merge-base dev HEAD", "git merge --abort", "git log --merges", "git status"):
            self.assertEqual(mergegate.verdict(self.event(cmd, "otra cosa"))[0], "none", cmd)

    def test_MERGE_4_the_hook_logs_one_line_and_never_blocks(self):
        out = io.StringIO()
        rc = mergegate.main(stdin=io.StringIO(json.dumps(self.event("git -C x merge dev", "otra cosa"))), out=out)
        self.assertEqual((rc, out.getvalue()), (0, ""))
        row = json.loads((self.d / ".harness/gates/mergegate/audit.jsonl").read_text().splitlines()[-1])
        self.assertEqual((row["session"], row["verdict"]), ("s1", "unrequested"))

    def test_MERGE_5_the_gate_is_registered_so_a_facepalm_can_be_learned_through_it(self):
        import coverage
        import register_hooks
        self.assertIn(("no-unrequested-merge", "every role", "mergegate.py", "PreToolUse"), coverage.GATES)
        self.assertIn(("PreToolUse", "Bash", "mergegate.py"), register_hooks.HOOKS)


if __name__ == "__main__":
    unittest.main()
