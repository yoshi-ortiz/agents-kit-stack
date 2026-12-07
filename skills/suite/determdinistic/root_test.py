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


RUNBOOK = "# Demo\n\n## Keep it small\n\nTrigger: editing a runbook.\n\nOne sentence mission.\n\n```python\nif big: stop(\"split\")\n```\n\n```csv\nsignal,action\nbig,\"split, then ship\"\n```\n\nDone when the page builds.\n"
BUILD = ROOT / "skills/suite/determdinistic/runbooks.py"


def load_runbooks():
    import importlib.util
    spec = importlib.util.spec_from_file_location("runbooks", BUILD)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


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

    def page(self):
        self.build("--write")
        return (self.root / "rail/runbooks.html").read_text()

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
        text = self.page()
        (self.root / "rail/runbooks.html").write_text(text.replace("Suite runbooks", "Edited", 1))
        self.assertEqual(self.gate().returncode, 1)

    def test_no_runbooks_means_no_page_and_a_pass(self):
        (self.root / "skills/suite/demo.md").unlink()
        self.assertEqual(self.gate().returncode, 0)

    def test_the_same_sources_give_the_same_bytes(self):
        first = self.page()
        self.assertEqual(first, self.page())

    def test_each_runbook_has_exactly_four_collapsed_sections(self):
        text = self.page()
        self.assertEqual(text.count('<details class="sec"'), 4)
        self.assertNotIn("<details class=\"sec\" open", text)
        titles = re.findall(r'<details class="sec"><summary>(.*?)</summary>', text)
        self.assertEqual(titles, ["Expected outputs", "Markdown | deterMDinistic", "Python recipe", "CSV prompt"])

    def test_outputs_pair_each_trigger_input_with_its_done_output(self):
        text = self.page()
        self.assertIn("<td>editing a runbook.</td><td>the page builds.</td>", text)
        self.assertNotIn("missing:", text.split("<table>")[1].split("</table>")[0])

    def test_a_method_without_its_parts_is_flagged_in_outputs_and_on_its_node(self):
        (self.root / "skills/suite/demo.md").write_text("# Demo\n\n## Bare\n\nJust prose here.\n")
        text = self.page()
        self.assertIn("missing: trigger, done", text)
        self.assertIn('"bad": "trigger, done"', text)
        self.assertIn("not stated", text)

    def test_markdown_and_determdinistic_share_one_tabbed_section(self):
        text = self.page()
        self.assertIn("## Keep it small", text)
        self.assertIn("Keep it small  (line 3)", text)
        self.assertIn("0 diagnostics", text)

    def test_python_gates_are_listed_with_their_method_and_line(self):
        text = self.page()
        self.assertIn("Keep it small, line 9", text)
        self.assertIn('if big: stop(&quot;split&quot;)', text)

    @unittest.skipUnless(shutil.which("jq"), "jq is not installed")
    def test_the_csv_prompt_command_posts_valid_json_carrying_the_csv_verbatim(self):
        mod = load_runbooks()
        f = mod.parse(self.root / "skills/suite/demo.md", "skills/suite/demo.md")
        text, cmd = mod.csv_prompt(f)
        self.assertIn("| curl", cmd)
        out = subprocess.run(["sh", "-c", cmd.split(" | curl")[0] + "\n" + cmd.split("\n", 1)[1]], capture_output=True, text=True)
        data = json.loads(out.stdout)
        self.assertEqual(data["runbook"], "skills/suite/demo.md")
        self.assertEqual(data["prompt"].rstrip("\n"), text)
        self.assertIn('"split, then ship"', data["prompt"])

    def test_a_runbook_without_python_or_csv_says_so_instead_of_hiding_the_section(self):
        (self.root / "skills/suite/demo.md").write_text("# Demo\n\n## One\n\nTrigger: a.\n\nDone when ok.\n")
        text = self.page()
        self.assertEqual(text.count('<details class="sec"'), 4)
        self.assertIn("No python gates in this runbook.", text)
        self.assertIn("No csv blocks in this runbook.", text)

    def test_the_page_has_an_expand_button_a_theme_button_and_a_dashboard_beside_the_graph(self):
        text = self.page()
        for want in ('id="fs"', ">Expand<", 'id="theme"', 'id="dash"', 'id="flow"', "#flowbox.full", "prefers-color-scheme:dark",
                     "[data-theme=dark]", "var(--acc)"):
            self.assertIn(want, text)
        self.assertNotIn("requestFullscreen", re.findall(r"<script>(.*?)</script>", text, re.S)[-1])
        self.assertLess(text.index('id="flow"'), text.index('id="dash"'))

    def test_the_editor_script_stays_light_and_wires_every_edit_feature(self):
        text = self.page()
        script = re.findall(r"<script>(.*?)</script>", text, re.S)[-1]
        self.assertLessEqual(len(script.splitlines()), 300)
        for want in ("Blockly.inject", "renderer:'zelos'", "pinch:true", "wheel:true", "sounds:false", "setTheme", "defineBlocksWithJsonArray",
                     "hands off to", "Blockly.Events.disable", "svgResize", "'Escape'", "check:'method'", "check:['section','link']"):
            self.assertIn(want, script)
        if shutil.which("node"):
            with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as f:
                f.write(script)
            self.addCleanup(Path(f.name).unlink)
            check = subprocess.run(["node", "--check", f.name], capture_output=True, text=True)
            self.assertEqual(check.returncode, 0, check.stderr)

    def test_every_text_and_block_colour_pair_holds_contrast_in_both_themes(self):
        def ratio(a, b):
            def lum(h):
                c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
                c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
                return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
            hi, lo = sorted((lum(a), lum(b)), reverse=True)
            return (hi + 0.05) / (lo + 0.05)
        text = self.page()
        light = dict(re.findall(r"--(\w+):(#[0-9a-f]{6}|#[0-9a-f]{3})", text.split(":root{", 1)[1].split("}", 1)[0]))
        dark = dict(re.findall(r"--(\w+):(#[0-9a-f]{6}|#[0-9a-f]{3})", text.split(":root[data-theme=dark]{", 1)[1].split("}", 1)[0]))
        full = lambda t: {k: (v if len(v) == 7 else "#" + "".join(c * 2 for c in v[1:])) for k, v in t.items()}
        for name, theme in (("light", full(light)), ("dark", full(dark))):
            for fg in ("ink", "mid", "acc"):
                for bg in ("paper", "wash"):
                    self.assertGreaterEqual(ratio(theme[fg], theme[bg]), 4.5, f"{name}: {fg} on {bg}")
        # Blockly draws block text in white: every block colour must hold 4.5 to 1 against it
        for name, colours in load_runbooks().THEME.items():
            for kind in ("runbook", "method", "section", "link"):
                self.assertGreaterEqual(ratio("#ffffff", colours[kind]), 4.5, f"{name}: white on the {kind} block")

    def test_the_dashboard_counts_match_the_runbooks(self):
        text = self.page()
        dash = text.split('id="dash"')[1].split("</aside>")[0]
        self.assertIn("<b>1</b><span>runbooks</span>", dash)
        self.assertIn("<b>1</b><span>methods</span>", dash)
        self.assertIn("<b>0</b><span>methods missing a part</span>", dash)
        self.assertIn("1 python gates and 1 csv blocks in all.", dash)

    def test_markup_in_a_runbook_is_escaped_in_every_section(self):
        (self.root / "skills/suite/demo.md").write_text("# Demo\n\n## M\n\nTrigger: x <script>alert(1)</script> [out](https://example.com).\n\nDone when ok.\n")
        text = self.page()
        self.assertNotIn("<script>alert(1)", text)
        self.assertIn("&lt;script&gt;alert(1)", text)
        self.assertEqual(self.gate().returncode, 0)

    def test_the_checker_rejects_external_urls_scripts_with_src_and_unbalanced_tags(self):
        mod = load_runbooks()
        found = " ".join(mod.problems('<div><a href="https://x.io">x</a><script src="a.js"></script></div><p>'))
        for want in ("external href", "<script src> is not allowed", "unclosed <p>"):
            self.assertIn(want, found)
        self.assertEqual(mod.problems("<div><p>fine</p></div>"), [])
        self.assertEqual(mod.problems("<script>var a = 1;</script>"), [])

    def test_the_model_has_a_block_per_method_and_a_hand_off_per_link_to_a_sibling_method(self):
        (self.root / "skills/suite/demo.md").write_text("# Demo\n\n## One\n\nTrigger: a. See [two](other.md#two) and [out](../x.md).\n\nDone when ok.\n")
        (self.root / "skills/suite/other.md").write_text("# Other\n\n## Two\n\nTrigger: b.\n\nDone when ok.\n")
        text = self.page()
        model = json.loads(re.search(r'id="model">(.*?)</script>', text, re.S).group(1).replace("<\\/", "</"))
        methods = [m for r in model["runbooks"] for m in r["methods"]]
        self.assertEqual([m["key"] for m in methods], ["demo--one", "other--two"])
        self.assertEqual([m["links"] for m in methods], [["other--two"], []])
        self.assertEqual([k for k, _ in methods[0]["sections"]], ["nouls", "text", "recipe", "prompt"])
        self.assertEqual(self.gate().returncode, 0)

    def test_a_link_to_a_file_with_no_methods_or_outside_the_suite_is_not_a_hand_off(self):
        (self.root / "skills/suite/demo.md").write_text("# Demo\n\n## One\n\nTrigger: [bare](bare.md) [up](../up.md) [gone](demo.md#nope).\n\nDone when ok.\n")
        (self.root / "skills/suite/bare.md").write_text("# Bare\n\nno methods here\n")
        text = self.page()
        model = json.loads(re.search(r'id="model">(.*?)</script>', text, re.S).group(1))
        self.assertEqual([m["links"] for r in model["runbooks"] for m in r["methods"]], [[]])

    def test_the_page_runs_offline_with_the_vendored_engine_inline(self):
        text = self.page()
        self.assertEqual(text.count("<script"), 5)  # the model, three engine files, the page's own code
        self.assertNotIn("<script src", text)

    def test_swapping_the_engine_never_stales_the_page_but_a_changed_model_does(self):
        text = self.page()
        page = self.root / "rail/runbooks.html"
        first = re.search(r"<script>.*?</script>", text, re.S).group(0)
        page.write_text(text.replace(first, "<script>/* another engine */</script>", 1))
        self.assertEqual(self.gate().returncode, 0, self.gate().stdout)
        page.write_text(text.replace('"line": 3', '"line": 4', 1))
        self.assertEqual(self.gate().returncode, 1)

    def test_this_projects_page_is_current_small_self_contained_and_whole(self):
        import time
        started = time.time()
        result = subprocess.run([sys.executable, str(BUILD), "--check"], capture_output=True, text=True, cwd="/")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertLess(time.time() - started, 2.0)
        page = (ROOT / "rail/runbooks.html").read_text()
        self.assertLess(len(page.encode()), 1_000_000)
        files = list((ROOT / "skills/suite").glob("*.md"))
        methods = sum(len([l for l in p.read_text().splitlines() if l.startswith("## ")]) for p in files)
        self.assertEqual(page.count("<tr data-method="), methods)
        self.assertEqual(page.count('<details class="sec"'), 4 * len(files))
        model = json.loads(re.search(r'id="model">(.*?)</script>', page, re.S).group(1).replace("<\\/", "</"))
        self.assertEqual(sum(len(r["methods"]) for r in model["runbooks"]), methods)


if __name__ == "__main__":
    unittest.main()
