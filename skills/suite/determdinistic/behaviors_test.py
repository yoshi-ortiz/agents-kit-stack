"""Behaviors: one rule per outcome; level and last sighting are derived from the code, the hooks and the logs."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import behaviors  # noqa: E402

CSV = """id,group,outcome,when,then,sensor,log
a,Fix pits,goal_kept,"lap_starts","recover_goal",s/gate.py::run,~/seen.jsonl
b,Fix pits,tree_clean,"commit",refuse_slop,s/slop.py::run,
c,Learning,rule_learned,repeat,promote,s/gone.py::run,
d,EXECs,asks_once,ask,batch,,
e,EXECs,helper_is_not_a_hook,x,y,s/never.py::run,
"""


class Behaviors(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root, self.home = Path(tmp.name) / "repo", Path(tmp.name) / "home"
        files = {"context/behaviors.csv": CSV, "s/gate.py": "def run():\n    pass\n", "s/slop.py": "def run():\n    pass\n",
                 ".git/hooks/pre-commit": "#!/bin/sh\n# gone.py\npython3 s/slop.py\n",
                 ".git/hooks/helper.py": "python3 s/never.py\n", "s/never.py": "def run():\n    pass\n",
                 "context/coverage.csv": "id,kind,name,scope,observable,evidence,words,note\nrole:CEO,role,CEO,other,none,,,\n",
                 "context/architecture.csv": "group,home\nPhysical goods,Kit\nTeam,Team\n",
                 "context/domains.csv": "sector,craft,convention,manifests\nPhysical goods,fabrication,*.dxf,cad\nSoftware,apps,Package.swift,\n",
                 "context/team.csv": "role,under,place,rules\nCEO,,main,a\n",
                 "../next/part.dxf": "x",
                 "skills/kit/domains/cad.toml": 'name = "cad"\nsummary = "Parts"\n'}
        for rel, text in files.items():
            p = self.root / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text)
        (self.home / ".claude").mkdir(parents=True)
        (self.home / ".claude/settings.json").write_text(json.dumps({"hooks": {"Stop": [{"hooks": [{"command": "python3 s/gate.py"}]}]}}))
        (self.home / "seen.jsonl").write_text("{}\n{}\n")

    def test_BEHAVE_1_level_and_sightings_are_derived(self):
        got = {b["id"]: b for b in behaviors.build(self.root, self.home)["behaviors"]}
        self.assertEqual({k: b["level"] for k, b in got.items()},
                         {"a": "hooked", "b": "hooked", "c": "broken", "d": "written", "e": "observed", "domain:fabrication": "written", "domain:apps": "written", "role:CEO": "written"})
        self.assertEqual(got["a"]["seen"]["rows"], 2)
        self.assertIsNone(got["b"]["seen"])
        fab = got["domain:fabrication"]
        self.assertEqual((fab["group"], fab["home"], fab["outcome"], fab["repos"]), ("Physical goods", "Kit", "fabrication", ["next"]))
        self.assertEqual((got["role:CEO"]["group"], got["role:CEO"]["home"], got["role:CEO"]["rules"]), ("Team", "Team", ["a"]))
        self.assertEqual(got["a"]["home"], "Team")


if __name__ == "__main__":
    unittest.main()
