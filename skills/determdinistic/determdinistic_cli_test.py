"""determdinistic.py as the agents run it: a subprocess on a file, judged by stdout and exit code."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("determdinistic.py")
ROOT = Path(__file__).resolve().parents[3]  # the project root, where determdinistic.py is the context CLI
DOC = "# Doc\n\n- Status:   Open\n- **Owner:** yoshi\n\n| Item | Qty |\n| --- | --- |\n| a | 2 |\n| b | 3.5 |\n\n1. one\n2. two\n"
CLEAN = "# Doc\n\n- **Status:** Open\n"


class CliTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)

    def write(self, name, text):
        path = self.dir / name
        path.write_text(text)
        return str(path)

    def run_cli(self, *args):
        # cwd is neither the skill nor the document: the skill is run by absolute path
        return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True, cwd="/")

    def test_help_names_every_mode(self):
        for mode in ((), ("query",), ("tickets",)):
            result = self.run_cli(*mode, "--help")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("usage:", result.stdout)

    def test_audit_prints_json_and_fails_on_a_diagnostic(self):
        path = self.write("a.md", DOC)
        result = self.run_cli(path)
        self.assertEqual(result.returncode, 1)
        data = json.loads(result.stdout)
        self.assertEqual(data["sections"][1]["values"], {"Status": "Open", "Owner": "yoshi"})
        self.assertEqual([d["code"] for d in data["diagnostics"]], ["field_format"])

    def test_a_clean_document_audits_to_exit_zero(self):
        result = self.run_cli(self.write("clean.md", CLEAN))
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertEqual(json.loads(result.stdout)["diagnostics"], [])

    def test_fix_prints_normalized_markdown_and_leaves_the_source(self):
        path = self.write("a.md", DOC)
        result = self.run_cli(path, "--fix")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("- **Status:** Open\n", result.stdout)
        self.assertEqual(Path(path).read_text(), DOC)

    def test_sum_and_count_report_and_expect_sets_the_exit_code(self):
        path = self.write("a.md", DOC)
        self.assertEqual(json.loads(self.run_cli(path, "--sum", "6", "Qty").stdout), {"actual": "5.5"})
        self.assertEqual(json.loads(self.run_cli(path, "--count-ol", "11").stdout), {"actual": 2})
        match = self.run_cli(path, "--sum", "6", "Qty", "--expect", "5.5")
        self.assertEqual((match.returncode, json.loads(match.stdout)["matches"]), (0, True))
        miss = self.run_cli(path, "--sum", "6", "Qty", "--expect", "9")
        self.assertEqual((miss.returncode, json.loads(miss.stdout)["matches"]), (1, False))

    def test_a_missing_file_is_exit_two_with_the_reason(self):
        result = self.run_cli(str(self.dir / "missing.md"))
        self.assertEqual(result.returncode, 2)
        self.assertIn("No such file", result.stderr + result.stdout)

    def test_tickets_index_ids_fields_and_links(self):
        path = self.write("t.md", "- ENG-1 · req: R1\n- ENG-2 · req: R1, R2\n")
        result = self.run_cli("tickets", path, "--pattern", "ENG-[0-9]+")
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual([t["id"] for t in data["tickets"]], ["ENG-1", "ENG-2"])
        self.assertEqual(data["tickets"][1]["fields"], {"req": "R1, R2"})

    def test_tickets_require_reports_a_missing_field(self):
        path = self.write("t.md", "- ENG-1 · Status: live\n- ENG-2 · entry: x\n")
        result = self.run_cli("tickets", path, "--pattern", "ENG-[0-9]+", "--require", "status")
        found = json.loads(result.stdout)["diagnostics"]
        self.assertEqual([(d["line"], d["code"], d["key"]) for d in found], [(2, "missing_field", "status")])


class ProjectContextTests(unittest.TestCase):
    """The project-root determdinistic.py: tests the structured and indexed context, exit code is the verdict."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / "guardrail.toml").write_text('roadmap = "TODO.md"\n')

    def project(self, roadmap, agents=None):
        (self.root / "TODO.md").write_text(roadmap)
        if agents is not None:
            (self.root / "AGENTS.md").write_text(agents)

    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(ROOT / "determdinistic.py"), "--root", str(self.root), *args],
                              capture_output=True, text=True, cwd="/")

    def test_this_project_holds(self):
        result = subprocess.run([sys.executable, str(ROOT / "determdinistic.py")], capture_output=True, text=True, cwd="/")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("indexed", result.stdout)

    def test_a_sound_roadmap_exits_zero_and_counts_its_index(self):
        self.project("## Epic: E-1 · name\nOrder: E-2, E-3\n- E-2 · entry: a · visible: b\n- E-3 · entry: c · visible: d\n")
        result = self.run_cli()
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertEqual(json.loads(self.run_cli("--json").stdout)["tickets"], 3)

    def test_each_break_is_a_named_fail(self):
        self.project("## Epic: E-1 · name\nOrder: E-2, E-9\n- E-2 · entry: a\n- E-2 · entry: c · visible: d\n",
                     "<!-- bigbang:index -->\n- [gone](gone.md) — x\n<!-- /bigbang:index -->\n")
        result = self.run_cli()
        self.assertEqual(result.returncode, 1)
        for part in ("duplicate ticket E-2", "E-2 lacks visible", "names E-9, which is not indexed",
                     "AGENTS.md index points at gone.md"):
            self.assertIn(part, result.stdout)

    def test_a_missing_roadmap_fails(self):
        result = self.run_cli()
        self.assertEqual(result.returncode, 1)
        self.assertIn("TODO.md missing", result.stdout)


if __name__ == "__main__":
    unittest.main()
