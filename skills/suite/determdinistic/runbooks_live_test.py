"""The writer's promises (STATE-2, STATE-3) and the committed loop layout."""
import sys
import tempfile
import threading
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import runbooks as rb  # noqa: E402
import runbooks_cmd as cmd  # noqa: E402

RUNBOOK = "# Demo\n\n## One\n\nTrigger: when one.\n\nDone when one is done.\n"


class StateWriters(unittest.TestCase):
    """A compare-and-swap per runbook file replaces any global lock."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "skills/suite").mkdir(parents=True)
        for n in ("a", "b"):
            (self.root / f"skills/suite/{n}.md").write_text(RUNBOOK.replace("Demo", n.upper()))

    def read(self, name):
        return (self.root / f"skills/suite/{name}.md").read_text()

    def base(self, name):
        return {f"skills/suite/{name}.md": rb.rev(self.root / f"skills/suite/{name}.md")}

    def test_STATE_2_two_runbooks_write_without_the_global_lock(self):
        out = []
        held = rb.locked(self.root, ["skills/suite/a.md"])
        held.__enter__()  # someone is inside runbook a
        try:
            t = threading.Thread(target=lambda: out.append(cmd.run(self.root, "rename_runbook", {"runbook": "b", "title": "Bee"})["ok"]))
            t.start()
            t.join(5)
            self.assertEqual(out, [True], "an edit to b waited for a")
        finally:
            held.__exit__(None, None, None)
        ts = [threading.Thread(target=lambda n=n: out.append(cmd.run(self.root, "rename_runbook", {"runbook": n, "title": n + "2"})["ok"])) for n in "ab"]
        [t.start() for t in ts]
        [t.join() for t in ts]
        self.assertEqual(out, [True, True, True])
        self.assertTrue(self.read("a").startswith("# a2") and self.read("b").startswith("# b2"))

    def test_STATE_3_a_second_write_from_the_same_read_is_refused(self):
        base = self.base("a")
        self.assertTrue(cmd.run(self.root, "rename_runbook", {"runbook": "a", "title": "First"}, base)["ok"])
        mine = self.read("a")
        out = cmd.run(self.root, "rename_runbook", {"runbook": "a", "title": "Second"}, base)
        self.assertEqual((out["ok"], out["reason"]), (False, "stale: reread"))
        self.assertEqual(self.read("a"), mine)


class Shapes(StateWriters):
    def test_SHAPE_1_a_drawn_section_note_and_ink_are_layout_rows_that_can_be_changed_and_removed(self):
        for args in ({"id": "s1", "kind": "section", "x": 0, "y": 0, "w": 300, "h": 200, "label": "Rails, mine"},
                     {"id": "n1", "kind": "note", "x": 5, "y": 6, "w": 160, "h": 120, "label": "ask the owner"},
                     {"id": "i1", "kind": "ink", "x": 0, "y": 0, "w": 0, "h": 0, "label": "1 2 3 4"}):
            self.assertTrue(cmd.run(self.root, "put_shape", args)["ok"])
        self.assertTrue(cmd.run(self.root, "place", {"items": [{"runbook": "a", "x": 10, "y": 20}]})["ok"])
        shapes = {s["id"]: s for s in rb.read_layout(self.root)["shapes"]}
        self.assertEqual((shapes["s1"]["label"], shapes["s1"]["w"], shapes["n1"]["kind"], len(shapes)), ("Rails, mine", 300, "note", 3))
        self.assertTrue(cmd.run(self.root, "delete_shape", {"id": "s1"})["ok"])
        self.assertEqual(len(rb.read_layout(self.root)["shapes"]), 2)
        self.assertFalse(cmd.run(self.root, "put_shape", {"id": "x", "kind": "runbook", "x": 0, "y": 0, "w": 1, "h": 1, "label": ""})["ok"])
        self.assertFalse(cmd.run(self.root, "put_shape", {"id": "x", "kind": "note", "x": 0, "y": 0, "w": 1, "h": 1, "label": "a\nb"})["ok"])


class RailLayout(unittest.TestCase):
    def test_LAYOUT_1_the_loop_keeps_its_four_runbooks_in_order_wherever_the_cards_are_dragged(self):
        lay = rb.read_layout(HERE.parents[2])
        self.assertEqual(lay["flow"], ["project", "implement", "ship-and-land", "observe"])


if __name__ == "__main__":
    unittest.main()
