"""The agent context spec: the persona and the method words must stay defined and translatable."""
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[3]
WORDS = ["Splendor", "Stars", "Kaizen", "Dementia", "Rotten food", "Decontamination", "Cyber Yoshi", "Campus", "Campus visit"]


class PersonaTest(unittest.TestCase):
    def test_agent_context_names_the_persona_and_plain_words(self):
        agents = (ROOT / "AGENTS.md").read_text()
        glossary = (ROOT / "GLOSSARY.md").read_text()
        self.assertIn("Cyber Yoshi", agents)
        self.assertIn("Rotten food blocks", agents)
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
        runbook = (ROOT / "skills/suite/babysitter.md").read_text()
        model = runbook.split("## Behavioural model", 1)[1].split("\n## ", 1)[0]
        roles = re.findall(r"^\| ([A-Z][^|]*?) \| (?!---)", model, re.M)
        self.assertGreaterEqual(len(roles), 5)
        for role in roles:
            if role != "Role":
                self.assertIn(role.split(" (")[0], agents, f"AGENTS.md digest lacks the role {role}")
        self.assertIn("**Coach an EXEC.**", agents)
        for name in ("Gemini 4 Neon", "Gemini 4 Carbon", "Gemini 3.8 Flash"):
            self.assertIn(name, agents)
            self.assertIn(name, runbook)


if __name__ == "__main__":
    unittest.main()
