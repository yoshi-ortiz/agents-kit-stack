"""shiftwrite_test: the Stop hook writes this session's Shift line from the handoff Goliath and the reply's Next/Check; it never invents, never touches another line, never fails."""
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

BASE = "# Handoff\nGoliath: 2026-12-17 migrate the PC\n"
REPLY = "Done.\nNext: run task release:sign\nCheck: signed tag verifies\n"


def run(root, sid, reply):
    import shiftwrite
    ev = {"cwd": str(root), "session_id": sid, "last_assistant_message": reply}
    return shiftwrite.main(io.StringIO(json.dumps(ev)))


def setup(extra=""):
    d = tempfile.TemporaryDirectory()
    h = Path(d.name, ".harness/handoff.md")
    h.parent.mkdir(parents=True)
    h.write_text(BASE + extra)
    return d, h


class ShiftWriteTests(unittest.TestCase):
    def test_goal_next_and_check_produce_the_line(self):
        d, h = setup()
        self.assertEqual(run(d.name, "aaaa1111-x", REPLY), 0)
        self.assertIn("Shift aaaa1111: Goliath: migrate the PC | Next: run task release:sign | Check: signed tag verifies", h.read_text())

    def test_another_sessions_line_is_untouched_and_own_line_is_updated_once(self):
        other = "Shift bbbb2222: Goliath: other | Next: other step | Check: other check\n"
        d, h = setup(other)
        run(d.name, "aaaa1111-x", REPLY)
        run(d.name, "aaaa1111-x", REPLY.replace("task release:sign", "second"))
        t = h.read_text()
        self.assertIn(other, t)
        self.assertEqual(t.count("Shift aaaa1111"), 1)
        self.assertIn("Next: run second", t)

    def test_no_goal_or_no_next_writes_missing_and_invents_nothing(self):
        d, h = setup()
        run(d.name, "cccc3333-x", "Done, nothing else.")
        self.assertIn("Shift cccc3333: missing\n", h.read_text())
        d2 = tempfile.TemporaryDirectory()
        self.assertEqual(run(d2.name, "dddd4444-x", REPLY), 0)  # no handoff file: no crash

    def test_probe_session_ids_never_write(self):
        # register_hooks --probe and its test fire every Stop hook with these ids on the real checkout
        for sid in ("new", "probe"):
            d, h = setup()
            before = h.read_text()
            run(d.name, sid, REPLY)
            self.assertEqual(h.read_text(), before, sid)

    def test_garbage_stdin_returns_zero(self):
        import shiftwrite
        self.assertEqual(shiftwrite.main(io.StringIO("not json")), 0)


if __name__ == "__main__":
    unittest.main()
