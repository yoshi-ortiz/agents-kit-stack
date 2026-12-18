"""slangleak_test: an internal word in end-user text is flagged with its plain word; the check reads, prints and exits 0."""
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import slangleak  # noqa: E402

GLOSSARY = """# G

**Plain words**:
Intro.

| Internal word | Plain word for the end user |
| --- | --- |
| Goliath | the big goal |
| quantum jump cure | starting fresh on a clean rail |
| cook | a work item to build |
| Pareto walk (*curve) | a key acceptance check |

### Codex chat glossary
| LAB term | Say |
| --- | --- |
| other | ignored |
"""


class SlangLeak(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = Path(tmp.name)
        (self.d / "GLOSSARY.md").write_text(GLOSSARY)
        (self.d / "releases").mkdir()

    def run_check(self):
        lines = []
        rc = slangleak.main(["--root", str(self.d)], out=lines.append)
        return rc, "\n".join(lines)

    def test_SLANG_1_a_readme_line_with_goliath_is_flagged_with_its_plain_word(self):
        (self.d / "README.md").write_text("# App\n\nThis tool defeats the Goliath for you.\n")
        rc, text = self.run_check()
        self.assertEqual(rc, 0)
        self.assertIn("README.md:3: Goliath -> the big goal", text)

    def test_SLANG_2_release_files_are_scanned_and_multiword_terms_match(self):
        (self.d / "releases/v1.md").write_text("Run the quantum jump cure first.\n")
        self.assertIn("releases/v1.md:1: quantum jump cure -> starting fresh on a clean rail", self.run_check()[1])

    def test_SLANG_3_an_everyday_word_is_not_flagged_but_the_bold_slang_is(self):
        (self.d / "README.md").write_text("I like to cook dinner.\nUse **cook** to declare it.\n")
        text = self.run_check()[1]
        self.assertNotIn("README.md:1", text)
        self.assertIn("README.md:2: cook -> a work item to build", text)

    def test_SLANG_4_a_clean_file_reports_zero_and_the_exit_is_always_zero(self):
        (self.d / "README.md").write_text("Plain text only.\n")
        rc, text = self.run_check()
        self.assertEqual(rc, 0)
        self.assertIn("slangleak: 0 internal words", text)

    def test_SLANG_5_no_glossary_table_still_exits_zero(self):
        (self.d / "GLOSSARY.md").write_text("# nothing\n")
        self.assertEqual(self.run_check()[0], 0)

    def test_SLANG_6_a_three_column_table_uses_the_first_word_and_the_plain_last_column(self):
        (self.d / "GLOSSARY.md").write_text(GLOSSARY.replace("| Internal word | Plain word for the end user |\n| --- | --- |\n| Goliath | the big goal |",
                                                              "| Internal word | Technical word | Plain word for the end user |\n| --- | --- | --- |\n| Goliath | none | the big goal |"))
        (self.d / "README.md").write_text("Beat the Goliath.\n")
        self.assertIn("README.md:1: Goliath -> the big goal", self.run_check()[1])


if __name__ == "__main__":
    unittest.main()
