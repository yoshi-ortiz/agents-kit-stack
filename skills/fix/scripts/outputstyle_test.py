"""outputstyle_test: the owner's reply format lives in the harness (BEH-11): the style file and the project setting both exist."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
STYLE = ROOT / ".claude/output-styles/owner-solution.md"


class OwnerStyle(unittest.TestCase):
    def test_STYLE_1_the_project_style_file_declares_name_description_and_keeps_coding_instructions(self):
        front = re.match(r"---\n(.*?)\n---\n", STYLE.read_text(), re.S).group(1)
        fields = dict(l.split(": ", 1) for l in front.splitlines())
        self.assertEqual(fields["name"], "owner-solution")
        self.assertTrue(fields["description"])
        self.assertEqual(fields["keep-coding-instructions"], "true")

    def test_STYLE_2_the_project_settings_select_it(self):
        self.assertEqual(json.loads((ROOT / ".claude/settings.json").read_text()).get("outputStyle"), "owner-solution")

    def test_STYLE_3_the_body_carries_the_formats_of_ADR_003(self):
        body = STYLE.read_text()
        for word in ("Raíz", "Stretch", "Overkill", "backlog", "burndown", "botón presidencial", "idioma", "TLDR", "ADR-003"):
            self.assertIn(word, body)

    def test_STYLE_4_root_and_scope_are_one_row(self):
        self.assertNotIn("**Scope:**", STYLE.read_text())


if __name__ == "__main__":
    unittest.main()
