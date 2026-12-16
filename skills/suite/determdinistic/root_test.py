"""The project-root determdinistic.py: gates over the structured and indexed context, exit code the verdict."""
import json
import re
import shutil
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

    def test_REL_1_only_a_president_approved_delivery_is_indexed_in_releases(self):
        self.write("releases/README.md", "# Releases\n\n## Delivered\n\nNone yet.\n\n## In progress\n\n[todo](../TODO.md)\n")
        self.assertEqual(self.run_cli("index").returncode, 0)  # work in progress is referenced, not delivered
        self.write("releases/v1/a.md", "# A\n\n## What you can do\n\nPrint.\n")
        out = self.run_cli("index").stdout
        self.assertIn("releases/v1/a.md: no `Approved: president, YYYY-MM-DD` line", out)
        self.assertIn("releases/v1/a.md: approved deliveries are listed under `## Delivered`", out)
        self.write("releases/v1/a.md", "# A\n\nApproved: president, 2026-12-20\n\n## What you can do\n\nPrint.\n")
        self.write("releases/README.md", "# Releases\n\n## Delivered\n\n- [A](v1/a.md)\n- [wip](../TODO.md)\n")
        out = self.run_cli("index").stdout
        self.assertIn("lists TODO.md as delivered", out)
        self.write("releases/README.md", "# Releases\n\n## Delivered\n\n- [A](v1/a.md)\n")
        self.assertEqual(self.run_cli("index").returncode, 0)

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
        self.write("guardrail.toml", 'roadmap = "TODO.md"\nspec = "draft"\n[context]\nroot = "AGENTS.md"\nfiles = ["*.md"]\ntrace = true\n')
        self.write("draft/requirements.md", "# Requirements\n\n" + "\n".join(f"## R{i} · 2026-12-01\n> {b}\n" for i, b in enumerate(blocks, 1)))

    def test_REF_17_instinct_cites_existing_words_and_evidence(self):
        self.words("one", "two")
        self.write("draft/instinct.md", "# Instinct\n\n- I1 · from: R1, R2 · evidence: TODO.md · reading: fine\n"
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
        path = self.root / "draft/requirements.md"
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

    def test_spec_gate_fails_a_spec_row_no_ticket_cites_and_stays_off_without_a_spec_section(self):
        self.write("AGENTS.md", "# Index\n\n[todo](TODO.md) [spec](SPEC.md)\n")
        self.write("SPEC.md", "| # | Rule |\n| --- | --- |\n| 1 | **One** |\n| 2 | **Two** |\n")
        self.assertEqual(self.run_cli().returncode, 0)  # no [spec_rows] section: the gate is off
        self.write("guardrail.toml", 'roadmap = "TODO.md"\n[context]\nroot = "AGENTS.md"\nfiles = ["*.md"]\n[spec_rows]\nfile = "SPEC.md"\ntickets = "TODO.md"\n')
        self.write("TODO.md", GOOD + "- E-3 · entry: a · visible: b · spec: SPEC row 1 · command: make t\n")
        result = self.run_cli()
        self.assertEqual(result.returncode, 1)
        self.assertIn("SPEC.md row 2", result.stdout)  # row 2 has no ticket
        self.assertNotIn("SPEC.md row 1", result.stdout)
        self.write("TODO.md", GOOD + "- E-3 · entry: a · visible: b · spec: SPEC row 1\n- E-4 · entry: a · visible: b · spec: SPEC row 2 · command: make t\n")
        self.assertIn("row 1", self.run_cli().stdout)  # a ticket that cites a row but has no measuring command fails too

    def test_json_verdict_and_an_unknown_gate(self):
        data = json.loads(self.run_cli("--json").stdout)
        self.assertTrue(data["ok"])
        self.assertEqual(set(data["gates"]), {"index", "hygiene", "prompts"})
        self.assertEqual(self.run_cli("nonsense").returncode, 2)


HELPER = ROOT / "skills/kit/domains/files/webmcp.js"
SKETCH = ROOT / "skills/kit/domains/files/sketch/index.html"
NODE_HARNESS = r"""
const fs = require('fs'); const src = fs.readFileSync(process.argv[2], 'utf8');
globalThis.window = globalThis; const listeners = {}; globalThis.addEventListener = (t, f) => { listeners[t] = f; };
const out = {};
const boot = (doc, nav) => { delete globalThis.webmcp; globalThis.document = { modelContext: doc }; Object.defineProperty(globalThis, 'navigator', { value: { modelContext: nav }, configurable: true, writable: true }); (0, eval)(src); };
const fake = (fail) => { const reg = []; return { reg, registerTool: async (tool, opts) => { if (fail && fail === tool.name) throw new Error('dup'); reg.push({ tool, opts }); } }; };
(async () => {
  const a = fake(); boot(a);
  const tools = [
    { name: 'read.page-1', description: 'reads', annotations: { readOnlyHint: true }, run: () => ({ ok: 1 }) },
    { name: 'says', description: 'says', run: () => 'plain' },
    { name: 'boom', description: 'fails', run: () => { throw new Error('boom'); } },
    { name: 'bad name!', description: 'x', run: () => 1 }, { name: 'nodesc', description: '', run: () => 1 }, { name: 'norun', description: 'x' }];
  out.returned = await window.webmcp(tools);
  out.names = a.reg.map(r => r.tool.name);
  out.schemaDefault = a.reg[1].tool.inputSchema; out.annotationsDefault = a.reg[1].tool.annotations;
  out.readOnly = a.reg[0].tool.annotations;
  out.object = await a.reg[0].tool.execute({}); out.string = await a.reg[1].tool.execute(); out.error = await a.reg[2].tool.execute({});
  out.signalBefore = a.reg[0].opts.signal.aborted; listeners.pagehide(); out.signalAfter = a.reg[0].opts.signal.aborted;
  boot(undefined, undefined); out.none = await window.webmcp(tools);
  const n = fake(); boot(undefined, n); out.viaNavigator = (await window.webmcp(tools), n.reg.length);
  const d = fake('says'); boot(d); out.rejected = await window.webmcp(tools); out.rejectedKept = d.reg.map(r => r.tool.name);
  console.log(JSON.stringify(out));
})();
"""


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class WebMcpTests(unittest.TestCase):
    """Every web artifact in the suite exposes tools through WebMCP, with one shared helper."""

    @classmethod
    def setUpClass(cls):
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as f:
            f.write(NODE_HARNESS)
        cls.bigbang = f.name
        done = subprocess.run(["node", cls.bigbang, str(HELPER)], capture_output=True, text=True)
        assert done.returncode == 0, done.stderr
        cls.out = json.loads(done.stdout)

    @classmethod
    def tearDownClass(cls):
        Path(cls.bigbang).unlink()

    def test_only_well_formed_tools_are_registered(self):
        self.assertEqual(self.out["names"], ["read.page-1", "says", "boom"])  # a bad name, no description and no run are dropped
        self.assertIs(self.out["returned"], True)

    def test_a_page_without_a_model_context_registers_nothing_and_does_not_throw(self):
        self.assertIs(self.out["none"], False)

    def test_the_older_navigator_model_context_still_works(self):
        self.assertEqual(self.out["viaNavigator"], 3)

    def test_a_rejected_registration_resolves_false_and_keeps_the_others(self):
        self.assertIs(self.out["rejected"], False)
        self.assertEqual(self.out["rejectedKept"], ["read.page-1", "boom"])

    def test_results_are_content_text_and_failures_never_throw(self):
        self.assertEqual(self.out["object"], {"content": [{"type": "text", "text": '{"ok":1}'}]})
        self.assertEqual(self.out["string"], {"content": [{"type": "text", "text": "plain"}]})
        self.assertEqual(self.out["error"], {"content": [{"type": "text", "text": "Error: boom"}], "isError": True})

    def test_defaults_are_an_empty_object_schema_and_no_hints_and_annotations_pass_through(self):
        self.assertEqual(self.out["schemaDefault"], {"type": "object", "properties": {}})
        self.assertEqual(self.out["annotationsDefault"], {})
        self.assertEqual(self.out["readOnly"], {"readOnlyHint": True})

    def test_leaving_the_page_unregisters_the_tools(self):
        self.assertEqual((self.out["signalBefore"], self.out["signalAfter"]), (False, True))

    def test_the_helper_stays_small_and_has_no_network_call(self):
        text = HELPER.read_text()
        self.assertLessEqual(len(text.splitlines()), 40)
        self.assertNotIn("fetch(", text)


    def test_the_sketch_template_inlines_the_helper_between_its_markers_and_ships_one_read_only_tool(self):
        text = SKETCH.read_text()
        between = text.split("<!-- webmcp:start -->")[1].split("<!-- webmcp:end -->")[0]
        self.assertEqual(re.search(r"<script>\n(.*?)\n</script>", between, re.S).group(1), HELPER.read_text().rstrip("\n"))
        self.assertIn("name:'read-page'", text)
        self.assertIn("annotations:{readOnlyHint:true}", text)


if __name__ == "__main__":
    unittest.main()
