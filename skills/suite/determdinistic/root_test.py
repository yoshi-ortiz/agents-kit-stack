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
        for gate in ("index", "hygiene", "prompts", "html"):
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
        self.assertEqual(set(data["gates"]), {"index", "hygiene", "prompts", "html"})
        self.assertEqual(self.run_cli("nonsense").returncode, 2)


RUNBOOK = "# Demo\n\n## Keep it small\n\nTrigger: editing a runbook.\n\nOne sentence mission.\n\n```csv\nsignal,action\nbig,split\n```\n\n```mermaid\nstateDiagram-v2\n    a --> b: ready\n```\n\nDone when the page builds.\n"
BUILD = ROOT / "skills/suite/determdinistic/runbooks.py"


class RunbookHtmlTests(unittest.TestCase):
    """Constraints on the compiled runbook page: rebuilt on every change, deterministic, self-contained, whole."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / "guardrail.toml").write_text('roadmap = "TODO.md"\n[context]\nroot = "AGENTS.md"\nfiles = ["*.md"]\n')
        (self.root / "AGENTS.md").write_text("# Index\n")
        (self.root / "skills/suite").mkdir(parents=True)
        (self.root / "skills/suite/demo.md").write_text(RUNBOOK)

    def build(self, *args):
        return subprocess.run([sys.executable, str(BUILD), "--root", str(self.root), *args], capture_output=True, text=True, cwd="/")

    def gate(self):
        return subprocess.run([sys.executable, str(SCRIPT), "html", "--root", str(self.root)], capture_output=True, text=True, cwd="/")

    def test_a_missing_page_fails_and_names_the_rebuild_command(self):
        result = self.gate()
        self.assertEqual(result.returncode, 1)
        self.assertIn("rail/runbooks.html: missing", result.stdout)
        self.assertIn("runbooks.py --write", result.stdout)

    def test_a_fresh_build_passes_and_a_runbook_edit_makes_it_stale(self):
        self.assertEqual(self.build("--write").returncode, 0)
        self.assertEqual(self.gate().returncode, 0)
        (self.root / "skills/suite/demo.md").write_text(RUNBOOK + "\n## Another method\n\nTrigger: later.\n")
        stale = self.gate()
        self.assertEqual(stale.returncode, 1)
        self.assertIn("stale", stale.stdout)
        self.assertEqual(self.build("--write").returncode, 0)
        self.assertEqual(self.gate().returncode, 0)

    def test_a_hand_edit_of_the_page_is_stale(self):
        self.build("--write")
        page = self.root / "rail/runbooks.html"
        page.write_text(page.read_text().replace("Suite runbooks", "Edited", 1))
        self.assertEqual(self.gate().returncode, 1)

    def test_no_runbooks_means_no_page_and_a_pass(self):
        (self.root / "skills/suite/demo.md").unlink()
        self.assertEqual(self.gate().returncode, 0)

    def test_parts_are_parsed_into_tables_and_a_transition_table(self):
        self.build("--write")
        text = (self.root / "rail/runbooks.html").read_text()
        self.assertIn("<th>signal</th>", text)
        self.assertIn("<td>big</td>", text)
        self.assertIn("<td>a</td><td>b</td><td>ready</td>", text)
        self.assertNotIn("missing:", text)

    def test_a_method_without_its_parts_is_listed_as_missing_not_hidden(self):
        (self.root / "skills/suite/demo.md").write_text("# Demo\n\n## Bare\n\nJust prose here.\n")
        self.build("--write")
        text = (self.root / "rail/runbooks.html").read_text()
        self.assertIn("missing: trigger, done", text)
        self.assertIn("Bare", text)

    def test_the_same_sources_give_the_same_bytes(self):
        self.build("--write")
        first = (self.root / "rail/runbooks.html").read_bytes()
        self.build("--write")
        self.assertEqual(first, (self.root / "rail/runbooks.html").read_bytes())

    def test_markup_in_a_runbook_is_escaped_and_external_links_stay_text(self):
        (self.root / "skills/suite/demo.md").write_text("# Demo\n\n## M\n\nTrigger: x <script>alert(1)</script> [out](https://example.com).\n\nDone when ok.\n")
        self.build("--write")
        text = (self.root / "rail/runbooks.html").read_text()
        self.assertNotIn("<script>alert(1)", text)
        self.assertIn("&lt;script&gt;alert(1)", text)
        self.assertEqual(self.gate().returncode, 0)

    def test_the_checker_rejects_external_urls_scripts_and_unbalanced_tags(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("runbooks", BUILD)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        found = " ".join(mod.problems('<div><a href="https://x.io">x</a><script src="a.js"></script></div><p>'))
        for want in ("external href", "<script src> is not allowed", "unclosed <p>"):
            self.assertIn(want, found)
        self.assertEqual(mod.problems("<div><p>fine</p></div>"), [])
        self.assertEqual(mod.problems("<script>var a = 1;</script>"), [])

    def test_the_flow_has_a_node_per_method_and_an_edge_per_link_to_a_sibling_method(self):
        import re
        (self.root / "skills/suite/demo.md").write_text("# Demo\n\n## One\n\nTrigger: a. See [two](other.md#two) and [out](../x.md).\n\nDone when ok.\n")
        (self.root / "skills/suite/other.md").write_text("# Other\n\n## Two\n\nTrigger: b.\n\nDone when ok.\n")
        self.build("--write")
        text = (self.root / "rail/runbooks.html").read_text()
        graph = json.loads(re.search(r'id="flow-data">(.*?)</script>', text, re.S).group(1).replace("<\\/", "</"))
        self.assertEqual([n["key"] for n in graph["nodes"]], ["demo--one", "other--two"])
        self.assertEqual(graph["edges"], [["demo--one", "other--two"]])
        self.assertEqual(self.gate().returncode, 0)

    def test_a_link_to_a_file_with_no_methods_or_outside_the_suite_is_text_not_an_edge(self):
        import re
        (self.root / "skills/suite/demo.md").write_text("# Demo\n\n## One\n\nTrigger: [bare](bare.md) [up](../up.md) [gone](demo.md#nope).\n\nDone when ok.\n")
        (self.root / "skills/suite/bare.md").write_text("# Bare\n\nno methods here\n")
        self.build("--write")
        text = (self.root / "rail/runbooks.html").read_text()
        self.assertIn('"edges": []', text)
        self.assertNotIn('href="#bare--', text)

    def test_the_page_runs_offline_with_the_vendored_library_inline(self):
        self.build("--write")
        text = (self.root / "rail/runbooks.html").read_text()
        self.assertEqual(text.count("<script"), 3)
        self.assertNotIn("<script src", text)

    def test_this_projects_page_is_current_small_self_contained_and_whole(self):
        import time
        started = time.time()
        result = subprocess.run([sys.executable, str(BUILD), "--check"], capture_output=True, text=True, cwd="/")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertLess(time.time() - started, 2.0)
        page = (ROOT / "rail/runbooks.html").read_text()
        self.assertLess(len(page.encode()), 200_000)
        methods = sum(len([l for l in p.read_text().splitlines() if l.startswith("## ")]) for p in (ROOT / "skills/suite").glob("*.md"))
        self.assertEqual(page.count('class="card"'), methods)
        import re
        graph = json.loads(re.search(r'id="flow-data">(.*?)</script>', page, re.S).group(1).replace("<\\/", "</"))
        self.assertEqual(len(graph["nodes"]), methods)


if __name__ == "__main__":
    unittest.main()
