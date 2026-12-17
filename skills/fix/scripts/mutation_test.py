"""mutation_test: seed the mistake each gate claims to stop; it must be blocked, and the clean twin must pass.

A gate that lets its own seeded mistake through is a promise with no teeth. `python3 mutation_test.py` prints one row per seed."""
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import askgate  # noqa: E402
import babysitgate  # noqa: E402
import railgate  # noqa: E402

LONG = "Check the PC disk state and the signing release, then report the result in your own words when you are done. " * 3
ECHO = " Reply with the first step you will run and its deciding check."


def msg(text):
    return {"tool_name": "SendMessage", "tool_input": {"message": text}}


def brief(ask):
    return {"tool_name": "mcp__ccd_turn__wrap_up", "tool_input": {"recap": "The batch landed on dev.", "ask": ask}, "cwd": "/nonexistent"}


def stop(order, reply):
    d = tempfile.mkdtemp()
    p = Path(d, "t.jsonl")
    p.write_text(json.dumps({"type": "user", "message": {"content": order}}))
    return {"transcript_path": str(p), "last_assistant_message": reply}


# gate, seeded mistake (must block), clean twin (must pass)
SEEDS = [
    ("babysitgate echo", lambda: bool(babysitgate.verdict(msg(LONG))), lambda: bool(babysitgate.verdict(msg(LONG + ECHO)))),
    ("babysitgate card", lambda: bool(babysitgate.verdict(msg("Please propose a genius card for it."))), lambda: bool(babysitgate.verdict(msg("Short note."))),),
    ("babysitgate nest", lambda: bool(babysitgate.verdict(msg("Order the CTO to nest the goldfish under it."))), lambda: bool(babysitgate.verdict(msg("Short note.")))),
    ("railgate.brief decided ask", lambda: railgate.brief(brief("Approve the live pass?"), err=io.StringIO()) == 2, lambda: railgate.brief(brief("Which title do you prefer?"), err=io.StringIO()) == 2),
    ("askgate closing question", lambda: bool(askgate.asked_after_order(stop("Run the migration now.", "Done with the setup. Should I proceed with the migration?"))), lambda: bool(askgate.asked_after_order(stop("Run the migration now.", "Migration ran; 12 rows changed.")))),
    ("askgate approval nag", lambda: bool(askgate.asked_after_order(stop("Keep going.", "Done. Sigues debiendo las dos aprobaciones para seguir."))), lambda: bool(askgate.asked_after_order(stop("Keep going.", "Done. Lo demás sigue sin ti.")))),
    ("askgate approval nag (en)", lambda: bool(askgate.asked_after_order(stop("Keep going.", "Done. You still owe me two approvals."))), lambda: bool(askgate.asked_after_order(stop("Keep going.", "Done. The rest runs without you.")))),
    ("goldfish brief without owner's words", lambda: start(OK_BRIEF.replace("Owner's words: \"fix the PC\"\n", "")) == 2, lambda: start(OK_BRIEF) == 2),
    ("goldfish brief reports by send_message", lambda: start(OK_BRIEF + " Reply to me by send_message.") == 2, lambda: start(OK_BRIEF) == 2),
    ("askgate staff errand", lambda: bool(askgate.asked_after_order(stop("Fix it.", "Please message the campus session and tell it to open the card."))), lambda: bool(askgate.asked_after_order(stop("Fix it.", "I told the campus session myself.")))),
]


def start(prompt):
    call = {"title": "Genius: PC-1", "model": "claude-sonnet-5-5", "effort": "low", "prompt": prompt}
    return railgate.nesting({"tool_name": "mcp__ccd_session__start_session", "tool_input": call}, title="CTO • Shipping", err=io.StringIO())


OK_BRIEF = "Owner's words: \"fix the PC\"\nSkill: kit:fix\nEval: python3 t.py prints 5\nReport by commit and REPORT.md."


class MutationTests(unittest.TestCase):
    def test_every_seeded_mistake_is_blocked_and_its_clean_twin_passes(self):
        misses, noisy = [], []
        for name, bad, good in SEEDS:
            if not bad():
                misses.append(name)
            if good():
                noisy.append(name)
            print(f"{name:30} seeded {'BLOCKED' if bad() else 'LET THROUGH':12} clean twin {'blocked (false alarm)' if good() else 'passes'}")
        self.assertEqual(misses, [], "gates that let their own mistake through")
        self.assertEqual(noisy, [], "gates that block the clean twin")


class WorktreeIsNotACampusTests(unittest.TestCase):
    def test_a_lab_worktree_nested_in_the_lab_checkout_may_write_in_itself(self):
        """The hook script runs from the worktree's own copy, so the LAB root is the worktree; the checkout above it must not read as a campus."""
        d = Path(tempfile.mkdtemp())
        wt = d / ".claude" / "worktrees" / "w"
        wt.mkdir(parents=True)
        (d / "guardrail.toml").write_text("base = 'dev'\n")
        (wt / "guardrail.toml").write_text("base = 'dev'\n")
        real = railgate.from_lab
        railgate.from_lab = lambda c: bool(c) and str(Path(c).resolve()).startswith(str(wt.resolve()))
        try:
            call = {"cwd": str(wt), "tool_name": "Write", "tool_input": {"file_path": str(wt / "rail" / "x.py")}}
            self.assertEqual(railgate.campus_work(call, err=io.StringIO()), 0)
            elsewhere = d.parent / "campus-x"
            elsewhere.mkdir(exist_ok=True)
            (elsewhere / "guardrail.toml").write_text("base = 'dev'\n")
            call["tool_input"]["file_path"] = str(elsewhere / "f.py")
            self.assertEqual(railgate.campus_work(call, err=io.StringIO()), 2)  # a real campus is still protected
        finally:
            railgate.from_lab = real


if __name__ == "__main__":
    unittest.main(verbosity=0)
