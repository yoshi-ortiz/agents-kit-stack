"""Editing the behavior graph: bind and reword through the one command layer; each writer undoes only its own steps."""
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "fix/scripts"))
import behaviors  # noqa: E402
import firing  # noqa: E402
import runbooks_cmd as cmd  # noqa: E402

CSV = "id,group,outcome,when,then,sensor,log,method\na,G,kept,start,hold,,,\n"
T = "context/behaviors.csv"


class Edit(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for rel, text in {T: CSV, "skills/suite/a.md": "# A\n\n## One\n\nTrigger: x.\n\nDone when y.\n"}.items():
            p = self.root / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text)

    def row(self):
        return behaviors.build(self.root, self.root)["behaviors"][0]

    def test_BEHAVE_2_bind_and_reword(self):
        self.assertTrue(cmd.run(self.root, "set_behavior", {"id": "a", "field": "method", "value": "a--one"})["ok"])
        self.assertTrue(cmd.run(self.root, "set_behavior", {"id": "a", "field": "when", "value": "turn, open"})["ok"])
        self.assertEqual((self.row()["method"], self.row()["when"]), ("a--one", "turn, open"))
        for bad in ({"field": "method", "value": "a--nope"}, {"field": "sensor", "value": "x"}, {"field": "when", "value": "a\nb"}):
            self.assertFalse(cmd.run(self.root, "set_behavior", {"id": "a", **bad})["ok"])
        self.assertFalse(cmd.run(self.root, "set_behavior", {"id": "a", "field": "when", "value": "z"}, {T: "old"})["ok"])

    def test_BEHAVE_3_a_renamed_method_keeps_its_behaviors(self):
        cmd.run(self.root, "set_behavior", {"id": "a", "field": "method", "value": "a--one"})
        cmd.run(self.root, "rename_method", {"method": "a--one", "name": "Two"})
        self.assertEqual(self.row()["method"], "a--two")
        cmd.run(self.root, "delete_method", {"method": "a--two"})
        self.assertEqual(self.row()["method"], "")

    def test_BEHAVE_5_each_writer_has_its_own_undo(self):
        cmd.run(self.root, "set_behavior", {"id": "a", "field": "when", "value": "mine"})
        self.assertFalse(cmd.run(self.root, "undo", actor="agent")["ok"])
        self.assertTrue(cmd.run(self.root, "undo")["ok"])

    def test_BEHAVE_6_a_gate_firing_is_one_line_in_its_sessions_own_log(self):
        firing.log("g", 2, "s/../1", base=self.root)
        firing.log("g", 0, "s/../1", base=self.root)
        files = list((self.root / "g").iterdir())
        self.assertEqual([f.name for f in files], ["s----1.jsonl"])
        self.assertIn('"refuse"', files[0].read_text().splitlines()[0])
        firing.log("g", 0, None, base="/dev/null/no")  # a log that cannot be written never breaks the gate


if __name__ == "__main__":
    unittest.main()
