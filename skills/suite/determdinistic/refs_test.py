"""No rename or delete may leave a pointer to something that is gone."""
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import behaviors  # noqa: E402
import comments  # noqa: E402
import refs  # noqa: E402
import runbooks_cmd as cmd  # noqa: E402

FILES = {
    "skills/suite/a.md": "# A\n\n## One\n\nTrigger: x.\n\nDone when y.\n",
    "skills/suite/b.md": "# B\n\n## Two\n\nTrigger: x.\n\nDone when y.\n",
    "context/behaviors.csv": "id,group,outcome,when,then,sensor,log,method\nr,Fix pits: old,o,w,t,,,a--one\n",
    "context/domains.csv": "sector,craft,convention,manifests\nSoftware,apps,x,\n",
    "context/team.csv": "role,label,under,place,rules\nCEO,,,main,r\nCTO,,CEO,main,\n",
    "context/blocks.csv": "id,kind,name,text,to\nk1,gate,G,,a--one k2\nk2,spec,S,,\n",
    "context/architecture.csv": "group,home\nSoftware,Kit\nFix pits: old,Fix\n",
    "context/coverage.csv": "id,kind,name,scope,observable,evidence,words,note\n",
    "rail/styles.csv": "name,value\nBlue,#000000\n",
}


class Refs(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for rel, text in FILES.items():
            p = self.root / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text)
        for n, a in (("place_card", {"card": "Software", "x": 1, "y": 2}), ("place_card", {"card": "block:k2", "x": 1, "y": 2}),
                     ("set_color", {"target": "card:Software", "value": "Blue"}), ("set_color", {"target": "block:k2", "value": "Blue"}),
                     ("set_color", {"target": "r:b", "value": "Blue"}), ("place", {"items": [{"runbook": "b", "x": 0, "y": 0}]})):
            self.run_(n, a)
        for target in ("a--one", "Software", "domain:apps"):
            comments.add(self.root, "owner", target, "on " + target)

    def run_(self, name, args):
        out = cmd.run(self.root, name, args)
        self.assertTrue(out["ok"], f"{name} {args}: {out['reason']}")
        self.assertEqual(refs.dangling(self.root), [], f"after {name} {args}")

    def targets(self):
        return sorted(c["target"] for c in comments.open_(self.root))

    def test_REFS_1_every_rename_moves_every_pointer(self):
        self.run_("rename_method", {"method": "a--one", "name": "Step #1 (CI/CD).."})
        key = "a--step-1-cicd"
        self.assertIn(key, self.targets())
        self.assertIn(key, (self.root / "context/blocks.csv").read_text())
        self.run_("move_method", {"method": key, "runbook": "b", "after": ""})
        self.assertIn("b--step-1-cicd", self.targets())
        self.run_("rename_group", {"group": "Software", "name": "Code"})
        self.run_("edit_row", {"table": "domains", "key": "apps", "field": "craft", "value": "games"})
        self.assertEqual(self.targets(), ["Code", "b--step-1-cicd", "domain:games"])
        self.assertIn("card:Code", (self.root / "rail/runbooks.layout.csv").read_text())
        self.assertTrue(cmd.run(self.root, "undo", {})["ok"])
        self.assertIn("domain:apps", self.targets())

    def test_REFS_2_every_delete_takes_its_pointers_along(self):
        self.run_("delete_method", {"method": "a--one"})
        self.run_("delete_row", {"table": "blocks", "key": "k2"})
        self.run_("delete_runbook", {"runbook": "b"})
        self.run_("delete_row", {"table": "behaviors", "key": "r"})

    def test_REFS_3_a_role_shows_a_new_name_and_keeps_its_identity(self):
        self.run_("edit_row", {"table": "team", "key": "CEO", "field": "label", "value": "Boss (human)"})
        got = {b["id"]: b for b in behaviors.build(self.root, self.root)["behaviors"]}
        self.assertEqual((got["role:CEO"]["outcome"], got["role:CEO"]["role"], got["role:CTO"]["under"]), ("Boss (human)", "CEO", "CEO"))

    def test_REFS_4_only_what_would_break_the_file_is_refused(self):
        for name in ("[x]", "a`b", "two\nlines", "—"):
            self.assertFalse(cmd.run(self.root, "rename_method", {"method": "a--one", "name": name})["ok"], name)


if __name__ == "__main__":
    unittest.main()
