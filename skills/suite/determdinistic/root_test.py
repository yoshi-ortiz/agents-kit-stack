"""The project-root determdinistic.py: gates over the structured and indexed context, exit code the verdict."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "determdinistic.py"
GOOD = "## Epic: E-1 · name\nOrder: E-2\n- E-2 · entry: a · visible: b\n"


class RootCliTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.write("guardrail.toml", 'roadmap = "TODO.md"\n[context]\nroot = "AGENTS.md"\nfiles = ["*.md"]\n')
        self.write("AGENTS.md", "# Index\n\n[todo](TODO.md)\n")
        self.write("TODO.md", GOOD)

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def run_cli(self, *args, root=True):
        return subprocess.run([sys.executable, str(SCRIPT), *args, *(["--root", str(self.root)] if root else [])],
                              capture_output=True, text=True, cwd="/")

    def test_this_project_holds_every_gate(self):
        result = self.run_cli(root=False)
        self.assertEqual(result.returncode, 0, result.stdout)
        for gate in ("index", "hygiene", "prompts"):
            self.assertIn(f"ok: {gate}", result.stdout)

    def test_a_sound_project_exits_zero(self):
        self.assertEqual(self.run_cli().returncode, 0)

    def test_index_names_each_break(self):
        self.write("TODO.md", "## Epic: E-1 · name\nOrder: E-2, E-9\n- E-2 · entry: a\n- E-2 · entry: c · visible: d\n")
        self.write("orphan.md", "# nobody links here\n")
        result = self.run_cli("index")
        self.assertEqual(result.returncode, 1)
        for part in ("duplicate ticket E-2", "E-2 lacks visible", "names E-9, which is not indexed", "orphan.md"):
            self.assertIn(part, result.stdout)

    def test_hygiene_reads_the_fields_of_the_named_globs(self):
        self.write("guardrail.toml", 'roadmap = "TODO.md"\n[context]\nfiles = []\nhygiene = ["notes.md"]\n')
        self.write("notes.md", "# Notes\n\n- Status:   Open\n")
        result = self.run_cli("hygiene")
        self.assertEqual(result.returncode, 1)
        self.assertIn("notes.md:3", result.stdout)
        self.assertIn("field format", result.stdout)

    def test_prompts_fail_on_a_python_fence_that_does_not_parse_and_json_in_a_technique_file(self):
        self.write("AGENTS.md", "# Index\n\n```python\nif x ==\n```\n")
        self.write("recipys.md", '# reciPYs\n\n```json\n{"a": 1}\n```\n')
        result = self.run_cli("prompts")
        self.assertEqual(result.returncode, 1)
        self.assertIn("AGENTS.md:4: python fence does not parse", result.stdout)
        self.assertIn("recipys.md:3: a prompt-technique file holds a JSON fence", result.stdout)

    def words(self, *blocks):
        self.write("guardrail.toml", 'roadmap = "TODO.md"\nspec = "context"\n[context]\nroot = "AGENTS.md"\nfiles = ["*.md"]\ntrace = true\n')
        self.write("context/requirements.md", "# Requirements\n\n" + "\n".join(f"## R{i} · 2026-12-01\n> {b}\n" for i, b in enumerate(blocks, 1)))

    def test_REF_17_instinct_cites_existing_words_and_evidence(self):
        self.words("one", "two")
        self.write("context/instinct.md", "# Instinct\n\n- I1 · from: R1, R2 · evidence: TODO.md · reading: fine\n"
                   "- I2 · from: R9 · evidence: TODO.md · reading: no such word\n"
                   "- I3 · from: R1 · evidence: nowhere.md · reading: no such file\n")
        self.write("TODO.md", "## Epic: E-1 · name\n- E-2 · req: R1 · entry: a · visible: b\n")
        out = self.run_cli("index").stdout
        self.assertIn("instinct.md:4: I2 cites no existing R id", out)
        self.assertIn("instinct.md:5: I3 names evidence nowhere.md, which does not exist", out)
        self.assertNotIn("I1", out)

    def test_REF_18_trace_makes_every_ticket_cite_an_r_id(self):
        self.words("one")
        self.write("TODO.md", "## Epic: E-1 · name\n- E-2 · entry: a · visible: b\n- E-3 · req: R1 · entry: a · visible: b\n")
        out = self.run_cli("index").stdout
        self.assertIn("TODO.md:2: E-2 cites no R id", out)
        self.assertNotIn("E-3 cites", out)

    def test_REF_17_verbatim_words_may_only_grow(self):
        self.words("one")
        git = lambda *a: subprocess.run(["git", "-C", str(self.root), "-c", "user.name=t", "-c", "user.email=t@t", *a],
                                        capture_output=True, text=True, check=True)
        git("init", "-q"); git("add", "-A"); git("commit", "-qm", "words")
        path = self.root / "context/requirements.md"
        path.write_text(path.read_text() + "## R2 · 2026-12-02\n> two\n")
        self.assertNotIn("append-only", self.run_cli("index").stdout)
        path.write_text(path.read_text().replace("> one", "> ONE"))
        self.assertIn("verbatim words changed; the page is append-only", self.run_cli("index").stdout)

    def test_REF_20_vendor_index_keeps_its_header_and_dates(self):
        head = "model,version,doc,endpoint,coaching,verified"
        self.write("vendors/openai.md", f"# OpenAI\n\n```csv\n{head}\nm,1,doc,cmd,say,2026-12-01\nn,1,doc,,say,\n```\n")
        self.write("vendors/bad.md", "# Bad\n\n```csv\nmodel,doc\nm,x\n```\n")
        self.write("vendors/date.md", f"# Date\n\n```csv\n{head}\nm,1,doc,cmd,say,yesterday\n```\n")
        out = self.run_cli("index").stdout
        self.assertIn("vendors/bad.md: csv header is model,doc", out)
        self.assertIn("vendors/date.md: row m has verified 'yesterday', not a date", out)
        self.assertNotIn("vendors/openai.md: csv", out)
        self.assertIn("note: vendors/openai.md: 1 row(s) declared, not verified", out)

    def test_json_verdict_and_an_unknown_gate(self):
        data = json.loads(self.run_cli("--json").stdout)
        self.assertTrue(data["ok"])
        self.assertEqual(set(data["gates"]), {"index", "hygiene", "prompts"})
        self.assertEqual(self.run_cli("nonsense").returncode, 2)


if __name__ == "__main__":
    unittest.main()
