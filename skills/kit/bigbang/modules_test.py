"""bigbang modules against throwaway repositories. Acceptance numbers refer to skills/kit/bigbang/SPEC.md."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import chdir
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent.parent / "kit"))
import packages as K  # noqa: E402
import modules as M  # noqa: E402
import loop as L  # noqa: E402
import tokens as T  # noqa: E402
import shots as S  # noqa: E402
import scaffold as F  # noqa: E402
import index as I  # noqa: E402
import pits as P  # noqa: E402
import devenv as D  # noqa: E402

GIT_ENV = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid", "GIT_COMMITTER_NAME": "t",
           "GIT_COMMITTER_EMAIL": "t@example.invalid", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1"}
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"  # fixture repos have no .gitignore; __pycache__ blocks their checkouts
PY_TEST = "python3 -m unittest -q"
PY_SELECT = "python3 -m unittest -q -k _{tid}_"


def sh(cmd, cwd, **kw):
    return subprocess.run(cmd, cwd=cwd, shell=isinstance(cmd, str), capture_output=True, text=True, **kw)


def fake_kit(root):
    index = Path(root) / "index.json"
    index.write_text("{}")
    return SimpleNamespace(INDEX=index, Item=K.Item, BIGBANG_MODULES=K.BIGBANG_MODULES, CACHE=Path(root) / "cache",
                           main=lambda argv: 0, domain=lambda *a, **k: 0, mcp_starts=lambda *a, **k: "",
                           mcp_missing=lambda *a, **k: [], slash=lambda pack, names: [f"/{n}" for n in names],
                           verify=lambda pack: print("ok: agents: all six"))


CORE = ("guardrail", "gate", "burndown", "loop", "index", "shots")


def pack(core=CORE, domains=("web", "notes", "sketch", "astro", "book")):
    compass = {"core": [K.Item("module", m) for m in core], "goals": [K.Item("module", "goals")],
               "babysitter": [K.Item("module", "babysitter")], "tanks": [K.Item("module", "tanks")]}
    return SimpleNamespace(domains={d: [] for d in domains}, items={d: [] for d in domains}, compass=compass, mcp={},
                           agents=["claude-code", "codex", "pi", "cursor", "zed", "antigravity"])


def fake_shot(total=1000, memory=200, skills=("bigbang",)):
    return {"method": "measured", "total": total, "categories": {"System prompt": total - memory, "Memory files": memory},
            "model": "m", "window": 200000, "skills": list(skills), "mcp": []}


class Repo(unittest.TestCase):
    def setUp(self):
        self.env = mock.patch.dict(os.environ, GIT_ENV)
        self.env.start()
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name)
        self.root = self.home / "project"
        self.root.mkdir()
        self.kit = fake_kit(self.home)
        self.pack = pack()
        self.shot = fake_shot()
        self.patches = [mock.patch.object(D, "ps_text", lambda root: ""),
                        mock.patch.object(S, "PROBES", {a: (lambda root, a=a: self.shot) for a in self.pack.agents}),
                        mock.patch.object(S, "vendors", lambda: {"max_age_days": 7})]
        for p in self.patches:
            p.start()

    def tearDown(self):
        for p in self.patches:
            p.stop()
        self.env.stop()
        self.tmp.cleanup()

    def bigbang(self, *argv, pack=None):
        lines = []
        with chdir(self.root):
            code = M.main(self.kit, pack or self.pack, list(argv), out=lines.append)
        return code, lines

    def git(self, *args):
        result = sh(["git", *args], self.root)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.strip()

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def commit(self, message, *trailers):
        self.git("add", "-A")
        args = ["commit", "-qm", message]
        for t in trailers:
            args += ["--trailer", t]
        self.git(*args)

    def python_project(self, *flags):
        """A ready project on base `main`: guardrail filled in, a passing test, one owner-approved commit."""
        self.git("init", "-q", "-b", "main")
        self.write("pyproject.toml", "[project]\nname = 'p'\n")
        self.write("calc.py", "def add(a, b):\n    return a + b\n")
        self.write("test_calc.py", "import unittest\nfrom calc import add\n\n\nclass T(unittest.TestCase):\n"
                                   "    def test_add(self):\n        self.assertEqual(add(1, 2), 3)\n")
        code, lines = self.bigbang("web", *flags)
        rail = (self.root / "guardrail.toml").read_text()
        rail = rail.replace('test = "pytest"', f'test = "{PY_TEST}"').replace(
            "select = \"pytest -q -k '_{tid}_'\"", f'select = "{PY_SELECT}"')
        self.write("guardrail.toml", rail)
        self.commit("bootstrap", "Owner-Approved: owner")
        return code, lines


class SetupTests(Repo):
    def test_fresh_empty_dir_passes_and_second_run_writes_nothing(self):  # acceptance 1
        code, lines = self.bigbang("web")
        self.assertEqual(code, 0, lines)
        before = self.git("status", "--porcelain", "-uall")
        code, lines = self.bigbang()
        self.assertEqual(code, 0, lines)
        self.assertFalse([l for l in lines if l.startswith(("done:", "FAIL:"))], lines)
        self.assertEqual(self.git("status", "--porcelain", "-uall"), before)

    def test_dry_run_writes_nothing(self):  # acceptance 6
        for flags in ([], ["--paid"], ["--paid", "--sync"]):
            code, lines = self.bigbang("web", "--dry-run", "--compass", "tanks", *flags)
            self.assertEqual(list(self.root.iterdir()), [], lines)
            self.assertTrue(any(l.startswith("would: git") for l in lines))

    def test_every_fail_names_a_fix(self):
        code, lines = self.bigbang("--only", "nope")
        self.assertEqual(code, 1)
        self.assertTrue(all(" · fix: " in l for l in lines if l.startswith("FAIL:")), lines)

    def test_module_lists_agree(self):
        self.assertEqual(M.check_names(K), [])

    def test_schema_violation_names_key_and_leaves_file(self):  # acceptance 2
        self.python_project()
        path = self.root / "guardrail.toml"
        bad = path.read_text().replace("reps = 3", 'reps = "three"')
        path.write_text(bad)
        code, lines = self.bigbang()
        self.assertEqual(code, 1)
        self.assertTrue(any("`tanks.reps` is 'three', expected an integer" in l for l in lines), lines)
        self.assertEqual(path.read_text(), bad)
        path.write_text(bad.replace('reps = "three"', "reps = 5"))
        code, lines = self.bigbang()
        self.assertIn("ok: guardrail", lines)

    def test_ids_pattern_must_not_swallow_requirement_ids(self):
        self.python_project()
        path = self.root / "guardrail.toml"
        path.write_text(path.read_text().replace('pattern = "[A-Z][A-Z0-9]*-[0-9]+"', 'pattern = "[A-Z][0-9.]+"'))
        code, lines = self.bigbang()
        self.assertTrue(any("matches requirement ids R1" in l for l in lines), lines)


class GateTests(Repo):
    def setUp(self):
        super().setUp()
        self.python_project()

    def gate_fails(self):
        code, lines = self.bigbang("--only", "gate")
        return [l for l in lines if l.startswith("FAIL: gate")]

    def test_stacked_branch_and_stale_merge_fail(self):
        self.git("checkout", "-qb", "eng-1")
        self.write("one.md", "1\n")
        self.commit("ENG-1: one")
        self.git("checkout", "-qb", "eng-2")
        self.write("two.md", "2\n")
        self.commit("ENG-2: two")
        self.assertTrue(any("stacked: HEAD carries `eng-1`" in f for f in self.gate_fails()))
        self.git("checkout", "-q", "main")
        self.git("checkout", "-qb", "eng-3")
        self.write("three.md", "3\n")
        self.commit("ENG-3: three")
        self.assertEqual(self.gate_fails(), [])
        self.git("checkout", "-q", "main")
        self.write("base.md", "moved\n")
        self.commit("base moves")
        sh(["git", "merge", "--no-ff", "--no-commit", "-q", "eng-3"], self.root)
        self.assertTrue(any("does not contain the current `main` tip" in f for f in self.gate_fails()))
        sh(["git", "merge", "--abort"], self.root)

    def test_green_branch_passes(self):
        self.git("checkout", "-qb", "eng-1")
        self.write("notes.md", "x\n")
        self.commit("ENG-1: notes")
        self.assertEqual(self.gate_fails(), [])

    def test_each_rule_fails_alone(self):  # acceptance 3
        self.git("checkout", "-qb", "red")
        self.write("calc.py", "def add(a, b):\n    return a - b\n")
        self.commit("red")
        self.assertTrue(any("red:" in f for f in self.gate_fails()))

        self.git("checkout", "-q", "main")
        self.git("checkout", "-qb", "stale")
        self.git("checkout", "-q", "main")
        self.write("other.md", "y\n")
        self.commit("main moves")
        self.git("checkout", "-q", "stale")
        self.assertTrue(any("stale:" in f for f in self.gate_fails()))

        self.git("checkout", "-q", "main")
        rail = self.root / "guardrail.toml"
        rail.write_text(rail.read_text().replace("# hardware = ", 'hardware = "contracts/"\n# x = '))
        self.commit("limits", "Owner-Approved: owner")
        self.git("checkout", "-qb", "limit")
        self.write("contracts/hardware.toml", "gpu = 1\n")
        self.commit("touch hardware")
        self.assertTrue(any("limit `hardware` touched" in f for f in self.gate_fails()))

        self.git("checkout", "-q", "main")
        self.git("checkout", "-qb", "self-edit")
        self.write("ROADMAP.md", (self.root / "ROADMAP.md").read_text() + "\n<!-- moved the goalposts -->\n")
        self.commit("edit roadmap")
        fails = self.gate_fails()
        self.assertTrue(any("self-edit" in f for f in fails), fails)
        self.git("commit", "-q", "--amend", "--no-edit", "--trailer", "Owner-Approved: owner")
        self.assertEqual(self.gate_fails(), [])

    def test_hook_refuses_a_red_merge(self):  # acceptance 12
        hook = self.root / ".harness/hooks/pre-merge-commit"
        self.assertTrue(os.access(hook, os.X_OK))
        self.git("checkout", "-qb", "red")
        self.write("calc.py", "def add(a, b):\n    return a - b\n")
        self.commit("red")
        self.git("checkout", "-q", "main")
        env = dict(os.environ, BIGBANG_KIT=str(HERE.parent.parent / "kit" / "packages.py"))
        refused = sh(["git", "merge", "--no-ff", "-q", "-m", "merge red", "red"], self.root, env=env)
        self.assertNotEqual(refused.returncode, 0, refused.stdout)
        self.assertIn("red:", refused.stdout + refused.stderr)
        sh(["git", "merge", "--abort"], self.root)
        self.git("checkout", "-q", "red")
        self.write("calc.py", "def add(a, b):\n    return a + b\n")
        self.commit("green again")
        self.git("checkout", "-q", "main")
        merged = sh(["git", "merge", "--no-ff", "-q", "-m", "merge red", "red"], self.root, env=env)
        self.assertEqual(merged.returncode, 0, merged.stdout + merged.stderr)


ROADMAP = """# Roadmap

## Epic: ENG-100 · Calculator · benchmark: every ticket live
Order: ENG-102, ENG-101
- ENG-101 · req: R1 · entry: `add(2, 3)` · visible: 5
- ENG-102 · req: R1, R2 · entry: `sub(5, 3)` · visible: 2 · Status: live
- ENG-103 · req: R2 · entry: `mul(2, 3)` · visible: 6 · parked: needs the owner's call

