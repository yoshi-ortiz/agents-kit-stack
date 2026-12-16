"""The agent context spec: the persona and the method words must stay defined and translatable."""
import csv
import pathlib
import re
import tomllib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[3]
WORDS = ["Splendor", "Stars", "Kaizen", "Dementia", "Rotten food", "Decontamination", "Cyber Yoshi", "Campus", "Campus visit"]


class PersonaTest(unittest.TestCase):
    def test_agent_context_names_the_persona_and_plain_words(self):
        agents = (ROOT / "AGENTS.md").read_text()
        glossary = (ROOT / "GLOSSARY.md").read_text()
        self.assertIn("Cyber Yoshi", agents)
        self.assertIn("repeated breach is rotten food", agents)
        self.assertIn('if change.breach: revert("rotten food")', (ROOT / "skills/suite/babysitting/babysitter.md").read_text())
        self.assertIn("campus visit", agents)
        for word in WORDS:
            entry = re.search(rf"^\*\*{re.escape(word)}\*\*.*?\n(?=\n\*\*|\n##|\Z)", glossary, re.S | re.M)
            self.assertTrue(entry, f"GLOSSARY.md defines no {word}")
            self.assertIn("_Avoid_:", entry.group(0), f"{word} has no _Avoid_ line")
        table = glossary[glossary.index("**Plain words**"):]
        for word in ("splendor", "rotten food", "dementia", "kaizen", "decontamination", "goldfish"):
            self.assertRegex(table, rf"(?i)\|\s*[^|]*{word}[^|]*\|\s*\S", f"no plain word for {word}")

    def test_agents_digest_carries_the_behavioural_model(self):
        """Antigravity injects AGENTS.md but never follows its links: the digest must name every runbook role."""
        agents = (ROOT / "AGENTS.md").read_text()
        runbook = (ROOT / "skills/suite/babysitting/babysitter.md").read_text()
        table = runbook.split("## Roles\n", 1)[1].split("```csv\n", 1)[1].split("```", 1)[0]
        roles = [row["role"] for row in csv.DictReader(table.splitlines())]
        self.assertGreaterEqual(len(roles), 6)
        for role in roles:
            self.assertIn(role.split(" (")[0], agents, f"AGENTS.md digest lacks the role {role}")
        self.assertIn("**Coach an EXEC.**", agents)
        shots = (ROOT / "skills/suite/fat/shots.md").read_text()
        vendors = tomllib.loads((ROOT / "skills/kit/bigbang/vendors.toml").read_text())
        for names in vendors["google"]["names"].values():
            for name in names:
                self.assertIn(name, shots)


if __name__ == "__main__":
    unittest.main()
