"""Tagged comments on any node: each author appends to its own file; open comments are merged on read; a hook hands them to the agent."""
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import comments  # noqa: E402
import runbooks as rb  # noqa: E402
import runbooks_cmd as cmd  # noqa: E402


class Case(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "context").mkdir()

    def test_NOTE_1_tags_authors_and_resolving(self):
        a = comments.add(self.root, "owner", "b:tank-log", "log this too #agent #fix")
        comments.add(self.root, "owner", "role:CTO", "just a thought")
        self.assertEqual(comments.open_(self.root)[0]["tags"], ["agent", "fix"])
        self.assertEqual([c["id"] for c in comments.open_(self.root, "agent")], [a])
        comments.resolve(self.root, "agent", a, "done")
        self.assertEqual([c["target"] for c in comments.open_(self.root)], ["role:CTO"])
        self.assertEqual(sorted(p.name for p in (self.root / "context/comments").iterdir()), ["agent.jsonl", "owner.jsonl"])
        with self.assertRaises(ValueError):
            comments.add(self.root, "owner", "x", " ")

    def test_NOTE_2_the_hook_prints_only_open_agent_comments(self):
        out = io.StringIO()
        comments.hook(self.root, out)
        self.assertEqual(out.getvalue(), "")
        comments.add(self.root, "owner", "b:x", "do it #agent")
        comments.hook(self.root, out)
        self.assertIn("b:x", json.loads(out.getvalue())["hookSpecificOutput"]["additionalContext"])

    def test_NOTE_3_cards_move_and_table_rows_are_editable(self):
        (self.root / "context/team.csv").write_text("role,under,place,rules\nCTO,CEO,main,\n")
        self.assertTrue(cmd.run(self.root, "place_card", {"card": "role:CTO", "x": 5, "y": 6})["ok"])
        self.assertEqual(rb.read_layout(self.root)["cards"], {"role:CTO": [5, 6]})
        cmd.run(self.root, "place_card", {"card": "role:CTO", "x": None})
        self.assertEqual(rb.read_layout(self.root)["cards"], {})
        self.assertTrue(cmd.run(self.root, "edit_row", {"table": "team", "key": "CTO", "field": "rules", "value": "a b"})["ok"])
        self.assertIn("CTO,CEO,main,a b", (self.root / "context/team.csv").read_text())
        self.assertTrue(cmd.run(self.root, "add_row", {"table": "team", "key": "QA"})["ok"])
        self.assertFalse(cmd.run(self.root, "add_row", {"table": "team", "key": "QA"})["ok"])
        self.assertTrue(cmd.run(self.root, "delete_row", {"table": "team", "key": "QA"})["ok"])
        self.assertFalse(cmd.run(self.root, "edit_row", {"table": "behaviors", "key": "a", "field": "sensor", "value": "x"})["ok"])

    def test_NOTE_4_a_card_heading_renames_everywhere(self):
        files = {"behaviors": "id,group,outcome,when,then,sensor,log,method\na,Fix pits: dementia,o,w,t,,,\n", "domains": "sector,craft,convention,manifests\nSoftware,apps,x,\n", "architecture": "group,home\nSoftware,Kit\nFix pits: dementia,Fix\n"}
        for name, text in files.items():
            (self.root / f"context/{name}.csv").write_text(text)
        self.assertTrue(cmd.run(self.root, "rename_group", {"group": "Software", "name": "Code"})["ok"])
        self.assertTrue(cmd.run(self.root, "rename_group", {"group": "Fix pits: dementia", "name": "memory"})["ok"])
        self.assertIn("Code,apps", (self.root / "context/domains.csv").read_text())
        self.assertIn("a,Fix pits: memory,", (self.root / "context/behaviors.csv").read_text())
        self.assertEqual((self.root / "context/architecture.csv").read_text(), "group,home\nCode,Kit\nFix pits: memory,Fix\n")
        self.assertFalse(cmd.run(self.root, "rename_group", {"group": "nope", "name": "x"})["ok"])

    def test_BLOCK_1_empty_blocks_are_inserted_wired_and_removed(self):
        (self.root / "context/blocks.csv").write_text("id,kind,name,text,to\n")
        for key, kind in (("b1", "entity"), ("b2", "gate")):
            self.assertTrue(cmd.run(self.root, "add_block", {"id": key, "kind": kind, "x": 1, "y": 2})["ok"])
        self.assertEqual(rb.read_layout(self.root)["cards"]["block:b1"], [1, 2])
        self.assertTrue(cmd.run(self.root, "wire", {"id": "b1", "to": "b2"})["ok"])
        self.assertIn("b1,entity,New entity,,b2", (self.root / "context/blocks.csv").read_text())
        self.assertFalse(cmd.run(self.root, "wire", {"id": "b1", "to": "nope"})["ok"])
        self.assertFalse(cmd.run(self.root, "add_block", {"id": "b3", "kind": "other", "x": 0, "y": 0})["ok"])
        self.assertTrue(cmd.run(self.root, "delete_row", {"table": "blocks", "key": "b2"})["ok"])
        self.assertEqual((self.root / "context/blocks.csv").read_text(), "id,kind,name,text,to\nb1,entity,New entity,,\n")

    def test_EDIT_1_resizing_pins_the_cards_and_renaming_a_section_keeps_its_cards(self):
        (self.root / "context/architecture.csv").write_text("group,home\nTeam,Team\n")
        cmd.run(self.root, "put_shape", {"id": "s1", "kind": "section", "x": 0, "y": 0, "w": 200, "h": 100, "label": "Team"})
        self.assertTrue(cmd.run(self.root, "resize_section", {"id": "s1", "x": -20, "y": 0, "w": 300, "h": 100, "pins": [{"card": "role:CEO", "x": 5, "y": 6}]})["ok"])
        layout = rb.read_layout(self.root)
        self.assertEqual((layout["shapes"][0]["x"], layout["shapes"][0]["w"], layout["cards"]), (-20, 300, {"role:CEO": [5, 6]}))
        self.assertTrue(cmd.run(self.root, "rename_section", {"id": "s1", "label": "Crew"})["ok"])
        self.assertEqual((self.root / "context/architecture.csv").read_text(), "group,home\nTeam,Crew\n")
        self.assertEqual(rb.read_layout(self.root)["shapes"][0]["label"], "Crew")

    def test_PAINT_1_styles_and_free_colors_belong_to_the_board(self):
        (self.root / "rail").mkdir()
        (self.root / "rail/styles.csv").write_text("name,value\nBlue,#2f6fdb\n")
        for target, value in (("shape:s1", "Blue"), ("card:x", "#ff0000")):
            self.assertTrue(cmd.run(self.root, "set_color", {"target": target, "value": value})["ok"])
        layout = rb.read_layout(self.root)
        self.assertEqual((layout["colors"], layout["styles"]), ({"shape:s1": "Blue", "card:x": "#ff0000"}, {"Blue": "#2f6fdb"}))
        self.assertTrue(cmd.run(self.root, "set_style", {"name": "Blue", "value": "#000000"})["ok"])
        self.assertEqual(rb.read_layout(self.root)["styles"]["Blue"], "#000000")
        cmd.run(self.root, "set_color", {"target": "card:x", "value": ""})
        self.assertEqual(list(rb.read_layout(self.root)["colors"]), ["shape:s1"])
        for bad in ("red;}", "NoSuchStyle", "#12"):
            self.assertFalse(cmd.run(self.root, "set_color", {"target": "card:x", "value": bad})["ok"])
        self.assertFalse(cmd.run(self.root, "set_style", {"name": "a,b", "value": "#000000"})["ok"])

    def test_CARRY_1_a_section_moves_with_everything_in_it_as_one_step(self):
        cmd.run(self.root, "put_shape", {"id": "s1", "kind": "section", "x": 0, "y": 0, "w": 400, "h": 300, "label": "S"})
        cmd.run(self.root, "put_shape", {"id": "n1", "kind": "note", "x": 10, "y": 10, "w": 80, "h": 80, "label": "hi"})
        out = cmd.run(self.root, "arrange", {"sections": [{"id": "s1", "x": 100, "y": 0, "w": 400, "h": 300}], "cards": [{"card": "c", "x": 120, "y": 5}],
                                             "shapes": [{"id": "n1", "kind": "note", "x": 110, "y": 10, "w": 80, "h": 80, "label": "hi"}]})
        self.assertTrue(out["ok"], out["reason"])
        layout = rb.read_layout(self.root)
        self.assertEqual(sorted((s["id"], s["x"]) for s in layout["shapes"]), [("n1", 110), ("s1", 100)])
        cmd.run(self.root, "undo", {})
        self.assertEqual((rb.read_layout(self.root)["cards"], sorted(s["x"] for s in rb.read_layout(self.root)["shapes"])), ({}, [0, 10]))

    def test_WAKE_1_send_wakes_a_waiting_session_once_with_the_owners_comments(self):
        import threading
        key = comments.add(self.root, "owner", "b:x", "do it #agent")
        comments.add(self.root, "agent-2", "b:y", "from a bot #agent")
        self.assertFalse(comments.status(self.root)["listening"])
        got = io.StringIO()
        waiter = threading.Thread(target=comments.wait, args=(self.root, got, 0.02, 10))
        waiter.start()
        for _ in range(200):
            if comments.status(self.root)["listening"]:
                break
            waiter.join(0.02)
        self.assertTrue(comments.status(self.root)["listening"])
        comments.send(self.root)
        waiter.join(5)
        self.assertFalse(waiter.is_alive())
        self.assertIn(key, got.getvalue())
        self.assertNotIn("from a bot", got.getvalue())
        self.assertFalse(comments.status(self.root)["listening"])
        comments.resolve(self.root, "agent", key, "done it")
        self.assertEqual(comments.status(self.root)["answers"][0]["note"], "done it")
        with self.assertRaises(ValueError):
            comments.send(self.root)

    def test_PIN_1_a_comment_keeps_its_spot_and_a_deleted_one_can_come_back(self):
        key = comments.add(self.root, "owner", "role:CEO", "here #agent", [12.6, -3])
        self.assertEqual(comments.open_(self.root)[0]["at"], [13, -3])
        comments.resolve(self.root, "owner", key, "deleted")
        self.assertEqual(comments.open_(self.root), [])
        comments.restore(self.root, "owner", key)
        self.assertEqual([c["id"] for c in comments.open_(self.root)], [key])
        with self.assertRaises(ValueError):
            comments.add(self.root, "owner", "x", "y", ["a", 1])

    def test_GROUP_1_one_comment_on_several_objects(self):
        comments.add(self.root, "owner", "a", "tidy these #agent", [1, 2], ["block:b", "card:c"])
        self.assertEqual(comments.open_(self.root)[0]["also"], ["block:b", "card:c"])
        comments.append(self.root, "owner", {"moves": "card:c", "to": "card:d"})
        self.assertEqual(comments.open_(self.root)[0]["also"], ["block:b", "card:d"])
        with self.assertRaises(ValueError):
            comments.add(self.root, "owner", "a", "x", None, ["y"] * 61)


if __name__ == "__main__":
    unittest.main()
