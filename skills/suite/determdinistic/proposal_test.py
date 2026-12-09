"""A proposed upgrade: previewed on a copy, applied only when accepted (as one Undo), gone when rejected."""
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import proposal  # noqa: E402
import runbooks as rb  # noqa: E402
import runbooks_cmd as cmd  # noqa: E402

STEPS = [["place_card", {"card": "role:CEO", "x": 10, "y": 20}], ["rename_method", {"method": "a--one", "name": "Two"}]]


class Proposal(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "skills/suite").mkdir(parents=True)
        (self.root / "skills/suite/a.md").write_text("# A\n\n## One\n")

    def book(self, root):
        return (Path(root) / "skills/suite/a.md").read_text()

    def test_PROP_1_preview_changes_a_copy_only(self):
        proposal.propose(self.root, "move and rename", STEPS)
        self.assertEqual(proposal.pending(self.root)["note"], "move and rename")
        copy = proposal.preview(self.root)
        self.assertIn("## Two", self.book(copy))
        self.assertEqual(rb.read_layout(copy)["cards"], {"role:CEO": [10, 20]})
        self.assertIn("## One", self.book(self.root))
        self.assertEqual(rb.read_layout(self.root)["cards"], {})

    def test_PROP_2_accept_applies_all_as_one_undo(self):
        proposal.propose(self.root, "x", STEPS)
        self.assertTrue(proposal.accept(self.root)["ok"])
        self.assertIn("## Two", self.book(self.root))
        self.assertIsNone(proposal.pending(self.root))
        self.assertTrue(cmd.run(self.root, "undo", {})["ok"])
        self.assertEqual((self.book(self.root), rb.read_layout(self.root)["cards"]), ("# A\n\n## One\n", {}))

    def test_PROP_3_reject_leaves_nothing_and_a_bad_step_is_never_saved(self):
        proposal.propose(self.root, "x", STEPS)
        proposal.reject(self.root)
        self.assertIsNone(proposal.pending(self.root))
        self.assertIn("## One", self.book(self.root))
        for bad in ([["rename_method", {"method": "a--nope", "name": "Z"}]], [["batch", {"steps": []}]], []):
            with self.assertRaises(ValueError):
                proposal.propose(self.root, "x", bad)
        self.assertIsNone(proposal.pending(self.root))

    def test_PROP_4_an_outdated_proposal_applies_nothing(self):
        proposal.propose(self.root, "x", STEPS)
        (self.root / "skills/suite/a.md").write_text("# A\n\n## Other\n")
        self.assertFalse(proposal.accept(self.root)["ok"])
        self.assertEqual(rb.read_layout(self.root)["cards"], {})
        self.assertIsNotNone(proposal.pending(self.root))

    def test_PROP_5_the_owners_edit_in_after_joins_the_proposal_and_lands_on_accept(self):
        proposal.propose(self.root, "x", STEPS)
        out = proposal.amend(self.root, "place_card", {"card": "role:CEO", "x": 300, "y": 400})  # moves the card the proposal placed
        self.assertTrue(out["ok"], out)
        self.assertEqual(rb.read_layout(proposal.preview(self.root))["cards"], {"role:CEO": [300, 400]})  # After shows it
        self.assertEqual(rb.read_layout(self.root)["cards"], {})                                        # your board waits for the tick
        self.assertTrue(proposal.accept(self.root)["ok"])
        self.assertEqual(rb.read_layout(self.root)["cards"], {"role:CEO": [300, 400]})

    def test_PROP_5_a_refused_amend_changes_nothing_and_says_why(self):
        proposal.propose(self.root, "x", STEPS)
        before = proposal.pending(self.root)
        out = proposal.amend(self.root, "rename_method", {"method": "a--nope", "name": "Z"})
        self.assertFalse(out["ok"])
        self.assertTrue(out["reason"])
        self.assertEqual(proposal.pending(self.root), before)
        self.assertFalse(proposal.amend(self.root, "undo", {})["ok"])  # undo belongs to your board
        proposal.reject(self.root)
        self.assertFalse(proposal.amend(self.root, "place_card", {"card": "role:CEO", "x": 1, "y": 2})["ok"])  # nothing to amend

    def test_PROP_5_a_new_proposal_from_the_agent_keeps_what_the_owner_amended(self):
        proposal.propose(self.root, "x", STEPS)
        proposal.amend(self.root, "place_card", {"card": "role:CTO", "x": 5, "y": 6})
        proposal.propose(self.root, "x again", STEPS)
        layout = rb.read_layout(proposal.preview(self.root))["cards"]
        self.assertEqual(layout.get("role:CTO"), [5, 6])
        self.assertEqual(proposal.pending(self.root)["note"], "x again")

    def test_PROP_6_two_writers_at_once_lose_no_edit_and_no_reader_loses_its_folder(self):
        import threading
        proposal.propose(self.root, "x", STEPS)
        errors, seen = [], []

        def amend(i):
            try:
                self.assertTrue(proposal.amend(self.root, "place_card", {"card": f"role:C{i}", "x": i, "y": i})["ok"])
            except Exception as e:  # noqa: BLE001
                errors.append(e)

        def read():
            try:
                folder = proposal.preview(self.root)
                seen.append(folder)
                self.assertTrue((Path(folder) / "skills/suite/a.md").is_file())  # a reader's copy is never deleted under it
                rb.read_layout(folder)
            except Exception as e:  # noqa: BLE001
                errors.append(e)

        threads = [threading.Thread(target=amend, args=(i,)) for i in range(8)] + [threading.Thread(target=read) for _ in range(16)]
        for th in threads:
            th.start()
        for th in threads:
            th.join()
        self.assertEqual(errors, [])
        self.assertEqual(len(proposal.pending(self.root)["amends"]), 8)  # every edit survived
        self.assertEqual(len(rb.read_layout(proposal.preview(self.root))["cards"]), 9)  # the proposal's own card and the eight

    def test_PROP_7_undo_and_redo_walk_your_edits_in_after_and_never_the_agents_steps(self):
        proposal.propose(self.root, "x", STEPS)
        proposal.amend(self.root, "place_card", {"card": "role:CEO", "x": 1, "y": 1})
        proposal.amend(self.root, "place_card", {"card": "role:CEO", "x": 2, "y": 2})
        cards = lambda: rb.read_layout(proposal.preview(self.root))["cards"]  # noqa: E731
        self.assertTrue(proposal.undo_amend(self.root)["ok"])
        self.assertEqual(cards(), {"role:CEO": [1, 1]})
        self.assertTrue(proposal.redo_amend(self.root)["ok"])
        self.assertEqual(cards(), {"role:CEO": [2, 2]})
        proposal.undo_amend(self.root)
        proposal.amend(self.root, "place_card", {"card": "role:CEO", "x": 9, "y": 9})  # a new edit ends the redo trail
        self.assertFalse(proposal.redo_amend(self.root)["ok"])
        proposal.undo_amend(self.root)
        proposal.undo_amend(self.root)
        self.assertEqual(cards(), {"role:CEO": [10, 20]})  # the agent's own step is left alone
        out = proposal.undo_amend(self.root)
        self.assertFalse(out["ok"])
        self.assertIn("nothing", out["reason"])

    def test_PROP_8_a_proposal_your_edits_made_stale_says_so_once_and_does_not_rebuild_each_look(self):
        proposal.propose(self.root, "x", STEPS)
        (self.root / "skills/suite/a.md").write_text("# A\n\n## Other\n")  # you renamed what the proposal renames
        for _ in range(3):
            with self.assertRaises(ValueError):
                proposal.preview(self.root)
        self.assertIn("a--one", proposal.stale(self.root))  # names the method that is gone
        (self.root / "skills/suite/a.md").write_text("# A\n\n## One\n")
        self.assertIn("## Two", (Path(proposal.preview(self.root)) / "skills/suite/a.md").read_text())  # fits again: no longer stale
        self.assertEqual(proposal.stale(self.root), "")


if __name__ == "__main__":
    unittest.main()