## Goals
- ENG-110 · req: R1 · benchmark: add and sub live · steps: ENG-101, ENG-102
"""


class TicketTests(Repo):
    def setUp(self):
        super().setUp()
        self.python_project()
        words = self.home / "words.txt"
        words.write_text("add numbers\nand subtract them\n")
        with chdir(self.root):
            self.assertEqual(M.main(self.kit, self.pack, ["goals", str(words)], out=lambda _: None), 0)
            words.write_text("multiply too\n")
            M.main(self.kit, self.pack, ["goals", str(words)], out=lambda _: None)
        self.write("ROADMAP.md", ROADMAP)
        self.write("test_tickets.py", "import unittest\nfrom calc import add\n\n\nclass T(unittest.TestCase):\n"
                                      "    def test_ENG_101_add(self):\n        self.assertEqual(add(2, 3), 5)\n\n"
                                      "    def test_ENG_102_sub(self):\n        from calc import sub\n"
                                      "        self.assertEqual(sub(5, 3), 2)\n")
        self.write("calc.py", "def add(a, b):\n    return a + b\n\n\ndef sub(a, b):\n    return a + b\n")
        self.write("receipts/ENG-101/journey.md", "1. `add(2, 3)` → 5 ![result](result.png)\n")
        self.write("receipts/ENG-101/result.png", "png")
        self.commit("roadmap", "Owner-Approved: owner")

    def burndown(self):
        code, lines = self.bigbang("--only", "burndown")
        return [l for l in lines if l.startswith(("burndown:", "next:", "| ENG", "held:", "FAIL"))]

    def test_states_come_from_tests_on_base_not_status_lines(self):  # acceptance 8, 17
        lines = self.burndown()
        self.assertIn("burndown: Epic ENG-100 · live 1/3, green 0, red 1, open 0, blocked 0, parked 1", lines)
        self.assertIn("| ENG-102 | red | first seen |", lines)
        self.assertTrue(any(l.startswith("next: ENG-102 · red") for l in lines), lines)

    def test_drift_counts_base_commits_that_burn_no_ticket(self):
        self.burndown()
        self.write("docs/a.md", "spec\n")
        self.commit("docs: another spec pass")
        self.write("calc.py", (self.root / "calc.py").read_text().replace("return a + b\n\n\ndef sub",
                                                                         "return a + b  # ok\n\n\ndef sub"))
        self.commit("Merge branch 'eng-101-add' into main")
        self.write("runbooks/loop.md", "rail\n")
        self.commit("docs(agents): rail rollout", "Bigbang-Rail: abc1234")
        code, lines = self.bigbang("--only", "burndown")
        self.assertTrue(any(l.startswith("drift: 1/2 base commits since ") for l in lines), lines)

    def test_RAILS_1_splendor_gate_fails_on_strays_leftovers_and_bare_receipts(self):
        self.burndown()
        code, lines = self.bigbang("--only", "splendor")
        self.assertIn("splendor: 6/6 checks hold", lines)
        self.write("calc.py", (self.root / "calc.py").read_text() + "\n# TODO(ENG-101) tidy\n")
        self.git("add", "calc.py")
        self.git("rm", "-q", "receipts/ENG-101/result.png")
        self.commit("ENG-101: leave a todo and drop the capture")
        self.burndown()
        self.write("scratch.txt", "stray\n")
        code, lines = self.bigbang("--only", "splendor")
        self.assertTrue(any("homes: untracked paths nobody homed: scratch.txt" in l for l in lines), lines)
        self.assertTrue(any("leftovers: live ENG-101 still has TODO(ENG-101)" in l for l in lines), lines)
        self.assertTrue(any("captures: live ENG-101's receipt has no capture" in l for l in lines), lines)

    def test_RAILS_9_method_change_needs_a_passing_cold_run(self):
        self.burndown()
        self.write("runbooks/loop.md", "edited\n")
        self.commit("ENG-101: tune the loop runbook")
        self.burndown()
        lines = self.bigbang("--only", "splendor")[1]
        self.assertTrue(any("changes a method with no Cold-Run: trailer" in l for l in lines), lines)
        self.write("evals/cold/2026-12-01-loop.md", "campus: demo\nrole: cto\nsession: s1\nverdict: fail\n")
        self.write("runbooks/loop.md", "edited again\n")
        self.commit("ENG-101: tune again", "Cold-Run: evals/cold/2026-12-01-loop.md")
        self.burndown()
        lines = self.bigbang("--only", "splendor")[1]
        self.assertTrue(any("evals/cold/2026-12-01-loop.md says verdict: fail" in l for l in lines), lines)
        self.write("evals/cold/2026-12-01-loop.md", "campus: demo\nrole: cto\nsession: s2\nverdict: pass\n")
        self.write("runbooks/loop.md", "edited, cooked\n")
        self.commit("ENG-101: cooked", "Cold-Run: evals/cold/2026-12-01-loop.md")
        self.burndown()
        self.assertFalse([l for l in self.bigbang("--only", "splendor")[1] if "cold:" in l])
        self.write("runbooks/ship.md", "restamped\n")
        self.commit("restamp", "Bigbang-Rail: abc1234")
        self.burndown()
        self.assertFalse([l for l in self.bigbang("--only", "splendor")[1] if "cold:" in l])

    def test_tidy_fails_on_merged_worktrees_and_branches(self):
        self.burndown()
        self.assertFalse([l for l in self.bigbang("--only", "splendor")[1] if "tidy:" in l])
        self.git("branch", "old-merged")
        self.git("worktree", "add", "-q", str(self.home / "wt-old"), "old-merged")
        lines = self.bigbang("--only", "splendor")[1]
        self.assertTrue(any("tidy: 1 worktree(s) and 1 local branch(es) already merged into main" in l for l in lines), lines)
        self.git("worktree", "remove", str(self.home / "wt-old"))
        self.git("branch", "-d", "old-merged")
        self.assertFalse([l for l in self.bigbang("--only", "splendor")[1] if "tidy:" in l])

    def test_RAILS_17_receipt_kinds_name_their_evidence(self):
        def splendor(journey, *extra):
            self.write("receipts/ENG-101/journey.md", journey)
            for name in extra:
                self.write(f"receipts/ENG-101/{name}", "$ python3 -m unittest -k ENG_101\nexit 0\n")
            self.git("add", "receipts")
            self.commit(f"ENG-101: receipt {journey.strip()}")
            self.burndown()
            return self.bigbang("--only", "splendor")[1]
        lines = splendor("kind: fix\n")
        self.assertTrue(any("ENG-101's fix receipt lacks the repro test red before the fix" in l for l in lines), lines)
        self.assertIn("splendor: 6/6 checks hold", splendor("kind: fix\n", "red.txt", "green.txt"))
        lines = splendor("kind: upgrade\n")
        self.assertTrue(any("upgrade receipt lacks the same eval or benchmark before and after" in l for l in lines), lines)
        self.assertIn("splendor: 6/6 checks hold", splendor("kind: upgrade\n", "before.txt", "after.txt"))
        lines = splendor("kind: vibes\n")
        self.assertTrue(any("receipt names kind `vibes`" in l for l in lines), lines)
        lines = splendor("kind: ui\n")  # result.png alone proves nothing about the layout
        self.assertTrue(any("ui receipt lacks a screenshot, GIF or video of the visible result and layout.txt" in l
                            for l in lines), lines)
        self.write("receipts/ENG-101/layout.txt", 'overlaps: 1 · rows 2 · width 390\n- row: "now" × "…"\n')
        lines = splendor("kind: ui\n")
        self.assertTrue(any("ENG-101's layout.txt reports overlapping parts" in l for l in lines), lines)
        self.write("receipts/ENG-101/layout.txt", "overlaps: 0 · rows 2 · width 1280\noverlaps: 0 · rows 2 · width 390\n")
        self.assertIn("splendor: 6/6 checks hold", splendor("kind: ui\n"))

    def test_overlap_probe_finds_a_covered_time_and_a_spilled_detail(self):
        # A unit test must never start the owner's installed GUI application.
        chrome = os.environ.get("BIGBANG_HEADLESS_BROWSER") or shutil.which("chrome-headless-shell")
        if not chrome:
            cache = Path.home() / ("Library/Caches/ms-playwright" if sys.platform == "darwin" else ".cache/ms-playwright")
            shells = sorted(cache.glob("chromium_headless_shell-*/**/chrome-headless-shell"))
            chrome = str(shells[-1]) if shells else None
        if not chrome:
            self.skipTest("no dedicated headless shell; set BIGBANG_HEADLESS_BROWSER")
        probe = (HERE / "overlap.js").read_text()

        ROWS = ("<ul><li><span>Hermes 12</span><span>now</span><button class=menu>…</button>"
                "<div class=detail>idle · no model</div></li><li><span>Hermes 11</span><span>3m</span></li></ul>")

        def run(menu_css, rows=ROWS):
            page = self.root / "fx.html"
            page.write_text("<!doctype html><style>body{font:14px sans-serif;margin:0}ul{margin:0;padding:0;width:120px}"
                            "li{display:flex;gap:4px;height:24px;position:relative;list-style:none}" + menu_css + "</style>"
                            + rows
                            + f"<pre id=out></pre><script>{probe}\ndocument.getElementById('out').textContent = overlaps();</script>")
            with tempfile.TemporaryDirectory(prefix="layout-browser-", dir=self.home) as profile:
                result = subprocess.run([chrome, "--headless", "--disable-gpu", "--no-first-run",
                    f"--user-data-dir={profile}", "--dump-dom", page.as_uri()],
                    capture_output=True, text=True, timeout=60)
            self.assertEqual(result.returncode, 0, result.stderr[-1500:])
            import html as H
            import re
            output = re.search(r'<pre id="out">(.*?)</pre>', result.stdout, re.S)
            self.assertIsNotNone(output, "Headless shell returned no probe output: " + result.stderr[-1000:])
            return H.unescape(output.group(1))
        broken = run(".menu{position:absolute;right:0;width:40px}.detail{position:absolute;top:20px;height:30px}")
        self.assertTrue(broken.startswith("overlaps: 3 · rows 2"), broken)
        self.assertIn('"now" × "…"', broken)
        self.assertIn('"idle · no model" × row "Hermes 11', broken)
        clean = run("ul{width:220px}.detail{display:none}")  # at 120px "Hermes 12" wraps into the next row
        self.assertTrue(clean.startswith("overlaps: 0 · rows 2"), clean)
        ring = run("ul{width:220px}.detail{display:none}li{gap:1px}.menu{outline:2px solid #9cf;outline-offset:2px}")
        # MVP0a-22: the boxes sit 1px apart, but the focus ring painted 4px past the button crosses its neighbour
        self.assertIn('"now" × "…"', ring)
        self.assertFalse(ring.startswith("overlaps: 0"), ring)
        # A "+" laid over the end of a wide group button by design clashes only when it covers the button's text.
        group = ("<ul><li><button class=tab style='width:200px;text-align:left'>{}</button>"
                 "<button class=add style='position:absolute;left:170px;width:24px'>+</button></li></ul>")
        self.assertTrue(run("ul{width:220px}", group.format("Hermes")).startswith("overlaps: 0"))
        self.assertIn('"+"', run("ul{width:220px}", group.format("Antigravity agent long name")))

    def test_RAILS_19_child_tickets_count_and_hidden_ids_fail(self):
        import burndown as B
        text = ("## Epic: ENG-100 · Ship · benchmark: all\nOrder: ENG-101\n"
                "- ENG-101 · entry: `app` · visible: the list\n  - **Tickets:**\n"
                "    - ENG-102 · `ui:ENG-102` · the list loads under 1 s\n    - ENG0a-3 · `ui:ENG0a-3` · sorted\n")
        rail = {"ids": {"pattern": "ENG-[0-9]+"}}
        roadmap = B.Roadmap(text, rail)
        self.assertEqual(roadmap.order, ["ENG-101", "ENG-102"])
        self.assertEqual(roadmap.by_id["ENG-102"]["fields"]["entry"], "`app`")  # walks its parent's journey
        self.assertEqual([f.problem for f in roadmap.fails(rail)],
                         ["ROADMAP.md:6: `ENG0a-3` does not match [ids] pattern `ENG-[0-9]+`"])

    def test_RAILS_38_live_needs_a_receipt_that_names_the_served_host(self):
        rail = (self.root / "guardrail.toml").read_text()
        self.write("guardrail.toml", rail + '\n[receipts]\ndir = "receipts"\nserved = "hot.example.internal"\n'
                   if "[receipts]" not in rail else rail.replace("[receipts]", '[receipts]\nserved = "hot.example.internal"', 1))
        self.commit("serve check")
        self.burndown()
        row = json.loads((self.root / ".harness/burndown.jsonl").read_text().splitlines()[-1])
        self.assertIn("names the served host hot.example.internal", row["why"]["ENG-101"])  # a fixture receipt is not live
        self.write("receipts/ENG-101/journey.md", "Walked https://hot.example.internal: the screen said ok\n")
        self.commit("receipt on the served host")
        self.burndown()
        row = json.loads((self.root / ".harness/burndown.jsonl").read_text().splitlines()[-1])
        self.assertNotIn("ENG-101", row.get("why", {}))

    def test_live_needs_a_committed_receipt(self):
        self.git("rm", "-rq", "receipts")
        self.commit("drop the receipt")
        lines = self.burndown()
        self.assertIn("| ENG-101 | green | first seen |", lines)
        row = json.loads((self.root / ".harness/burndown.jsonl").read_text().splitlines()[-1])
        self.assertEqual(row["why"], {"ENG-101": "no receipt in receipts/ENG-101/"})
        self.write("receipts/ENG-101/journey.md", "uncommitted\n")
        lines = self.burndown()
        self.assertTrue(any("live 0/3" in l for l in lines), lines)

    def test_brief_links_receipts_and_status_shots(self):
        self.burndown()
        self.write(".harness/status/now.png", "png")
        self.write(".harness/handoff-ENG-110.md", "status: ready\nNext: walk subtraction.\n")
        lines = []
        with chdir(self.root):
            code = M.main(self.kit, self.pack, ["brief"], out=lines.append)
        text = "\n".join(lines)
        self.assertEqual(code, 0, text)
        self.assertIn("# Shot brief · Epic ENG-100", text)
        self.assertIn("| ENG-101 | live | [journey](receipts/ENG-101/journey.md) · ![result](receipts/ENG-101/result.png) |", text)
        self.assertIn("| ENG-102 | red | — |", text)
        self.assertIn("![status](", text)
        self.assertIn("Cached handoff: [ENG-110](.harness/handoff-ENG-110.md) · ready", text)
        self.assertIn("next: ENG-102", text)
        self.assertEqual((self.root / ".harness/brief.md").read_text().rstrip("\n"), text)
        self.assertIn("spend: unmeasured · fix: run fix pits", text)
        self.write(".harness/pits.jsonl", json.dumps({"session": "a", "input": 1000, "output": 10}) + "\n"
                   + json.dumps({"session": "a", "input": 3000, "output": 30}) + "\n"
                   + json.dumps({"session": "b", "input": 2000, "output": 20, "startup": 100, "calls": 4}) + "\n")
        lines = []
        with chdir(self.root):
            M.main(self.kit, self.pack, ["brief"], out=lines.append)
        self.assertIn("spend: 2 session(s) measured · input 5,000 · output 50 · 5,000 input per live ticket"
                      " · startup 100/call, 8% of input", "\n".join(lines))
        self.assertTrue(lines[-1].splitlines()[-1].startswith("next: ENG-102"))

        self.write("ROADMAP.md", ROADMAP.replace("add and sub live", "sub and add live"))
        lines = []
        with chdir(self.root):
            self.assertEqual(M.main(self.kit, self.pack, ["brief"], out=lines.append), 1)
        self.assertIn("current base and roadmap", "\n".join(lines))

    def test_RAILS_8_brief_prints_owner_stars(self):
        def brief():
            self.burndown()
            lines = []
            with chdir(self.root):
                M.main(self.kit, self.pack, ["brief"], out=lines.append)
            return "\n".join(lines)
        self.assertIn("splendor: unrated", brief())
        self.write("receipts/ENG-101/stars.json", json.dumps({"stars": 4, "by": "owner", "at": "2026-12-01"}))
        self.commit("ENG-101: owner rates it")
        self.assertIn("splendor: 4.0/5 · 1 rated · 0 unrated", brief())
        self.write("receipts/ENG-101/stars.json", json.dumps({"stars": 5, "by": "cto", "at": "2026-12-01"}))
        self.commit("ENG-101: an agent rates itself")
        self.assertIn("splendor: unrated · ignored ENG-101 (only the owner rates)", brief())

    def test_budget_gate_fails_over_per_ticket_and_flat_burndown(self):
        self.assertFalse([l for l in self.burndown() if "[budget]" in l])
        self.write(".harness/pits.jsonl", json.dumps({"session": "a", "input": 3000, "ts": "2026-01-01T00:00:00Z"})
                   + "\n" + json.dumps({"session": "b", "input": 2000, "ts": "2026-01-01T00:00:00Z"}) + "\n")
        import re
        folder = Path(self.home) / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(self.root.resolve()))
        folder.mkdir(parents=True)
        (folder / "s.jsonl").write_text("\n".join(json.dumps({"type": "assistant", "timestamp": "2099-01-01T00:00:00Z",
            "message": {"id": f"m{i}", "usage": {"input_tokens": 2500}}}) for i in range(2)) + "\n")
        import burndown
        patch = mock.patch.object(burndown.LEDGER, "PROJECTS", Path(self.home) / "projects")
        patch.start()
        self.addCleanup(patch.stop)
        codex = Path(self.home) / "codex"
        patch = mock.patch.object(burndown.LEDGER, "CODEX", codex)
        patch.start()
        self.addCleanup(patch.stop)
        rail = self.root / "guardrail.toml"
        text = rail.read_text()
        self.assertEqual(text.count("\n[budget]"), 1)  # the template declares the table, its keys commented out
        rail.write_text(text.replace("\n[budget]", "\n[budget]\nper_live_ticket = 1000\nflat_stop = 2000\n", 1))
        lines = self.burndown()
        self.assertTrue(any("spend 5,000 input for 1 live ticket(s), over [budget] per_live_ticket 1,000" in l
                            for l in lines), lines)
        self.assertTrue(any("burndown flat: 5,000 input spent since the live count last rose" in l
                            for l in lines), lines)
        self.write(".harness/sessions.jsonl", json.dumps({"op": "start", "role": "cto", "name": "cto-2", "id": "x",
                                                          "ts": "2099-06-01T00:00:00Z"}) + "\n")
        self.assertTrue([l for l in self.burndown() if "burndown flat" in l])
        import loop
        dispatch = []
        self.assertEqual(loop.ledger_main(self.root, ["start", "ceo", "replacement", "new"], dispatch.append), 1)
        self.assertTrue(any("FAIL: ledger: burndown flat" in line for line in dispatch), dispatch)
        self.assertNotIn("replacement", (self.root / ".harness/sessions.jsonl").read_text())
        rail.write_text(rail.read_text().replace("per_live_ticket = 1000", "per_live_ticket = 9000")
                        .replace("flat_stop = 2000", "flat_stop = 9000"))
        self.assertFalse([l for l in self.burndown() if "[budget]" in l])
        rollout = codex / "sessions" / "rollout-test.jsonl"
        rollout.parent.mkdir(parents=True)
        event = {"timestamp": "2099-06-02T00:00:00Z", "type": "token_usage_record", "payload": {
            "thread_id": "codex", "response_id": "same-reply", "usage": {"input_tokens": 4100, "output_tokens": 1}}}
        rollout.write_text("\n".join(json.dumps(row) for row in [
            {"type": "session_meta", "payload": {"id": "codex", "cwd": str(self.root)}}, event, event]) + "\n")
        self.assertTrue(any("burndown flat: 9,100 input" in l for l in self.burndown()))

    def test_ledger_dispatch_waits_for_cached_goal_recovery(self):
        import loop

        path = ".harness/handoff-ENG-110.md"
        args = ["start", "cto", "replacement", "session-1", "ENG-110"]
        lines = []
        self.write(path, "status: re-rail\nThe same repro stayed flat after handoff.\n")
        self.assertEqual(loop.ledger_main(self.root, args, lines.append), 1)
        self.assertIn("goal ENG-110 handoff is re-rail", lines[-1])
        self.assertFalse((self.root / loop.LEDGER).is_file())
        self.write(path, "status: ready\nBaseline checked. Next: walk subtraction.\n")
        self.assertEqual(loop.ledger_main(self.root, args, lines.append), 0)

    def test_campus_projection_compiles_once_and_brief_names_role_loads(self):
        self.burndown()
        self.pack.domains["web"] = ["frontend-design", "mcp:chrome-devtools"]
        lines = []
        with chdir(self.root):
            M.main(self.kit, self.pack, ["brief"], out=lines.append)
        text = "\n".join(lines)
        self.assertIn("- ceo: first: load /bigbang", text)
        self.assertIn("- goldfish: first: load /ponytail", text)
        self.assertIn("- domain skills (web): /frontend-design", text)
        self.assertNotIn("chrome-devtools", text)

    def test_same_base_sha_appends_one_row(self):  # acceptance 9
        first = self.burndown()
        second = self.burndown()
        rows = (self.root / ".harness/burndown.jsonl").read_text().splitlines()
        self.assertEqual(len(rows), 1)
        self.assertEqual(first, second)

    def test_red_gate_still_prints_burndown(self):  # acceptance 15
        self.git("checkout", "-qb", "eng-102-sub")
        self.write("calc.py", "def add(a, b):\n    return a - b\n")
        self.commit("ENG-102: wip")
        code, lines = self.bigbang()
        self.assertEqual(code, 1)
        self.assertTrue(any(l.startswith("FAIL: gate: red") for l in lines))
        self.assertTrue(any(l.startswith("next: ENG-102") for l in lines), lines)

    def test_any_id_convention_gives_the_same_states(self):  # acceptance 16
        linear = self.burndown()[0]
        rail = self.root / "guardrail.toml"
        rail.write_text(rail.read_text().replace('pattern = "[A-Z][A-Z0-9]*-[0-9]+"',
                                                 'pattern = "(EPIC|S|BUG)-?[0-9]+"'))
        mapping = {"ENG-100": "EPIC-1", "ENG-101": "S1", "ENG-102": "BUG-7", "ENG-103": "S3", "ENG-110": "S10"}
        roadmap, tests = ROADMAP, (self.root / "test_tickets.py").read_text()
        for old, new in mapping.items():
            roadmap = roadmap.replace(old, new)
            tests = tests.replace("_" + old.replace("-", "_") + "_", "_" + new.replace("-", "_") + "_")
        self.write("ROADMAP.md", roadmap)
        self.write("test_tickets.py", tests)
        self.git("mv", "receipts/ENG-101", "receipts/S1")
        self.commit("custom ids", "Owner-Approved: owner")
        custom = self.burndown()[0]
        self.assertEqual(linear.replace("ENG-100", "EPIC-1").split(" (was")[0], custom.split(" (was")[0])

    def test_tag_delimiters_keep_ids_apart(self):  # acceptance 16
        self.write("test_tickets.py", "import unittest\n\n\nclass T(unittest.TestCase):\n"
                                      "    def test_ENG_1011_other(self):\n        pass\n")
        self.commit("only a longer id is tagged")
        lines = self.burndown()
        self.assertIn("burndown: Epic ENG-100 · live 0/3, green 0, red 0, open 2, blocked 0, parked 1", lines[0])

    def test_rejected_id_fails_with_its_line(self):  # acceptance 16
        self.write("ROADMAP.md", ROADMAP.replace("- ENG-103", "- eng103"))
        self.commit("bad id", "Owner-Approved: owner")
        lines = self.burndown()
        self.assertTrue(any("ROADMAP.md:7: `eng103` does not match [ids] pattern" in l for l in lines), lines)

    def test_sync_runs_export_only_when_asked(self):  # acceptance 17
        marker = self.home / "exported.json"
        rail = self.root / "guardrail.toml"
        rail.write_text(rail.read_text().replace('# export = "scripts/push-states.sh"',
                                                 f'export = "cat > {marker}"'))
        self.commit("export", "Owner-Approved: owner")
        self.burndown()
        self.assertFalse(marker.exists())
        self.write("note.md", "move base\n")
        self.commit("move base")
        self.bigbang("--only", "burndown", "--sync")
        self.assertEqual(json.loads(marker.read_text())["states"]["ENG-101"], "live")

    def test_req_is_optional_without_the_intake_domain(self):
        self.write("ROADMAP.md", ROADMAP.replace("req: R9", "").replace(" · req: R1 · ", " · ")
                   .replace("req: R1, R2 · ", "").replace("req: R2 · ", ""))
        self.commit("chat: drop req", "Owner-Approved: owner")
        code, lines = self.bigbang("--only", "burndown")
        self.assertIn("ok: burndown", lines)
        code, lines = self.bigbang("--only", "goals")
        self.assertTrue(any("has no `req:`" in l for l in lines), lines)

    def test_roadmap_template_is_a_session_brief(self):
        text = (HERE / "templates/ROADMAP.md").read_text()
        self.assertIn("Start a session with `@ROADMAP.md`", text)
        self.assertLessEqual(len(text.splitlines()), 20)

    def test_intake_is_verbatim_and_traced(self):  # acceptance 13, 14
        page = (self.root / "docs/specs/requirements.md").read_text()
        self.assertIn("> add numbers\n> and subtract them\n", page)
        words = self.home / "again.txt"
        words.write_text("add numbers\nand subtract them\n")
        lines = []
        with chdir(self.root):
            M.main(self.kit, self.pack, ["goals", str(words)], out=lines.append)
        self.assertEqual(lines, ["ok: goals: already R1"])
        code, lines = self.bigbang("--only", "goals")
        self.assertIn("ok: goals", lines)
        self.write("ROADMAP.md", ROADMAP.replace("req: R2 · entry: `mul", "req: R9 · entry: `mul")
                   .replace("- ENG-101 · req: R1 · ", "- ENG-101 · "))
        code, lines = self.bigbang("--only", "goals")
        fails = [l for l in lines if l.startswith("FAIL: goals")]
        self.assertTrue(any("ENG-101 has no `req:`" in f for f in fails), fails)
        self.assertTrue(any("ENG-103 cites unknown R9" in f for f in fails), fails)
        words.write_text("divide as well\n")
        with chdir(self.root):
            M.main(self.kit, self.pack, ["goals", str(words)], out=lambda _: None)
        code, lines = self.bigbang("--only", "goals")
        self.assertIn("uncovered: R3", lines)


class LedgerTests(Repo):
    def wt(self, name):
        """A linked worktree on its own branch, where a goldfish writes."""
        if not (self.root / ".git").exists():
            self.git("init", "-q", "-b", "main")
            self.git("commit", "-qm", "init", "--allow-empty")
        self.git("worktree", "add", "-q", f".worktrees/{name}", "-b", name)
        return self.root / ".worktrees" / name

    def test_one_live_swe_and_stale_entries_stop_blocking(self):  # acceptance 10
        a, b = self.wt("a"), self.wt("b")
        t0 = datetime(2026, 11, 27, 10, tzinfo=timezone.utc)
        out = []
        self.assertEqual(L.ledger_main(a, ["start", "swe", "a", "s1"], out.append, t0), 0)
        self.assertEqual(L.ledger_main(b, ["start", "swe", "b", "s2"], out.append, t0), 1)
        self.assertIn("a is the live swe", out[-1])
        later = t0 + timedelta(hours=4)
        self.assertEqual(L.ledger_main(b, ["start", "swe", "b", "s2"], out.append, later), 0)
        self.assertTrue((self.root / L.LEDGER).is_file())
        rows = (self.root / L.LEDGER).read_text().splitlines()
        rows.append(json.dumps({"ts": "2026-11-27T14:00:00Z", "op": "start", "role": "swe", "name": "c", "id": "x"}))
        (self.root / L.LEDGER).write_text("\n".join(rows) + "\n")
        self.assertEqual(L.doubles(self.root, 3, later), {"swe": ["b", "c"]})

    def test_goldfish_run_in_parallel_per_ticket_up_to_the_cap(self):
        a, b, c = self.wt("a"), self.wt("b"), self.wt("c")
        (self.root / "guardrail.toml").write_text("[loop]\nswe = 2\n")
        t0 = datetime(2026, 11, 27, 10, tzinfo=timezone.utc)
        out = []
        self.assertEqual(L.ledger_main(a, ["start", "swe", "a", "s1", "T-1"], out.append, t0), 0)
        self.assertEqual(L.ledger_main(b, ["start", "swe", "b", "s2", "T-1"], out.append, t0), 1)
        self.assertIn("a holds ticket T-1", out[-1])
        self.assertEqual(L.ledger_main(b, ["start", "swe", "b", "s2", "T-2"], out.append, t0), 0)
        self.assertEqual(L.ledger_main(c, ["start", "swe", "c", "s3", "T-3"], out.append, t0), 1)
        self.assertIn("([loop] swe = 2)", out[-1])
        self.assertEqual(L.doubles(self.root, 3, t0, {"loop": {"swe": 2}}), {})
        self.assertEqual(L.ledger_main(self.root, ["start", "cto", "x", "s9"], out.append, t0), 0)
        self.assertEqual(L.ledger_main(self.root, ["start", "cto", "y", "s8"], out.append, t0), 1)

    def test_RAILS_7_worktree_progress_is_never_dropped(self):
        a = self.wt("a")
        t0 = datetime(2026, 11, 27, 10, tzinfo=timezone.utc)
        out = []
        self.assertEqual(L.ledger_main(a, ["start", "swe", "a", "s1", "T-1"], out.append, t0), 0)
        (a / "work.py").write_text("x = 1\n")
        self.assertEqual(L.ledger_main(a, ["park", "a"], out.append, t0), 1)
        self.assertIn("leaves uncommitted work", out[-1])
        self.assertEqual(L.unsaved(self.root, 3, t0), [])
        later = t0 + timedelta(hours=4)
        self.assertEqual([(p.name, n) for p, n in L.unsaved(self.root, 3, later)], [("a", 1)])
        sh(["git", "add", "-A"], a)
        sh(["git", "commit", "-qm", "WIP: T-1"], a)
        self.assertEqual(L.ledger_main(a, ["park", "a"], out.append, t0), 0)
        self.assertEqual(L.unsaved(self.root, 3, later), [])

    def test_RAILS_37_a_dirty_main_checkout_with_no_live_owner_is_unsaved_work(self):
        a = self.wt("a")
        t0 = datetime(2026, 11, 27, 10, tzinfo=timezone.utc)
        (self.root / "lab.md").write_text("owner edit\n")
        self.assertEqual(L.unsaved(self.root, 3, t0), [])  # the gate over linked worktrees is unchanged
        self.assertEqual(L.main_unowned(self.root, 3, t0), 1)
        out = []
        L.graph(self.root, 3, out.append, t0)
        self.assertIn("main checkout holds 1 uncommitted file(s)", out[0])
        self.assertEqual(L.ledger_main(self.root, ["start", "ceo", "c", "s0"], out.append, t0), 0)
        self.assertEqual(L.main_unowned(self.root, 3, t0), 0)  # a live CEO in the main checkout owns it

    def test_worktree_graph_one_writer_per_worktree(self):
        a = self.wt("a")
        t0 = datetime(2026, 11, 27, 10, tzinfo=timezone.utc)
        out = []
        self.assertEqual(L.ledger_main(self.root, ["start", "swe", "m", "s0"], out.append, t0), 1)
        self.assertIn("own worktree, not the main checkout", out[-1])
        (self.root / "guardrail.toml").write_text("[loop]\nswe = 2\n")
        self.assertEqual(L.ledger_main(a, ["start", "swe", "a", "s1", "T-1"], out.append, t0), 0)
        self.assertEqual(L.ledger_main(a, ["start", "swe", "a2", "s2", "T-2"], out.append, t0), 1)
        self.assertIn("a already writes in", out[-1])
        self.assertEqual(L.ledger_main(self.root, ["start", "cto", "cto", "s9"], out.append, t0), 0)
        lines = []
        self.assertEqual(L.ledger_main(a, ["graph"], lines.append, t0), 0)
        self.assertEqual(lines, ["graph: cto cto · project (main)", "graph: swe a [T-1] · a (a)"])

    def test_shared_checkout_stays_on_base_while_sessions_run(self):
        self.git("init", "-q", "-b", "main")
        self.bigbang("web", "--compass", "babysitter")
        self.git("add", "-A")
        self.git("commit", "-qm", "init", "--allow-empty")
        self.assertEqual(L.ledger_main(self.root, ["start", "cto", "cto", "s1"], lambda _: None), 0)
        self.git("switch", "-qc", "docs/x")
        code, lines = self.bigbang("--only", "babysitter")
        self.assertTrue(any("the shared checkout is on `docs/x`, not `main`" in l for l in lines), lines)

class FlowTests(unittest.TestCase):
    def test_REF_9_core_runbooks_are_step_skills_and_the_rest_sit_in_the_suite(self):
        skills = HERE.parent.parent
        for step in ("sketch", "build", "ship", "check"):
            self.assertTrue((skills / step / "SKILL.md").is_file(), step)
            self.assertTrue((skills / step / "PACK.md").is_file(), step)
        for name in ("sketch", "build", "ship", "check", "kit", "fix"):
            self.assertFalse((skills / name / "runbooks").exists(), f"{name}: its core runbook is its SKILL.md")
        self.assertFalse((HERE / "templates/runbooks").exists(), "campuses get no runbook copies")
        self.assertEqual([], [str(p) for p in (skills / "suite").rglob("SKILL.md") if len(p.relative_to(skills / "suite").parts) not in (2, 3)])  # a skill, or a group's skill
        for book in (skills / "suite").glob("*.md"):
            self.assertRegex(book.read_text(), r"(?m)^Trigger: ", book)

    def test_REF_19_every_vendor_tier_is_named_in_the_role_table(self):
        import tomllib
        shots = (HERE.parent.parent / "suite/fat/shots.md").read_text()
        table = shots.split("| Role | Model / effort", 1)[1].split("\n\n", 1)[0]
        vendors = tomllib.loads((HERE / "vendors.toml").read_text())
        for vendor, entry in vendors.items():
            if isinstance(entry, dict) and "tiers" in entry:
                self.assertEqual(set(entry["tiers"]), set(entry.get("names", {})), f"{vendor}: names cover each tier")
                for tier, names in entry["names"].items():
                    for name in names:
                        self.assertIn(name, table, f"{vendor} {tier} tier {name} is missing from the role table")


class ContractTests(unittest.TestCase):
    def test_every_contract_names_a_check_that_exists(self):
        import re
        repo = HERE.parent.parent.parent
        table = (repo / "draft/contracts.md").read_text()
        tests = "\n".join(p.read_text() for p in repo.glob("skills/**/*_test.py"))
        rows = [r for r in table.splitlines() if r.startswith("| ") and not r.startswith(("| Contract", "| ---"))]
        self.assertGreater(len(rows), 10)
        for row in rows:
            check = row.split(" | ")[2]
            for name in re.findall(r"`(test_[a-z0-9_]+)`", check):
                self.assertIn(f"def {name}(", tests, name)
            if not re.search(r"`test_", check):
                self.assertTrue(check.startswith("runbook: "), row)


class DevenvTests(Repo):
    def test_browser_mcp_gets_headless_and_browsers_are_capped(self):
        self.git("init", "-q", "-b", "main")
        self.bigbang("web")
        self.write(".mcp.json", json.dumps({"mcpServers": {"chrome-devtools": {
            "type": "stdio", "command": "true", "args": ["-y", "chrome-devtools-mcp@1.12.0", "--isolated"]}}}))
        code, lines = self.bigbang("--only", "devenv")
        self.assertIn("done: devenv: add --headless to chrome-devtools in .mcp.json", lines)
        args = json.loads((self.root / ".mcp.json").read_text())["mcpServers"]["chrome-devtools"]["args"]
        self.assertIn("--headless", args)
        ps = ("1 /Applications/Chrome --enable-automation --user-data-dir=/t/a\n"
              "2 /Applications/Chrome --type=renderer --enable-automation\n"
              "3 /Applications/Chrome --enable-automation --headless\n"
              "4 /Applications/Chrome --enable-automation --headless\n")
        with mock.patch.object(D, "ps_text", lambda root: ps):
            code, lines = self.bigbang("--only", "devenv")
        self.assertTrue(any("1 automated browser(s) run headed: pids 1" in l for l in lines), lines)
        self.assertTrue(any("3 automated browsers run, over [devenv] browsers = 2" in l for l in lines), lines)

class ToolsTests(Repo):
    def test_declared_tools_read_installed_or_missing(self):
        self.python_project()
        rail = self.root / "guardrail.toml"
        rail.write_text(rail.read_text().replace('cli = []', 'cli = ["git", "no-such-tool-xyz"]', 1))
        code, lines = self.bigbang("--only", "domains")
        text = "\n".join(lines)
        self.assertIn("tools: cli git installed · cli no-such-tool-xyz missing", text)
        self.assertIn("tool no-such-tool-xyz declared in [tools] cli is missing: not on PATH", text)


class TankTests(Repo):
    def setUp(self):
        super().setUp()
        self.python_project("--compass", "tanks")

    def test_the_tank_suite_lives_where_guardrail_names_it(self):
        rail = self.root / "guardrail.toml"
        rail.write_text(rail.read_text().replace("[tanks]\n", '[tanks]\ndir = ".harness/tanks"\n', 1))
        shutil.rmtree(self.root / "tanks")
        self.bigbang()  # the first run writes the sample case, the second runs it
        code, lines = self.bigbang()
        self.assertTrue((self.root / ".harness/tanks/cases.json").is_file(), lines)
        self.assertIn('".harness/tanks/oracle/gate-red-test.sh"', (self.root / ".harness/tanks/cases.json").read_text())
        self.assertTrue((self.root / ".harness/tanks/card.json").is_file(), lines)
        self.assertFalse((self.root / "tanks").exists())
        self.assertFalse([l for l in lines if "cases.json missing" in l or "card.json missing" in l], lines)  # paid-tank fails remain: $0 run

    def test_without_paid_only_the_oracle_runs_and_paid_tanks_fail(self):  # acceptance 4
        self.assertTrue((self.root / T.CASES).is_file())
        code, lines = self.bigbang()
        card = json.loads((self.root / T.CARD).read_text())
        self.assertEqual(list(card["tanks"]), ["oracle"])
        self.assertEqual(card["tanks"]["oracle"]["pass_rate"], 1.0)
        self.assertEqual(card["tanks"]["oracle"]["cost_usd"], 0.0)
        self.assertIn("codex", card["unmeasured"])
        self.assertTrue(any("has no run for claude-code · fix: bigbang --paid" in l for l in lines), lines)

    def test_codex_usage_reads_turn_completed_and_counts_cache_once(self):
        ok = ('{"type":"thread.started","thread_id":"t"}\n{"type":"turn.started"}\n'
              '{"type":"turn.completed","usage":{"input_tokens":100,"cached_input_tokens":80,'
              '"output_tokens":7,"reasoning_output_tokens":3}}\n')
        row = T.codex_usage(ok)
        self.assertEqual((row["input"], row["cache_read"], row["output"], row["turns"], row["error"]),
                         (20, 80, 7, 1, False))
        failed = ('{"type":"turn.started"}\n{"type":"error","message":"You hit your usage limit."}\n'
                  '{"type":"turn.failed","error":{"message":"limit"}}\n')  # the shape of the 2026-11-27 capture
        self.assertTrue(T.codex_usage(failed)["error"])
        self.assertEqual(T.codex_usage(failed)["input"], 0)

    def test_agy_usage_reads_the_result_object_and_flags_quota(self):
        failed = ('error: Individual quota reached. Please upgrade your subscription. Resets in 67h4m56s.\n'
                  '{"conversation_id":"c","status":"ERROR","response":"","num_turns":1,"usage":{"input_tokens":0,'
                  '"output_tokens":0,"thinking_tokens":0,"cache_read_tokens":0,"total_tokens":0},'
                  '"finished_reason":"error"}\n')  # the shape of the 2026-11-30 capture
        self.assertTrue(T.agy_usage(failed)["error"])
        self.assertTrue(T.QUOTA.search(failed))
        ok = ('{"status":"DONE","num_turns":3,"usage":{"input_tokens":50,"output_tokens":7,"thinking_tokens":3,'
              '"cache_read_tokens":400,"total_tokens":460}}')
        row = T.agy_usage(ok)
        self.assertEqual((row["input"], row["cache_read"], row["output"], row["turns"], row["error"]),
                         (50, 400, 10, 3, False))
        self.assertIn("antigravity", T.unmeasured(["antigravity"]))

    def test_RAILS_24_codex_cumulative_usage_preserves_subsets_without_double_count(self):
        events = [{"type": "thread.started", "thread_id": "fixture"}]
        for total, cached, written, output in ((100, 80, 0, 7), (180, 130, 10, 14)):
            events.append({"type": "turn.completed", "usage": {
                "input_tokens": total, "cached_input_tokens": cached,
                "cache_write_input_tokens": written, "output_tokens": output,
                "reasoning_output_tokens": 3}})
        row = T.codex_usage("\n".join(map(json.dumps, events)))
        self.assertFalse(row["error"])
        self.assertEqual((row["input"], row["cache_read"], row["cache_write"], row["output"]),
                         (40, 130, 10, 14))
        self.assertEqual(T.tokens(row), 194)

    def test_RAILS_24_codex_rejects_invalid_or_ambiguous_usage(self):
        good = {"input_tokens": 10, "cached_input_tokens": 4, "output_tokens": 3,
                "reasoning_output_tokens": 1}
        for bad in ({}, {**good, "input_tokens": True}, {**good, "input_tokens": -1},
                    {**good, "cached_input_tokens": 11}, {**good, "reasoning_output_tokens": 4}):
            stream = "\n".join(map(json.dumps, [{"type": "thread.started", "thread_id": "t"},
                                      {"type": "turn.completed", "usage": bad}]))
            self.assertTrue(T.codex_usage(stream)["error"], bad)
        for stream in ("not json", "[]", json.dumps({"type": "turn.completed", "usage": good})):
            self.assertTrue(T.codex_usage(stream)["error"])

    def test_RAILS_24_codex_command_requires_explicit_model_and_effort(self):
        with self.assertRaises(ValueError):
            T.codex_command("work")
        command = T.codex_command("work", model="gpt-6-luna", effort="low")
        self.assertEqual(command[command.index("--model") + 1], "gpt-6-luna")
        self.assertIn("model_reasoning_effort=low", command)

    def test_RAILS_24_failed_process_cannot_pass_from_a_correct_repository(self):
        case = json.loads((self.root / T.CASES).read_text())[0]
        def runner(command, cwd, **kwargs):
            sh(["sh", str(self.root / case["oracle"])], cwd, env=kwargs.get("env"))
            return subprocess.CompletedProcess(command, 1, json.dumps({
                "usage": {"input_tokens": 10, "output_tokens": 2}, "total_cost_usd": 0.01}), "failed")
        row = T.run_one(self.root, case, "claude-code", 0, runner)
        self.assertFalse(row["pass"])
        evidence = self.root / row["evidence"]
        self.assertEqual((evidence / "stderr.txt").read_text(), "failed")
        self.assertEqual(json.loads((evidence / "run.json").read_text())["exit_code"], 1)

    def test_RAILS_24_codex_preflight_refuses_unconfigured_paid_calls(self):
        ctx = SimpleNamespace(root=self.root, rail=__import__("base").read_rail(self.root), cases=None)
        with mock.patch.object(T, "run_one") as run:
            with self.assertRaisesRegex(RuntimeError, "Codex"):
                T.run_suite(ctx, ["codex"])
            run.assert_not_called()

    def test_RAILS_24_missing_usage_or_failed_decoder_cannot_pass_the_grader(self):
        case = json.loads((self.root / T.CASES).read_text())[0]
        for payload in ({}, {"is_error": True, "num_turns": 1,
                             "usage": {"input_tokens": 10, "output_tokens": 2}}):
            def runner(command, cwd, **kwargs):
                sh(["sh", str(self.root / case["oracle"])], cwd, env=kwargs.get("env"))
                return subprocess.CompletedProcess(command, 0, json.dumps(payload), "")
            self.assertFalse(T.run_one(self.root, case, "claude-code", 0, runner)["pass"])

    def test_RAILS_24_codex_preflight_prices_and_cap_are_checked_before_dispatch(self):
        for price, cap in (({}, 5), ({"input": -1, "output": 1}, 5),
                           ({"input": 1, "output": float("nan")}, 5),
                           ({"input": 1, "output": 1}, 0)):
            rail = __import__("base").read_rail(self.root)
            rail["tanks"].update(codex={"model": "gpt-6-luna", "effort": "low"},
                                 price={"codex": price}, max_cost_usd=cap)
            ctx = SimpleNamespace(root=self.root, rail=rail, cases=None)
            with mock.patch.object(T, "run_one") as run:
                with self.assertRaises(RuntimeError):
                    T.run_suite(ctx, ["codex"])
                run.assert_not_called()

    def test_RAILS_24_codex_runner_retains_measured_rows_without_live_certification(self):
        rail = __import__("base").read_rail(self.root)
        rail["tanks"].update(agents=["codex"], reps=3, codex={"model": "gpt-6-luna", "effort": "low"},
                             price={"codex": {"input": 1.0, "cache_read": 0.1, "output": 2.0}})
        ctx = SimpleNamespace(root=self.root, rail=rail, cases=None)
        case = json.loads((self.root / T.CASES).read_text())[0]
        def runner(command, cwd, **kwargs):
            sh(["sh", str(self.root / case["oracle"])], cwd, env=kwargs.get("env"))
            stream = "\n".join(map(json.dumps, [{"type": "thread.started", "thread_id": "fixture"},
                {"type": "turn.completed", "usage": {"input_tokens": 100, "cached_input_tokens": 80,
                                                      "output_tokens": 7, "reasoning_output_tokens": 3}}]))
            return subprocess.CompletedProcess(command, 0, stream, "")
        card = T.run_suite(ctx, ["codex"], runner)
        self.assertEqual(card["tanks"]["codex"]["pass_rate"], 1.0)
        self.assertEqual(card["tanks"]["codex"]["tokens_per_pass"], 107)
        self.assertEqual(len(card["runs"]), 3)
        self.assertTrue(all(r["model"] == "gpt-6-luna" for r in card["runs"]))
        self.assertTrue(all((self.root / r["evidence"] / "stdout.txt").is_file() for r in card["runs"]))
        self.assertNotIn("codex", card["unmeasured"])
        (self.root / T.CARD).write_text(json.dumps(card))
        self.assertTrue(T.codex_evidence(self.root))  # injected test results never certify a live CLI

    def test_RAILS_24_oracle_or_missing_evidence_never_certifies_codex(self):
        self.assertTrue(T.codex_evidence(self.root))
        self.write(T.CARD, json.dumps({"execution_mode": "oracle-only", "tanks": {"oracle": {"pass_rate": 1}}}))
        self.assertTrue(T.codex_evidence(self.root))

    def test_RAILS_24_codex_keeps_only_its_auth_environment(self):
        with mock.patch.dict(os.environ, {"CODEX_HOME": "/fixture/codex", "OPENAI_API_KEY": "fixture-key",
                                         "UNRELATED_SECRET": "fixture-other"}):
            env = T.tank_env("codex")
        self.assertEqual(env["CODEX_HOME"], "/fixture/codex")
        self.assertEqual(env["OPENAI_API_KEY"], "fixture-key")
        self.assertNotIn("UNRELATED_SECRET", env)

    def test_subset_or_cap_makes_the_card_partial(self):  # acceptance 5
        self.bigbang()
        cases = json.loads((self.root / T.CASES).read_text())
        cases.append(dict(cases[0], id="second"))
        self.write(T.CASES, json.dumps(cases))
        code, lines = self.bigbang("--cases", "second")
        card = json.loads((self.root / T.CARD).read_text())
        self.assertTrue(card["partial"])
        self.assertTrue(any("is partial" in l for l in lines), lines)

    def test_paid_adapter_reads_usage_and_cap_stops(self):
        self.bigbang()
        result = {"usage": {"input_tokens": 100, "output_tokens": 50, "cache_read_input_tokens": 900,
                            "cache_creation_input_tokens": 10}, "total_cost_usd": 3.0, "num_turns": 4,
                  "modelUsage": {"claude-sonnet-5-5": {}}}

        def runner(cmd, cwd, **kw):
            sh("sh " + str(self.root / "tanks/oracle/gate-red-test.sh"), cwd, env=kw.get("env"))
            return subprocess.CompletedProcess(cmd, 0, json.dumps(result), "")

        ctx = SimpleNamespace(root=self.root, rail=__import__("base").read_rail(self.root), cases=None)
        card = T.run_suite(ctx, ["claude-code"], runner)
        tank = card["tanks"]["claude-code"]
        self.assertEqual(tank["tokens_per_pass"], 1060)  # cache reads count: the shot is re-read each turn
        self.assertTrue(card["partial"])
        self.assertIn("cost cap", card["stopped"])
        self.assertEqual(T.verdict({"pass_rate": 1.0, "tokens_per_pass": 200, "tokens_per_pass_spread": 10},
                                   {"pass_rate": 1.0, "tokens_per_pass": 160, "tokens_per_pass_spread": 5}), "keep")
        self.assertEqual(T.verdict({"pass_rate": 1.0, "tokens_per_pass": 200, "tokens_per_pass_spread": 50},
                                   {"pass_rate": 1.0, "tokens_per_pass": 160, "tokens_per_pass_spread": 5}), "revert")

    def test_gate_fails_on_a_stale_card(self):
        self.bigbang()
        self.bigbang()
        self.write("AGENTS.md", "changed\n")
        code, lines = self.bigbang("--only", "gate")
        self.assertTrue(any("tanks/card.json is stale" in l for l in lines), lines)


class TaxonomyTests(Repo):
    def test_modules_never_sit_under_domains(self):  # acceptance 18
        text = K.PACK.read_text()
        real = K.Pack(text)
        self.assertEqual(set(real.compass), {"core", "goals", "babysitter", "tanks"})
        self.assertFalse([i for items in real.items.values() for i in items if i.kind == "module"])
        with self.assertRaises(SystemExit):
            K.Pack(text.replace("## astro\n", "## astro\n\n1. module:goals\n", 1))

    def test_no_domain_points_at_sketch(self):  # acceptance 19
        code, lines = self.bigbang()
        self.assertEqual(code, 1)
        self.assertTrue(any("no domain named" in l and "bigbang sketch" in l for l in lines), lines)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_selection_persists_and_changes_are_the_owners(self):  # acceptance 18
        self.git("init", "-q", "-b", "main")
        self.assertEqual(self.bigbang("web", "--compass", "goals")[0], 0)
        rail = (self.root / "guardrail.toml").read_text()
        self.assertIn('domains = ["web"]', rail)
        self.assertIn('compass = ["goals"]', rail)
        code, lines = self.bigbang()
        self.assertIn("ok: goals", lines)
        code, lines = self.bigbang("notes")
        self.assertTrue(any("names domains ['web']; this command names ['notes']" in l for l in lines), lines)


class IndexTests(Repo):
    def test_babysitter_compass_projects_shared_behavior_entry_to_every_host(self):
        self.git("init", "-q", "-b", "main")
        self.bigbang("web")
        agents = self.root / "AGENTS.md"
        self.assertNotIn("Behavior entry:", I.current_block(agents.read_text()))
        rail = self.root / "guardrail.toml"
        rail.write_text(rail.read_text().replace("compass = []", 'compass = ["babysitter"]'))
        code, lines = self.bigbang()
        self.assertEqual(code, 0, lines)
        block = I.current_block(agents.read_text())
        self.assertIn("Behavior entry:", block)
        self.assertIn("installed `babysit` skill", block)
        self.assertIn("`MODEL.md`", block)
        for filename in ("CLAUDE.md", "GEMINI.md"):
            self.assertTrue(I.imports_index(self.root / filename))
        self.assertEqual(block.count("Behavior entry:"), 1)
        self.assertFalse((self.root / "skills/babysit/MODEL.md").exists())

    def test_index_points_and_memory_files_import_it(self):
        self.git("init", "-q", "-b", "main")
        self.write("AGENTS.md", "# House rules\n\nKeep it short.\n")
        self.bigbang("web")
        text = (self.root / "AGENTS.md").read_text()
        self.assertTrue(text.startswith("# House rules\n\nKeep it short.\n"))
        block = I.current_block(text)
        self.assertIn("- [ROADMAP.md](ROADMAP.md) — start every session here", block)
        self.assertIn("[guardrail.toml](guardrail.toml)", block)
        self.assertEqual((self.root / "CLAUDE.md").read_text(), "@AGENTS.md\n")
        self.assertEqual((self.root / "GEMINI.md").read_text(), "@AGENTS.md\n")
        self.write("pkg/AGENTS.md", "# pkg\n")
        code, lines = self.bigbang()
        self.assertIn("done: index: refresh the index block in AGENTS.md", lines)
        self.assertIn("[pkg/AGENTS.md](pkg/AGENTS.md)", (self.root / "AGENTS.md").read_text())
        self.write("CLAUDE.md", "# Claude notes\n")
        code, lines = self.bigbang()
        self.assertIn("done: index: import AGENTS.md at the top of CLAUDE.md", lines)
        self.assertEqual((self.root / "CLAUDE.md").read_text(), "@AGENTS.md\n\n# Claude notes\n")

    def test_REF_34_claude_rules_auto_import_babysitter_and_learnings(self):
        self.git("init", "-q", "-b", "main")
        self.write("skills/suite/babysitting/babysitter.md", "# Babysitter\n")
        self.write("docs/specs/learnings.md", "# Learnings\n")
        code, lines = self.bigbang("web", "--compass", "babysitter")
        self.assertEqual(code, 0, lines)
        self.assertEqual((self.root / ".claude/rules/babysitter.md").read_text(), "@skills/suite/babysitting/babysitter.md\n")
        self.assertEqual((self.root / ".claude/rules/learnings.md").read_text(), "@docs/specs/learnings.md\n")
        # Deleting the rule makes dry-run name the missing Claude Code @-import and re-applying restores it
        (self.root / ".claude/rules/learnings.md").unlink()
        code, lines = self.bigbang("--dry-run")
        self.assertEqual(code, 0, lines)
        self.assertIn("would: index: write .claude/rules/learnings.md importing @docs/specs/learnings.md", lines)
        code, lines = self.bigbang()
        self.assertEqual(code, 0, lines)
        self.assertEqual((self.root / ".claude/rules/learnings.md").read_text(), "@docs/specs/learnings.md\n")

    def test_REF_11_a_campus_keeps_no_runbook_copies(self):
        self.git("init", "-q", "-b", "main")
        code, lines = self.bigbang("web", "--compass", "babysitter")
        self.assertFalse((self.root / "runbooks").exists(), lines)
        block = I.current_block((self.root / "AGENTS.md").read_text())
        self.assertIn(I.FLOW, block)
        self.assertNotIn("(runbooks/", block)
        self.assertIn("loop: flow skills sketch, build, ship from", "\n".join(lines))

    def test_the_roadmap_is_where_guardrail_names_it(self):
        self.git("init", "-q", "-b", "main")
        self.bigbang("web")
        rail = self.root / "guardrail.toml"
        rail.write_text(rail.read_text().replace('# roadmap = "ROADMAP.md"', 'roadmap = "TODO.md"', 1))
        (self.root / "ROADMAP.md").rename(self.root / "TODO.md")
        code, lines = self.bigbang()
        self.assertFalse(any("ROADMAP.md" in l and l.startswith("FAIL") for l in lines), lines)
        self.assertIn("[TODO.md](TODO.md) — start every session here (`@TODO.md`)", (self.root / "AGENTS.md").read_text())

    def test_REF_12_unedited_retired_copies_go_and_edited_ones_wait_for_notes(self):
        self.git("init", "-q", "-b", "main")
        self.bigbang("web", "--compass", "babysitter")
        loop, sitter = self.root / "runbooks/loop.md", self.root / "runbooks/babysitter.md"
        self.write("runbooks/loop.md", L.stamped("# Old loop\n"))
        self.write("runbooks/babysitter.md", "# Our babysitter\n")
        code, lines = self.bigbang()
        self.assertIn("done: loop: remove runbooks/loop.md, replaced by the build skill", lines)
        self.assertFalse(loop.exists())
        self.assertEqual(sitter.read_text(), "# Our babysitter\n")
        self.assertTrue(any("runbooks/babysitter.md is a retired runbook copy" in l
                            and "move its campus facts to [loop] notes" in l for l in lines), lines)

    def test_REF_12_retired_copies_are_found_in_the_projects_own_home(self):
        self.git("init", "-q", "-b", "main")
        self.bigbang("web", "--compass", "babysitter")
        rail = self.root / "guardrail.toml"
        rail.write_text(rail.read_text().replace('# runbooks = "runbooks"', 'runbooks = "drive/docs/agents"'))
        self.write("drive/docs/agents/pits.md", L.stamped("# Old pits\n"))
        code, lines = self.bigbang("--only", "babysitter")
        self.assertEqual(code, 0, lines)
        self.assertIn("done: babysitter: remove drive/docs/agents/pits.md, replaced by the check skill", lines)
        self.assertEqual((self.root / "guardrail.toml").read_text(), rail.read_text())

    def test_loop_notes_must_exist(self):
        self.git("init", "-q", "-b", "main")
        self.bigbang("web", "--compass", "babysitter")
        rail = self.root / "guardrail.toml"
        rail.write_text(rail.read_text().replace('# notes = "runbooks/notes.md"', 'notes = "runbooks/notes.md"'))
        code, lines = self.bigbang("--only", "loop")
        self.assertTrue(any("[loop] notes names runbooks/notes.md, which is missing" in l for l in lines), lines)
        self.write("runbooks/notes.md", "# Facts\n")
        code, lines = self.bigbang("--only", "loop")
        self.assertIn("ok: loop", lines)

    def test_first_run_adopts_the_homes_a_checkout_already_has(self):
        self.git("init", "-q", "-b", "main")
        self.write("drive/docs/specs/os.md", "# OS\n")
        self.write("drive/docs/agents/babysitter.md", "# Our babysitter\n")
        self.git("add", "-A")
        code, lines = self.bigbang("web", "--compass", "babysitter")
        rail = (self.root / "guardrail.toml").read_text()
        self.assertIn('spec = "drive/docs/specs"', rail)
        self.assertIn('runbooks = "drive/docs/agents"', rail)
        self.assertFalse((self.root / "runbooks").exists())
        self.assertFalse((self.root / "docs/specs").exists())
        self.assertEqual((self.root / "drive/docs/agents/babysitter.md").read_text(), "# Our babysitter\n")
        self.assertTrue(any("drive/docs/agents/babysitter.md is a retired runbook copy" in l for l in lines), lines)


class PitsTests(unittest.TestCase):
    def test_pareto_splits_startup_from_growth_and_counts_wakes(self):
        def call(i, size):
            return {"type": "assistant", "message": {"id": f"m{i}", "content": [],
                                                    "usage": {"cache_read_input_tokens": size, "output_tokens": 10}}}
        rows = [{"type": "user", "message": {"content": "go"}}, call(1, 1000), call(1, 1000),
                {"type": "user", "message": {"content": "<side-sessions-event>done</side-sessions-event>"}},
                call(2, 1500), call(3, 2500)]
        with tempfile.TemporaryDirectory() as home, chdir(home):
            path = Path(home) / "abcdef12-x.jsonl"
            path.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
            lines = []
            self.assertEqual(P.main([str(path)], out=lines.append), 0)
            self.assertIn("pits: abcdef12 · 3 calls · input 5.0k · output 0.0k", lines)
            self.assertIn("pits: pareto 1. startup context × calls 3.0k (60%)", lines)
            self.assertTrue(any("child 1 turns 4.0k (80%)" in l for l in lines), lines)
            ledger = sorted((Path(home) / ".harness/pits").glob("*.jsonl"))  # one file per session: no two writers share one
            self.assertEqual([f.stem for f in ledger], ["abcdef12-x"])
            row = json.loads(ledger[0].read_text())
            self.assertEqual((row["calls"], row["startup"]), (3, 1000))


CONTEXT = {"total_cost_usd": 0, "result": """## Context Usage

