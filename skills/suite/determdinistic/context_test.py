import importlib.util
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
spec = importlib.util.spec_from_file_location("context", HERE / "context.py")
C = importlib.util.module_from_spec(spec)
sys.modules["context"] = C
spec.loader.exec_module(C)

RAIL = """
[context]
root = "AGENTS.md"
depth = 2
files = ["AGENTS.md", "skills/*/SKILL.md"]
words = "words.csv"
glossary = "GLOSSARY.md"
[context.max_lines]
"skills/*/SKILL.md" = 12
"""
SKILL = """---
name: sketch
description: Sketch the next frontier with the owner.
---

# Sketch

## Frontier
"""


class ContextTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.write("guardrail.toml", RAIL)
        self.write("AGENTS.md", "# Lab\n\nThe [sketch](skills/sketch/SKILL.md) step.\n")
        self.write("GLOSSARY.md", "**Frontier**:\nthe next tickets.\n")
        self.write("skills/sketch/SKILL.md", SKILL)
        self.write("words.csv", "file,window,word,kind\nskills/sketch/SKILL.md,description,frontier,term\n")

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, rel, text):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(textwrap.dedent(text))

    def fails(self):
        return [f"{where}: {what}" for where, what in C.check(self.root)[0]]

    def test_fixture_holds(self):
        self.assertEqual([], self.fails())

    def test_REF_1_this_lab_holds(self):
        fails, facts, _ = C.check(ROOT)
        self.assertEqual([], fails)
        self.assertGreater(facts["words"], 0)

    def test_REF_2_missing_target_or_heading_fails(self):
        self.write("AGENTS.md", "# Lab\n\n[sketch](skills/sketch/SKILL.md#frontier) [gone](GONE.md) "
                                "[bad](skills/sketch/SKILL.md#nowhere)\n")
        fails = self.fails()
        self.assertTrue(any("AGENTS.md:3" in f and "GONE.md" in f for f in fails), fails)
        self.assertTrue(any("#nowhere" in f for f in fails), fails)
        self.assertFalse(any("#frontier" in f for f in fails), fails)

    def test_REF_2_links_inside_code_are_not_followed(self):
        self.write("AGENTS.md", "# Lab\n\n[sketch](skills/sketch/SKILL.md) `[x](GONE.md)`\n\n```\n[y](GONE.md)\n```\n")
        self.assertEqual([], self.fails())

    def test_REF_16_cover_fails_an_indexed_file_with_no_leading_word(self):
        self.assertEqual([], self.fails())  # without `cover`, AGENTS.md may go unworded
        self.write("guardrail.toml", RAIL.replace('words = "words.csv"', 'words = "words.csv"\ncover = true'))
        self.assertIn("AGENTS.md: declares no leading word", self.fails())
        self.write("words.csv", "file,window,word,kind\nAGENTS.md,head:4,Lab,pretrained\n"
                                "skills/sketch/SKILL.md,description,frontier,term\n")
        self.assertEqual([], self.fails())

    def test_CTX_7_a_disregarded_folder_is_not_indexed_followed_or_required(self):
        import tempfile as tf
        with tf.TemporaryDirectory() as d:
            root = Path(d).resolve()
            (root / "chaos").mkdir()
            (root / "AGENTS.md").write_text("LAB [old](chaos/a.md)\n")
            (root / "chaos/a.md").write_text("[gone](missing.md)\n")
            (root / "words.csv").write_text("file,window,word,kind\nAGENTS.md,head:1,LAB,pretrained\nchaos/a.md,head:1,nothing,pretrained\n")
            (root / "guardrail.toml").write_text('[context]\nfiles = ["*.md", "chaos/*.md"]\nwords = "words.csv"\ncover = true\ndisregard = ["chaos"]\n')
            self.assertEqual(C.check(root)[0], [])

    def test_CTX_8_a_curated_file_cannot_cite_a_disregarded_folder(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d).resolve()
            (root / "chaos").mkdir()
            (root / "chaos/a.md").write_text("old\n")
            (root / "AGENTS.md").write_text("LAB [old](chaos/a.md)\n")
            (root / "guardrail.toml").write_text('[context]\nfiles = ["AGENTS.md"]\ndisregard = ["chaos"]\ncurated = ["AGENTS.md"]\n')
            self.assertEqual([what for _, what in C.check(root)[0]], ["cites chaos/a.md, a disregarded folder"])

    def test_REF_3_unreached_indexed_file_fails(self):
        self.write("skills/build/SKILL.md", "---\nname: build\ndescription: Build.\n---\n")
        self.assertIn("skills/build/SKILL.md: unreached from AGENTS.md (max 2)", self.fails())

    def test_REF_4_dropped_leading_word_fails(self):
        self.write("skills/sketch/SKILL.md", SKILL.replace("next frontier", "next part"))
        self.assertIn("skills/sketch/SKILL.md: leading word 'frontier' missing from its description", self.fails())

    def test_REF_4_head_window_counts_body_lines(self):
        self.write("words.csv", "file,window,word,kind\nAGENTS.md,head:1,sketch,pretrained\n")
        self.assertIn("AGENTS.md: leading word 'sketch' missing from its head:1", self.fails())

    def test_REF_5_term_missing_from_glossary_fails(self):
        self.write("GLOSSARY.md", "**Goliath**:\na big goal.\n")
        self.assertIn("words.csv: 'frontier' is not a GLOSSARY.md term", self.fails())

    def test_REF_6_skill_past_its_cap_fails(self):
        self.write("skills/sketch/SKILL.md", SKILL + "line\n" * 10)
        self.assertTrue(any(f.startswith("skills/sketch/SKILL.md: ") and "cap 12" in f for f in self.fails()))

    def test_REF_7_csv_row_wider_than_header_fails(self):
        self.write("skills/sketch/SKILL.md", SKILL + "\n```csv\nload,when\na,b,c\n```\n")
        self.assertIn("skills/sketch/SKILL.md:12: csv row has 3 cells, header has 2", self.fails())

    def test_globs_keep_star_inside_one_segment(self):
        self.assertTrue(C.matches("skills/sketch/SKILL.md", "skills/*/SKILL.md"))
        self.assertFalse(C.matches("skills/suite/rehearsal/SKILL.md", "skills/*/SKILL.md"))
        self.assertTrue(C.matches("skills/suite/a/b.md", "skills/**/b.md"))


if __name__ == "__main__":
    unittest.main()
