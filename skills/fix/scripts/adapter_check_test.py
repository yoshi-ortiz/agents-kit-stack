import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import adapter_check as ac  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]


class AdapterCheck(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.r = Path(tmp.name)
        (self.r / "AGENTS.md").write_text("# A\n\nThe Super Human is the owner.\n")

    def row(self, **kw):
        base = {"host": "h", "instruction_file": "AGENTS.md", "imports": "raw", "size_cap_kib": "32", "hook_file": "", "relay": "unmeasured", "verified": "declared"}
        return {**base, **kw}

    def test_ADAPT_1_a_raw_host_must_hold_the_super_human_in_the_file_itself_under_its_size_cap(self):
        self.assertTrue(ac.check(self.row(), self.r)[0])
        (self.r / "AGENTS.md").write_text("@elsewhere.md\n")
        self.assertFalse(ac.check(self.row(), self.r)[0])
        (self.r / "AGENTS.md").write_text("The Super Human is the owner.\n" + "x" * 33000)
        self.assertIn("over", ac.check(self.row(), self.r)[1])

    def test_ADAPT_2_a_host_that_expands_imports_reaches_the_super_human_through_them(self):
        (self.r / "GEMINI.md").write_text("@AGENTS.md\n")
        self.assertTrue(ac.check(self.row(host="g", instruction_file="GEMINI.md", imports="expand", size_cap_kib=""), self.r)[0])

    def test_ADAPT_3_a_missing_instruction_file_or_hook_file_is_named(self):
        self.assertIn("CLAUDE.md", ac.check(self.row(instruction_file="CLAUDE.md"), self.r)[1])
        self.assertIn("hooks.json", ac.check(self.row(hook_file=".codex/hooks.json"), self.r)[1])

    def test_ADAPT_4_the_repo_table_holds_for_every_host_it_names_and_marks_what_is_only_declared(self):
        rows = ac.rows(ROOT / "skills/kit/specs/vendors/adapters.csv")
        self.assertGreaterEqual(len(rows), 4)
        for row in rows:
            ok, why = ac.check(row, ROOT)
            self.assertTrue(ok, f"{row['host']}: {why}")
        self.assertIn("declared", {r["verified"] for r in rows})  # nothing is called verified that no probe or transcript showed


if __name__ == "__main__":
    unittest.main()
