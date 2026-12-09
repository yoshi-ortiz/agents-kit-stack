"""The kit's own facts on the map (shipped skills, catalog sources, vendor specs) and the interchangeable casts."""
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import behaviors  # noqa: E402
import refs  # noqa: E402
import runbooks_cmd as cmd  # noqa: E402

PACK = "# Batteries included\n\n| Source | Skills | Tags |\n| --- | --- | --- |\n| <img src=\"x\"> [Matt](https://github.com/m/skills) | all | code, web |\n\n# Domains\n\n| [no](x) | all | y |\n"
VENDORS = '[acme]\nagents = ["bot"]\nnames = { top = ["Big"], mid = ["Mid"], small = ["Tiny"] }\n[roles.ceo]\ntier = "top"\n'


class Facts(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for rel, text in {"skills/kit/PACK.md": PACK, "skills/kit/SKILL.md": "x" * 4000, "skills/kit/bigbang/vendors.toml": VENDORS,
                          "context/architecture.csv": "group,home\nBatteries included,Kit\nShipped skills,Kit\nVendor specs,Kit\n",
                          "context/team.csv": "role,label,under,place,rules\nCEO,,,main,\nCTO,Mine,CEO,main,\n",
                          "context/casts.csv": "role,Campus,Work\nCEO,Director,\nCTO,Builder,Engineer\n",
                          "context/behaviors.csv": "id,group,outcome,when,then,sensor,log,method\n"}.items():
            p = self.root / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text)

    def test_KIT_1_skills_and_vendors_are_read_from_the_kit(self):
        data = behaviors.build(self.root, self.root)
        got = {b["outcome"]: b for b in data["behaviors"]}
        self.assertEqual((got["Matt"]["group"], got["Matt"]["home"], got["Matt"]["when"]), ("Batteries included", "Kit", "tags(code, web)"))
        self.assertEqual(got["Matt"]["head"], "code")
        self.assertNotIn("no", got)
        self.assertEqual((got["kit · ~1.0k tok"]["group"], got["kit · ~1.0k tok"]["level"]), ("Shipped skills", "observed"))
        self.assertEqual(got["acme: Big / Mid / Tiny"]["group"], "Vendor specs")
        self.assertEqual(data["casts"], ["Campus", "Work"])
        self.assertEqual(refs.dangling(self.root), [])

    def test_KIT_2_a_cast_renames_the_team_and_is_one_undo(self):
        self.assertTrue(cmd.run(self.root, "apply_cast", {"cast": "Campus"})["ok"])
        self.assertIn("CEO,Director,", (self.root / "context/team.csv").read_text())
        self.assertTrue(cmd.run(self.root, "undo", {})["ok"])
        self.assertIn("CTO,Mine,", (self.root / "context/team.csv").read_text())
        self.assertFalse(cmd.run(self.root, "apply_cast", {"cast": "nope"})["ok"])


if __name__ == "__main__":
    unittest.main()
