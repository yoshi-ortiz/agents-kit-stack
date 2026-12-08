"""The context map: every word and rule the project defines, with the strongest evidence it can show, and no more."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import context_map  # noqa: E402

GLOSSARY = """# G

## Value

**Dementia**:
Losing the **Goliath** across **shots**.
_Avoid_: forgetting

**Goliath**:
An owner goal.

## People

**Persona**:
A role.

**Rail**:
A rule enforced by code.

**Splendor**:
The ideal.

**Shot**:
One run.
"""
CSV = """id,kind,name,scope,observable,evidence,words,note
term:Dementia,term,Dementia,observer,finding,skills/fix/scripts/watch.py::findings,,
term:Rail,term,Rail,other,audit,skills/fix/scripts/railgate.py::main,,
term:Splendor,term,Splendor,other,audit,skills/fix/scripts/gone.py::Splendor,,
term:Persona,term,Persona,other,none,,,nothing checks it
"""


class ContextMap(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "repo"
        self.home = Path(tmp.name) / "home"
        for rel, text in {"GLOSSARY.md": GLOSSARY, "context/coverage.csv": CSV, "skills/fix/scripts/watch.py": "def findings():\n    pass\n",
                          "skills/fix/scripts/railgate.py": "def main():\n    pass\n",
                          "skills/suite/a.md": "# A\n\n## One\n\nTrigger: dementia shows.\n\nDone when ok.\n",
                          "context/contracts.md": "| Contract | Rule | Check | Breach |\n| --- | --- | --- | --- |\n| Splendor | tidy | `t` | x |\n"}.items():
            p = self.root / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text)
        (self.home / ".claude").mkdir(parents=True)
        (self.home / ".claude/settings.json").write_text(json.dumps({"hooks": {"Stop": [{"hooks": [{"command": "python3 /x/scripts/railgate.py brief"}]}]}}))

    def get(self):
        return {c["name"]: c for c in context_map.build(self.root, self.home)["concepts"]}

    def test_CONTEXT_1_every_glossary_word_is_there_with_its_meaning_section_and_links(self):
        c = self.get()
        self.assertEqual(sorted(c), ["Dementia", "Goliath", "Persona", "Rail", "Shot", "Splendor"])
        d = c["Dementia"]
        self.assertEqual((d["section"], d["avoid"], sorted(d["related"])), ("Value", "forgetting", ["term:Goliath", "term:Shot"]))
        self.assertEqual(d["used_in"], ["a--one"])
        self.assertEqual(c["Splendor"]["contracts"], ["Splendor"])

    def test_CONTEXT_2_the_level_never_exceeds_the_evidence(self):
        c = self.get()
        self.assertEqual({n: x["level"] for n, x in c.items()},
                         {"Rail": "hooked", "Dementia": "observed", "Persona": "written", "Goliath": "written", "Shot": "written", "Splendor": "broken"})
        self.assertIn("gone.py", c["Splendor"]["evidence"])
        (self.home / ".claude/settings.json").unlink()
        self.assertEqual(self.get()["Rail"]["level"], "observed")


if __name__ == "__main__":
    unittest.main()