**Model:** claude-x  
**Tokens:** 24.7k / 1m (2%)

### Estimated usage by category

| Category | Tokens | Percentage |
|----------|--------|------------|
| System prompt | 2.8k | 0.3% |
| System tools | 13.8k | 1.4% |
| MCP tools | 657 | 0.1% |
| System tools (deferred) | 17.4k | 1.7% |
| Memory files | 325 | 0.0% |
| Skills | 6.1k | 0.6% |
| Free space | 972.3k | 97.2% |

### MCP Tools

| Tool | Server | Tokens |
|------|--------|--------|
| mcp__context7__query-docs | context7 | 962 |

### Skills

| Skill | Source | Tokens |
|-------|--------|--------|
| bigbang | User | ~70 |
| pub:leaked | Plugin | ~50 |
"""}
CODEX_INPUT = [{"type": "message", "role": "developer", "content": [{"type": "input_text", "text": "x" * 400}]},
               {"type": "message", "role": "developer",
                "content": [{"type": "input_text", "text": "<skills_instructions>\n- kit: load skills\n" + "y" * 80}]},
               {"type": "message", "role": "user", "content": [{"type": "input_text", "text": "# AGENTS.md\n" + "z" * 40}]},
               {"type": "message", "role": "user", "content": [{"type": "input_text", "text": "hello"}]}]


class ShotTests(Repo):
    def setUp(self):
        super().setUp()
        self.python_project()

    def test_vendor_dumps_parse_at_zero_cost(self):  # acceptance 20
        with mock.patch.object(S, "sh", return_value=subprocess.CompletedProcess([], 0, json.dumps(CONTEXT), "")):
            shot = S.probe_claude(self.root)
        self.assertEqual(shot["total"], 2800 + 13800 + 657 + 325 + 6100)
        self.assertNotIn("System tools (deferred)", shot["categories"])
        self.assertEqual((shot["model"], shot["window"]), ("claude-x", 1000000))
        self.assertEqual(shot["skills"], ["bigbang", "pub:leaked"])
        with mock.patch.object(S, "sh", return_value=subprocess.CompletedProcess([], 0, json.dumps(CODEX_INPUT), "")):
            codex = S.probe_codex(self.root)
        self.assertEqual(codex["skills"], ["kit"])
        self.assertEqual(set(codex["categories"]), {"System prompt", "Skills", "Memory files", "Messages"})
        billed = dict(CONTEXT, total_cost_usd=0.01)
        with mock.patch.object(S, "sh", return_value=subprocess.CompletedProcess([], 0, json.dumps(billed), "")):
            with self.assertRaises(ValueError):
                S.probe_claude(self.root)

    def test_terra_shot_selects_model_and_handles_tools_before_instructions(self):
        items = [{"type": "additional_tools", "role": "developer", "tools": [{"name": "exec"}]}] + CODEX_INPUT
        with mock.patch.dict(S.os.environ, {"CODEX_SHOT_MODEL": "gpt-6.1-terra"}), \
                mock.patch.object(S, "sh", return_value=subprocess.CompletedProcess([], 0, json.dumps(items), "")) as run:
            shot = S.probe_codex(self.root)
        self.assertEqual(shot["model"], "gpt-6.1-terra")
        self.assertIn('model="gpt-6.1-terra"', run.call_args.args[0])
        self.assertEqual(shot["categories"]["System prompt"], 100)
        self.assertIn("Tools", shot["categories"])
        self.assertFalse(S.same(dict(shot, model="other"), shot))

    def test_codex_failed_or_empty_dump_never_becomes_a_zero_shot(self):
        for code, body, error in [(1, "", "Operation not permitted"), (124, "", "timed out"),
                                  (0, "", "invalid JSON"), (0, "[]", "no usable"),
                                  (0, "{}", "no usable")]:
            with self.subTest(body=body, code=code), \
                    mock.patch.object(S, "sh", return_value=subprocess.CompletedProcess([], code, body, error)):
                with self.assertRaisesRegex(ValueError, error):
                    S.probe_codex(self.root)

    def test_shot_recorded_once(self):
        code, lines = self.bigbang()
        self.assertFalse([l for l in lines if l.startswith("done: shots")], lines)
        self.shot = fake_shot(total=1500)
        code, lines = self.bigbang()
        self.assertTrue(any(l.startswith("done: shots: record the context shot") for l in lines), lines)

    def test_leaks_fail_with_their_fix(self):  # acceptance 21
        self.shot = fake_shot(memory=5000, total=9000, skills=("bigbang", "pub:leaked"))
        self.write(".mcp.json", json.dumps({"mcpServers": {"stray": {"command": "x"}}}))
        rail = self.root / "guardrail.toml"
        rail.write_text(rail.read_text() + '\n[shots]\nbudget = { "claude-code" = 8000 }\n')
        with mock.patch.object(S, "catalog_names", return_value={"pub:leaked"}), \
                mock.patch.object(M.McpModule, "probe", return_value=[]):
            code, lines = self.bigbang("--only", "shots")
        fails = [l for l in lines if l.startswith("FAIL: shots")]
        self.assertTrue(any("catalog skills in the startup listing: pub:leaked" in f and "kit-starter-pack" in f
                            for f in fails), fails)
        self.assertTrue(any("MCP server stray" in f and "claude mcp remove -s project stray" in f for f in fails))
        self.assertTrue(any("memory files load 5000 tokens" in f for f in fails))
        self.assertTrue(any("claude-code: context shot 9000 tokens over budget 8000" in f for f in fails))
        self.shot = fake_shot()
        (self.root / ".mcp.json").unlink()
        code, lines = self.bigbang("--only", "shots")
        self.assertFalse([l for l in lines if l.startswith("FAIL: shots")], lines)

    def test_vendor_cache_holds_model_spec_and_docs(self):
        models = json.dumps({"models": [{"slug": "gpt-x", "context_window": 272000, "visibility": "list",
                                         "model_messages": {"instructions_template": "Be brief."}}]})
        with mock.patch.object(S, "sh", return_value=subprocess.CompletedProcess([], 0, models, "")), \
                mock.patch.object(S, "fetch_text", return_value="# llms.txt"):
            problems = S.refresh_vendor(self.kit, "openai", {"agents": ["codex"], "models": "codex debug models",
                                                             "docs": "https://example.invalid/llms.txt"}, self.root)
        self.assertEqual(problems, [])
        with mock.patch.object(S, "vendors", lambda: {"openai": {"agents": ["codex"]}}):
            spec = S.model_spec(self.kit, "codex")
        self.assertEqual(spec["models"], [{"id": "gpt-x", "context_window": 272000}])
        folder = S.cache_dir(self.kit, "openai")
        self.assertEqual((folder / "prompting-gpt-x.md").read_text(), "Be brief.")
        self.assertEqual((folder / "docs.txt").read_text(), "# llms.txt")
        self.assertFalse(S.cache_stale(self.kit, "openai", 7))

    def test_tank_rows_carry_the_shot_share(self):  # acceptance 22
        self.bigbang()
        rows = [{"case": "c", "rep": 0, "tank": "claude-code", "pass": True, "input": 100, "output": 50,
                 "cache_read": 3000, "cache_write": 0, "cost_usd": 0.1, "turns": 3}]
        summaries = {"claude-code": T.summarize(rows, 1)}
        T.against_shots(SimpleNamespace(root=self.root, kit=None), rows, summaries)
        self.assertEqual(summaries["claude-code"]["shot_tokens"], 1000)
        self.assertEqual(summaries["claude-code"]["shot_share"], round(1000 * 3 / 3150, 3))


def registry(versions):
    """A fake npm registry and OSV: {version: (days old, advisories)}."""
    now = datetime.now(timezone.utc)

    def fetch(url, data=None):
        if data is not None:
            return {"vulns": [{"id": a} for a in versions[data["version"]][1]]}
        return {"versions": {v: {} for v in versions},
                "time": {v: (now - timedelta(days=d)).isoformat() for v, (d, _) in versions.items()}}
    return fetch


class ScaffoldTests(Repo):
    def setUp(self):
        super().setUp()
        self.domains = self.home / "domains"
        (self.domains / "files/demo").mkdir(parents=True)
        (self.domains / "files/demo/README.md").write_text("demo\n")
        (self.domains / "web.toml").write_text(
            'name = "web"\nkind = "code"\nsummary = "demo site"\nrequires = ["python3>=3"]\n'
            '[packages]\n"npm:demo" = "latest-safe"\n'
            '[scaffold]\nsteps = ["npm install demo@{npm:demo} --save-exact"]\nfiles = { "README.md" = "demo/README.md" }\n'
            'check = "test -f built.txt"\nignore = ["node_modules/"]\n')
        self.patches += [mock.patch.object(F, "DOMAINS", self.domains), mock.patch.object(F, "FILES", self.domains / "files")]
        for p in self.patches[-2:]:
            p.start()

    def test_breach_safe_pin_and_goldfish_plan(self):  # acceptance 23
        versions = {"5.6.0": (2, []), "5.5.0": (20, ["GHSA-bad"]), "5.4.1": (40, []), "6.0.0-beta.1": (30, [])}
        with mock.patch.object(F, "fetch_json", registry(versions)):
            code, lines = self.bigbang("web")
        self.assertEqual(code, 1)
        lock = F.read_lock(self.root)
        self.assertEqual(lock["npm:demo"]["version"], "5.4.1")
        self.assertEqual(lock["npm:demo"]["skipped"], ["5.5.0: GHSA-bad"])
        plan = (self.root / F.PLAN).read_text()
        self.assertIn("1. `npm install demo@5.4.1 --save-exact`", plan)
        self.assertIn("Done when `test -f built.txt` exits 0.", plan)
        self.assertEqual((self.root / "README.md").read_text(), "demo\n")
        self.assertTrue(any("hand .harness/scaffold-plan.md to a goldfish" in l for l in lines), lines)
        self.assertFalse((self.root / "guardrail.toml").exists())
        self.write("built.txt", "the goldfish ran the plan\n")
        with mock.patch.object(F, "fetch_json", side_effect=AssertionError("no network once locked")):
            code, lines = self.bigbang("web")
            self.assertIn("ok: scaffold", lines)
            code, lines = self.bigbang()
        self.assertFalse([l for l in lines if l.startswith(("done:", "FAIL:"))], lines)

    def test_no_safe_version_fails_loudly(self):
        with mock.patch.object(F, "fetch_json", registry({"1.0.0": (40, ["GHSA-1"]), "1.1.0": (1, [])})):
            with self.assertRaises(ValueError) as caught:
                F.resolve("npm:demo", "latest-safe", 7)
        self.assertIn("1.0.0: GHSA-1", str(caught.exception))


class SketchTests(Repo):
    def test_sketch_stops_until_the_owner_approves_a_stack(self):  # acceptance 25
        code, lines = self.bigbang("sketch")
        self.assertEqual(code, 1)
        self.assertTrue((self.root / "sketch/prototype/index.html").is_file())
        self.assertTrue(any("sketch/BRIEF.md is not filled in" in l for l in lines), lines)
        self.assertFalse((self.root / "guardrail.toml").exists())
        brief = self.root / "sketch/BRIEF.md"
        filled = (brief.read_text().replace("- **Goal:**", "- **Goal:** a site for the bakery")
                  .replace("- **For:**", "- **For:** customers").replace("- **Owner words:**", "- **Owner words:** make a site")
                  .replace("- **Constraints:**", "- **Constraints:** static hosting"))
        brief.write_text(filled)
        code, lines = self.bigbang("sketch")
        self.assertTrue(any("not filled in (Domain)" in l for l in lines), lines)
        brief.write_text(filled.replace("- **Domain:**", "- **Domain:** astro"))
        code, lines = self.bigbang("sketch")
        self.assertTrue(any("sketch approved for `astro`" in l and "fix: bigbang astro" in l for l in lines), lines)


class ReleaseTests(Repo):
    """Regressions from the release review."""

    def test_a_crashing_module_becomes_a_fail_line(self):
        self.git("init", "-q", "-b", "main")
        self.bigbang("web")
        self.write(".mcp.json", "{not json")
        code, lines = self.bigbang("--only", "mcp")
        self.assertEqual(code, 1)
        self.assertTrue(any(l.startswith("FAIL: mcp: mcp probe crashed: JSONDecodeError") and "BIGBANG_DEBUG=1" in l
                            for l in lines), lines)

    def test_missing_vendor_cli_is_estimated_not_failed(self):
        self.python_project()
        with mock.patch.object(S, "PROBES", {"codex": S.probe_codex}), \
                mock.patch.object(S.shutil, "which", side_effect=lambda cli: None if cli == "codex" else "/bin/x"):
            code, lines = self.bigbang("--only", "shots")
        self.assertFalse([l for l in lines if l.startswith("FAIL: shots") and "codex" in l], lines)
        self.assertTrue(any(l.startswith("shot: codex") and "codex CLI not installed" in l for l in lines), lines)

    def test_base_tests_see_installed_dependencies(self):
        self.python_project()
        (self.root / "node_modules/dep").mkdir(parents=True)
        self.write(".gitignore", (self.root / ".gitignore").read_text() + "node_modules/\n")
        self.commit("ignore deps")
        sha = self.git("rev-parse", "HEAD")
        import base
        path, error = base.worktree_at(self.root, sha)
        self.assertEqual(error, "")
        self.assertTrue((path / "node_modules/dep").is_dir())
        path, error = base.worktree_at(self.root, sha)
        self.assertTrue((path / "node_modules").is_symlink())

    def test_foreign_hooks_path_is_reported_and_the_run_goes_on(self):
        self.git("init", "-q", "-b", "main")
        self.git("config", "core.hooksPath", ".husky")
        code, lines = self.bigbang("web")
        self.assertTrue(any("gate hooks not enforced: core.hooksPath is .husky" in l for l in lines), lines)
        self.assertIn("ok: guardrail", lines)
        self.assertIn("ok: burndown", lines)

    def test_shot_jitter_is_not_a_change(self):
        self.python_project()
        self.shot = fake_shot(total=10000)
        self.bigbang()
        self.shot = fake_shot(total=10150)
        code, lines = self.bigbang()
        self.assertFalse([l for l in lines if "shots" in l and l.startswith(("done:", "FAIL:"))], lines)

    def test_default_base_prefers_main_over_a_feature_branch(self):
        self.git("init", "-q", "-b", "main")
        self.write("x.md", "x\n")
        self.commit("first")
        self.git("checkout", "-qb", "feature")
        self.bigbang("web")
        self.assertIn('base = "main"', (self.root / "guardrail.toml").read_text())

    def test_cad_domain_manifest_loads_and_validates(self):
        pack = K.Pack(K.PACK.read_text())
        self.assertIn("cad", pack.domains)
        self.assertIn("printing", pack.domain_tags["cad"])
        manifest = F.load_manifest("cad")
        self.assertIsNotNone(manifest)
        self.assertEqual(F.manifest_fails("cad", manifest), [])

    def test_print_and_cut_domains_load_and_validate(self):
        pack = K.Pack(K.PACK.read_text())
        for domain in ("cad", "technical-printing", "embodied-agents"):
            self.assertIn(domain, pack.domains)
            manifest = F.load_manifest(domain)
            self.assertIsNotNone(manifest, domain)
            self.assertEqual(F.manifest_fails(domain, manifest), [], domain)

    def test_antigravity_owner_guard_hook(self):
        import subprocess
        self.git("init", "-q", "-b", "main")
        self.pack.agents = ["claude-code", "antigravity"]
        self.bigbang("web")
        hooks_file = self.root / ".agents/hooks.json"
        guard_script = self.root / ".harness/hooks/antigravity-owner-guard.py"
        self.assertTrue(hooks_file.is_file())
        self.assertTrue(guard_script.is_file())
        self.assertIn("bigbang-owner-guard", json.loads(hooks_file.read_text()))
        owned_res = subprocess.run(
            [str(guard_script)],
            input=json.dumps({"cwd": str(self.root), "toolCall": {"name": "edit_file", "args": {"Path": str(self.root / "guardrail.toml")}}}),
            text=True, capture_output=True, check=True,
        )
        self.assertEqual(json.loads(owned_res.stdout)["decision"], "ask")
        normal_res = subprocess.run(
            [str(guard_script)],
            input=json.dumps({"cwd": str(self.root), "toolCall": {"name": "edit_file", "args": {"Path": str(self.root / "src/app.ts")}}}),
            text=True, capture_output=True, check=True,
        )
        self.assertEqual(json.loads(normal_res.stdout)["decision"], "allow")

    def test_detect_manifests_separates_stack_and_agent_manifests(self):
        import guardrail as G
        self.git("init", "-q", "-b", "main")
        self.write("parachute/controllerd/pyproject.toml", "[project]\nname='controllerd'\n")
        self.write("AGENTS.md", "# Entry\n")
        self.write("guardrail.toml", 'domains = ["cad"]\n')
        found = G.detect_manifests(self.root)
        self.assertEqual(found["stack"], ["parachute/controllerd/pyproject.toml"])
        self.assertIn("AGENTS.md", found["agent"])
        self.assertIn("guardrail.toml", found["agent"])

    def test_stale_bigbang_or_missing_absolute_hooks_path_fails_guardrail(self):
        self.git("init", "-q", "-b", "main")
        self.git("config", "core.hooksPath", str(self.home / "moved-repo/.bigbang/hooks"))
        code, lines = self.bigbang("web", "--only", "guardrail")
        self.assertEqual(code, 1, lines)
        self.assertTrue(any("core.hooksPath points to stale or missing path" in l for l in lines), lines)

    def test_index_flags_dangling_memory_file_imports(self):
        self.git("init", "-q", "-b", "main")
        self.pack.agents = ["claude-code", "antigravity"]
        self.write("AGENTS.md", "# Entry\n")
        self.write("GEMINI.md", "@AGENTS.md\n@agents/antigravity.md\n")
        self.write("CLAUDE.md", "@AGENTS.md\n")
        code, lines = self.bigbang("web", "--only", "index")
        self.assertTrue(any("GEMINI.md imports missing path `@agents/antigravity.md`" in l for l in lines), lines)

    def test_stale_avalanche_spec_path_fails_guardrail_as_manual(self):
        self.git("init", "-q", "-b", "main")
        self.write("bugs/avalanche/specs/requirements.md", "# old\n")
        self.write(
            "guardrail.toml",
            'domains = ["web"]\ncompass = []\nbase = "main"\ntest = ""\nspec = "bugs/avalanche/specs"\n'
            '[ids]\npattern = "T-[0-9]+"\n[burndown]\nselect = "pytest -k {id}"\ntests = []\n',
        )
        code, lines = self.bigbang("web", "--only", "guardrail", "--dry-run")
        self.assertEqual(code, 1, lines)
        self.assertTrue(any("stale avalanche path `bugs/avalanche/specs`" in l for l in lines), lines)

    def test_live_githooks_reports_only_missing_hooks_and_passes_probe(self):
        self.git("init", "-q", "-b", "main")
        hook = self.root / ".githooks/pre-merge-commit"
        hook.parent.mkdir(parents=True, exist_ok=True)
        hook.write_text("#!/bin/sh\nexit 0\n")
        hook.chmod(0o755)
        self.git("config", "core.hooksPath", str(self.root / ".githooks"))
        code, lines = self.bigbang("web", "--only", "guardrail", "--dry-run")
        self.assertEqual(code, 0, lines)
        self.assertFalse(any("stale or missing path" in l for l in lines), lines)
        report = [l for l in lines if "gate hooks not enforced:" in l]
        self.assertEqual(len(report), 1, lines)
        self.assertIn(".harness/hooks/pre-push", report[0])
        self.assertNotIn(".harness/hooks/pre-merge-commit", report[0])


if __name__ == "__main__":
    unittest.main()
