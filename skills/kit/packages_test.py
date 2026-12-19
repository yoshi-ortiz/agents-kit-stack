"""kit 2026-11-12: keep-off on refresh, prune, source drift. Every catalog skill stays explicit-only."""
import contextlib
import io
import json
import subprocess
import sys
import tempfile
import tomllib
import unittest
from contextlib import chdir
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import packages as K  # noqa: E402



class KitTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        h = Path(self.tmp.name)
        self.patches = [mock.patch.object(K, n, v) for n, v in {
            "HOME": h, "MARKET": h / "market", "SETTINGS": h / "settings.json",
            "CLAUDE_STATE": h / "claude.json", "CACHE": h / "cache"}.items()]
        self.patches.append(mock.patch.dict("os.environ", {"BIGBANG_PS": ""}))
        for p in self.patches:
            p.start()
        self.h = h

    def tearDown(self):
        for p in self.patches:
            p.stop()
        self.tmp.cleanup()

    def test_write_skill_is_always_explicit_only(self):
        src = self.h / "src/s/SKILL.md"
        src.parent.mkdir(parents=True)
        src.write_text("---\nname: s\ndescription: d\n---\nbody\n")
        (src.parent / "agents").mkdir()
        policy = "interface:\n  display_name: Sample\npolicy:\n  products:\n    - CHAT\n  allow_implicit_invocation: true\n"
        (src.parent / "agents/openai.yaml").write_text(policy)
        (src.parent / "reference.md").write_text("Reference content.\n")
        with mock.patch.object(K, "stamp"):
            K.write_skill(self.h / "out/b", src, "P", "o/r")
        self.assertIn("disable-model-invocation: true", (self.h / "out/b/SKILL.md").read_text())
        self.assertEqual((self.h / "out/b/agents/openai.yaml").read_text(),
                         'interface:\n  display_name: Sample\npolicy:\n  allow_implicit_invocation: false\n  products: ["CODEX"]\n')
        self.assertEqual((src.parent / "agents/openai.yaml").read_text(), policy)
        self.assertEqual((self.h / "out/b/reference.md").read_text(), "Reference content.\n")

    def test_model_visible_catalog_install_fails_verify(self):
        store = self.h / ".agents/skills"
        for name, head in (("vis", ""), ("ondemand", "disable-model-invocation: true\n")):
            (store / name).mkdir(parents=True)
            (store / name / "SKILL.md").write_text(f"---\n{head}name: {name}\ndescription: d\n---\n")
        (self.h / ".agents/.skill-lock.json").write_text(json.dumps({"skills": {
            "vis": {"source": "o/r"}, "ondemand": {"source": "o/r"}}}))
        pack = mock.Mock(repo=lambda src: src == "o/r", owned=set())
        with mock.patch.object(K.Scope, "folders", lambda self: []), mock.patch.object(K.Scope, "locked",
                lambda self: json.loads(self.lock.read_text())["skills"]):
            problems = K.Scope(True).drift(pack)
        self.assertEqual([p for p in problems if "loads into every session" in p],
                         ["global: vis loads into every session; it is already on demand from kit. "
                          "Run: python3 packages.py remove vis -g"])

    def test_bigbang_mcp_start_check(self):
        ok = 'import sys,json; sys.stdin.readline(); print(json.dumps({"jsonrpc":"2.0","id":1,"result":{}}))'
        self.assertEqual(K.mcp_starts({"command": sys.executable, "args": ["-c", ok]}), "")
        bad = K.mcp_starts({"command": sys.executable, "args": ["-c", "raise SystemExit('No module named mcp.server.fastmcp')"]})
        self.assertIn("fastmcp", bad)

    def test_bigbang_bootstraps_a_project_without_git(self):
        target = self.h / "greenfield"
        target.mkdir()
        index = self.h / "index.json"
        index.touch()
        pack = mock.Mock(domains={"web": []}, items={"web": []}, compass={"core": [K.Item("module", "guardrail")]},
                         mcp={}, agents=["claude-code"])
        with (chdir(target), mock.patch.object(K, "INDEX", index), mock.patch.object(K, "verify", return_value=0)):
            self.assertEqual(K.bigbang(pack, ["web", "--dry-run"], False), 0)
            self.assertEqual(list(target.iterdir()), [])
            existing = target / "notes.md"
            existing.write_text("Existing requirements")
            self.assertEqual(K.bigbang(pack, ["web"], False), 0)
            self.assertEqual(existing.read_text(), "Existing requirements")
            self.assertTrue((target / ".git").is_dir())
            self.assertTrue((target / "guardrail.toml").is_file())

    def test_local_group_publishes_explicit_only(self):
        src = self.h / "skills/suite/internal/ota-ci"
        src.mkdir(parents=True)
        (src / "SKILL.md").write_text("---\nname: ota-ci\ndescription: Use when testing the dev env.\n---\n\nbody\n")
        pack = mock.Mock(publisher={}, rows={})
        with mock.patch.object(K, "local_groups", return_value={"internal": {"ota-ci": src / "SKILL.md"}}):
            plugins = K.build_market(pack, {})
        self.assertEqual([p["name"] for p in plugins], ["internal"])
        plugin = K.MARKET / "plugins/internal"
        portable = json.loads((plugin / "plugin.json").read_text())
        self.assertEqual(portable["name"], "internal")
        self.assertEqual(portable["$schema"], "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json")
        self.assertEqual(json.loads((plugin / ".codex-plugin/plugin.json").read_text())["skills"], "./skills")
        skill = K.MARKET / "plugins/internal/skills/ota-ci"
        text = (skill / "SKILL.md").read_text()
        self.assertIn("disable-model-invocation: true", text)
        self.assertIn("internal:", text)
        self.assertIn("allow_implicit_invocation: false", (skill / "agents/openai.yaml").read_text())
        self.assertEqual(sorted(K.local_groups()), ["internal"])
        self.assertNotIn("ota-ci", K.repository_skills())
        self.assertLessEqual({"kit", "fix", "determdinistic", "rehearsal"}, set(K.repository_skills()))  # skills/* is first-party
        self.assertNotIn("bigbang", K.repository_skills())  # kit's CLI, never a skill
        with mock.patch.object(K, "local_groups", return_value={"internal": {"ota-ci": src / "SKILL.md"}}), \
                mock.patch("sys.stdout", new_callable=io.StringIO) as out:
            self.assertEqual(K.use(mock.Mock(tags={}), ["internal:ota-ci"]), 0)  # `kit internal:ota-ci` loads it
        self.assertIn('<skill name="ota-ci" publisher="internal" source="local"', out.getvalue())

    def test_REF_8_flow_steps_and_personas_are_model_invocable_harness_core(self):
        core = {"sketch", "build", "ship", "check", "kit", "fix", "determdinistic"}
        skills = K.repository_skills()
        self.assertLessEqual(core, set(skills))
        for name in core:
            text = (skills[name] / "SKILL.md").read_text()  # a core skill sits at skills/<name> or skills/suite/<name>
            self.assertNotIn("disable-model-invocation: true", text, name)
            self.assertRegex(text, r"(?m)^description: \S", name)
        suite = {p.stem for p in (K.PACK.parents[1] / "suite").glob("*.md")}
        self.assertFalse(suite & set(skills), "suite runbooks are linked, never published")

    def test_ora_is_a_small_model_invocable_first_party_skill_dev_sync_links(self):
        skills = K.repository_skills()  # dev-sync links every name this returns beside the other skills
        self.assertIn("ora", skills)
        text = (skills["ora"] / "SKILL.md").read_text()
        self.assertNotIn("disable-model-invocation: true", text)
        self.assertRegex(text, r"(?m)^description: Restate\b")
        self.assertLessEqual(len(text.splitlines()), 60, "ora stays unbloated: one job, one page")

    def test_REF_13_suite_is_a_reference_dir_dev_sync_links_beside_the_skills(self):
        refs = K.reference_dirs()
        self.assertEqual(set(refs), {"suite"})
        self.assertLessEqual({"determdinistic"}, {p.parent.name for p in refs["suite"].glob("*/SKILL.md")})  # skills sit one level down
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(K, "HOME", Path(tmp)), \
                mock.patch.object(K, "MARKET", Path(tmp) / "market"):
            pack = mock.Mock(agents=["codex"], rows={})
            problems, _ = K.agent_coverage(pack)
        self.assertTrue(any("missing reference dir(s)" in p and "suite" in p for p in problems), problems)

    def test_REF_14_step_packs_resolve_and_campuses_extend_them(self):
        pack = K.Pack(K.PACK.read_text())
        self.assertIn(("fix", "the reward is zero or a number regressed against the previous row"), K.step_pack("check"))
        self.assertEqual("first-party skill fix", K.resolve_load(pack, "check", "fix", []))
        self.assertTrue(K.resolve_load(pack, "check", "../suite/fat/shots.md#cold-shot-own-the-outcome", []))
        self.assertIsNone(K.resolve_load(pack, "check", "../suite/fat/shots.md#nowhere", []))
        self.assertIsNone(K.resolve_load(pack, "build", "mcp:not-declared", []))
        self.assertEqual("catalog pub-tdd", K.resolve_load(pack, "build", "pub:tdd", ["pub-tdd"]))
        self.assertEqual("catalog pub-tdd", K.resolve_load(pack, "build", "tdd", ["pub-tdd"]))
        self.assertIsNone(K.resolve_load(pack, "build", "other:tdd", ["pub-tdd"]))
        self.assertTrue(K.resolve_load(pack, "build", "anything", None).startswith("unverified"))
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "guardrail.toml").write_text('[pack.build]\nskills = ["pub:tdd"]\n')
            self.assertIn(("pub:tdd", "campus"), K.step_pack("build", tmp))
        with mock.patch.object(K, "MARKET", Path("/nonexistent")):
            self.assertEqual([], K.pack_problems(pack))

    def test_domain_items_are_typed(self):
        text = K.PACK.read_text()
        pack = K.Pack(text)
        self.assertEqual({i.kind for i in pack.items["core"]}, {"skill", "mcp"})
        self.assertEqual({i.kind for items in pack.compass.values() for i in items}, {"module"})
        self.assertNotIn("mcp:tree-sitter", K.skills_only(pack.domains["core"]))
        with self.assertRaises(SystemExit):
            K.Pack(text.replace("1. module:tanks", "1. module:nope"))

    def test_domain_keeps_codex_and_antigravity_servers_in_parity_on_refresh(self):
        root = self.h / "project"
        root.mkdir()
        agy = root / ".agents/plugins/kit-domain"
        agy.mkdir(parents=True)
        (agy / "mcp_config.json").write_text(json.dumps({"mcpServers": {"existing": {"command": "keep"}}}))
        (root / ".codex").mkdir()
        (root / ".codex/config.toml").write_text('[mcp_servers.existing]\ncommand = "keep"\n')
        items = ["mcp:stdio", "mcp:remote"]
        pack = mock.Mock(domains={"demo": items}, items={"demo": items},
                         publisher={}, rows={},
                         agents=["claude-code", "codex", "pi", "cursor", "zed", "antigravity"],
                         mcp={"stdio": "python3 -m fixture", "remote": "https://example.invalid/mcp"})
        with mock.patch.object(K.shutil, "which", return_value=None):
            for _ in range(2):
                self.assertEqual(K.domain(pack, ["demo"], False, root=root), 0)
        codex = tomllib.loads((root / ".codex/config.toml").read_text())["mcp_servers"]
        antigravity = json.loads((agy / "mcp_config.json").read_text())["mcpServers"]
        self.assertEqual(codex, antigravity)
        self.assertEqual(codex, {"existing": {"command": "keep"},
                                "stdio": {"command": "python3", "args": ["-m", "fixture"]},
                                "remote": {"url": "https://example.invalid/mcp"}})

    def test_campus_projection_reports_what_each_agent_lacks(self):
        root = self.h / "project"
        (root / ".codex").mkdir(parents=True)
        (root / ".codex/config.toml").write_text('[mcp_servers.stdio]\ncommand = "python3"\n')
        pack = mock.Mock(domains={"demo": ["mcp:stdio", "mcp:remote"]}, agents=["codex", "antigravity"], publisher={}, rows={},
                         mcp={"stdio": "python3 -m fixture", "remote": "https://example.invalid/mcp"})
        with mock.patch.object(K.shutil, "which", return_value=None):
            missing = K.mcp_missing(pack, ["demo"], root)
            self.assertIn(("codex", ".codex/config.toml", "remote"), missing)
            self.assertNotIn(("codex", ".codex/config.toml", "stdio"), missing)
            self.assertIn(("antigravity", ".agents/plugins/kit-domain/plugin.json", None), missing)
            self.assertFalse([m for m in missing if m[0] == "claude-code"])
            K.domain(pack, ["demo"], False, root=root)
            self.assertEqual(K.mcp_missing(pack, ["demo"], root), [])
        self.assertEqual(K.slash(pack, ["kit"]), ["/kit"])

    def test_unused_and_prune_keep_used_plugins(self):
        (self.h / "settings.json").write_text(json.dumps({"enabledPlugins": {
            "ponytail@kit": True, "tuist@kit": True, "pstack@kit": True, "other@x": True}}))
        (self.h / "claude.json").write_text(json.dumps({
            "pluginUsage": {"ponytail@kit": {"usageCount": 3}, "tuist@kit": {"usageCount": 0}},
            "skillUsage": {"pstack:how": {"usageCount": 1}}}))
        self.assertEqual(K.unused_plugins(), ["tuist@kit"])
        K.prune(False)  # bare prune only lists
        self.assertIs(json.loads((self.h / "settings.json").read_text())["enabledPlugins"]["tuist@kit"], True)
        with self.assertRaises(SystemExit):
            K.prune(False, ["ponytail"])  # used: refused
        K.prune(False, ["tuist"])
        plugins = json.loads((self.h / "settings.json").read_text())["enabledPlugins"]
        self.assertIs(plugins["tuist@kit"], False)
        self.assertIs(plugins["ponytail@kit"], True)
        self.assertEqual(K.disabled_plugins(), {"tuist@kit"})

    def test_source_drift_flags_a_copy(self):
        copy = self.h / "copy/packages.py"
        copy.parent.mkdir()
        copy.write_text("")
        with mock.patch.object(K, "__file__", str(copy)):
            problems = K.source_drift()
        self.assertEqual(len(problems), 1)
        self.assertIn("not a git checkout", problems[0])

    def test_source_drift_flags_uncommitted_changes(self):
        repo = self.h / "repo"
        (repo / "skills/kit").mkdir(parents=True)
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        f = repo / "skills/kit/packages.py"
        f.write_text("x")
        with mock.patch.object(K, "__file__", str(f)):
            self.assertIn("uncommitted kit change", K.source_drift()[0])

    def test_codex_deduplication_preserves_manual_settings_and_is_reversible(self):
        home = self.h / "codex"
        home.mkdir()
        config = home / "config.toml"
        market_alias = self.h / "canonical-market"
        market_alias.symlink_to(K.MARKET, target_is_directory=True)
        base = (f'[marketplaces.kit]\nsource_type = "local"\nsource = "{market_alias}"\n'
                '[plugins."pub@kit"]\nenabled = true\n')
        manual = self.h / ".agents/skills/pub-manual/SKILL.md"
        config.write_text(base + f'[[skills.config]]\npath = "{manual}"\nenabled = true\n')
        for name in ("owned", "manual", "foreign", "uncached"):
            source = K.MARKET / "plugins/pub/skills" / name / "SKILL.md"
            source.parent.mkdir(parents=True)
            source.touch()
            if name != "uncached":
                installed = home / "plugins/cache/kit/pub/local/skills" / name / "SKILL.md"
                installed.parent.mkdir(parents=True)
                installed.touch()
            shortcut = self.h / ".agents/skills" / f"pub-{name}" / "SKILL.md"
            shortcut.parent.mkdir(parents=True)
            shortcut.write_text(f"Open `~/{source.relative_to(self.h)}`.")
            if name != "foreign":
                (shortcut.parent / ".kit-stub").write_text("kit-portable-v1\n")
        with mock.patch.dict(K.os.environ, {"CODEX_HOME": str(home)}), mock.patch.object(K.shutil, "which", return_value="codex"):
            K.dedupe_codex()
            first = config.read_text()
            entries = tomllib.loads(first)["skills"]["config"]
            self.assertEqual([(Path(e["path"]).parent.name, e["enabled"]) for e in entries],
                             [("pub-manual", True), ("pub-owned", False)])
            K.dedupe_codex()
            self.assertEqual(config.read_text(), first)
            K.dedupe_codex(restore_aliases=True)
            self.assertEqual(tomllib.loads(config.read_text())["skills"]["config"],
                             [{"path": str(manual), "enabled": True}])
            self.assertTrue(tomllib.loads(config.read_text())["plugins"]["pub@kit"]["enabled"])
            K.dedupe_codex()
            config.write_text(first.replace('[plugins."pub@kit"]\nenabled = true',
                                            '[plugins."pub@kit"]\nenabled = false'))
            K.dedupe_codex()
            self.assertEqual(tomllib.loads(config.read_text())["skills"]["config"],
                             [{"path": str(manual), "enabled": True}])

    def test_codex_coverage_checks_installed_skill_and_policy(self):
        manifest = K.MARKET / ".claude-plugin/marketplace.json"
        manifest.parent.mkdir(parents=True)
        manifest.write_text(json.dumps({"plugins": [{"name": "pub", "source": "./plugins/pub"}]}))
        source = K.MARKET / "plugins/pub/skills/demo/SKILL.md"
        source.parent.mkdir(parents=True)
        source.write_text("---\nname: demo\ndescription: Demo skill.\n---\n")
        home = self.h / "codex"
        home.mkdir()
        (home / "config.toml").write_text('[plugins."pub@kit"]\nenabled = true\n')
        cached = home / "plugins/cache/kit/pub/local/skills/demo/SKILL.md"
        pack = mock.Mock(agents=["codex"], rows={})
        with (mock.patch.dict(K.os.environ, {"CODEX_HOME": str(home)}),
              mock.patch.object(K, "repository_skills", return_value={}),
              mock.patch.object(K, "reference_dirs", return_value={}),
              mock.patch.object(K.shutil, "which", return_value="codex")):
            self.assertIn("missing from the plugin cache", K.agent_coverage(pack)[0][0])
            cached.parent.mkdir(parents=True)
            cached.write_text(source.read_text())
            self.assertIn("not explicit-only", K.agent_coverage(pack)[0][0])
            policy = cached.parent / "agents/openai.yaml"
            policy.parent.mkdir()
            policy.write_text("policy:\n  allow_implicit_invocation: false\n")
            self.assertEqual(K.agent_coverage(pack)[0], [])

    def test_canary_links_this_checkout_from_any_branch_proves_it_and_off_restores_the_installed_skills(self):
        repo = self.h / "repo"
        subprocess.run(["git", "init", "-q", "-b", "dev.skill/ora", str(repo)], check=True)
        for name in ("kit", "ora"):
            skill = repo / "skills" / name / "SKILL.md"
            skill.parent.mkdir(parents=True)
            skill.write_text(f"---\nname: {name}\ndescription: Test skill.\n---\n")
        script = repo / "skills/kit/packages.py"
        script.touch()
        for name in ("kit", "ora"):
            (repo / "skills" / name / f"{name}_test.py").write_text("import unittest\nclass T(unittest.TestCase):\n    def test_ok(self):\n        pass\n")
        installed = self.h / "installed/ora"  # what an agent had before: the base's ora
        installed.mkdir(parents=True)
        shared = self.h / ".agents/skills"
        shared.mkdir(parents=True)
        (shared / "ora").symlink_to(installed, target_is_directory=True)
        with mock.patch.object(K, "__file__", str(script)):
            self.assertEqual(K.canary([], True), 0)  # a dry run changes nothing
            self.assertEqual((shared / "ora").resolve(), installed.resolve())
            self.assertEqual(K.canary([], False), 0)  # on a branch dev-sync would refuse
            for root in (shared, self.h / ".claude/skills", self.h / ".cursor/skills"):
                self.assertEqual((root / "ora/SKILL.md").resolve(), (repo / "skills/ora/SKILL.md").resolve(), root)
            self.assertFalse((self.h / ".gemini/config/skills/ora").is_symlink())
            self.assertEqual((self.h / ".gemini/config/skills/ora/SKILL.md").read_text(),
                             (repo / "skills/ora/SKILL.md").read_text())
            self.assertEqual(K.canary(["status"], False), 0)
            self.assertEqual(K.canary([], False), 0)  # a second run keeps the first baseline
            self.assertEqual(K.canary(["off"], False), 0)
            self.assertEqual((shared / "ora").resolve(), installed.resolve())  # back to what was installed
            self.assertFalse((shared / "kit").exists() or (shared / "kit").is_symlink())  # a link that did not exist is removed
            self.assertFalse((self.h / ".agents/kit-canary.json").exists())
            self.assertEqual(K.canary(["off"], False), 0)  # nothing to undo is not an error
            (self.h / ".claude/skills/ora").mkdir(parents=True)
            with self.assertRaises(SystemExit):
                K.canary([], False)  # a real folder is never replaced
            with self.assertRaises(SystemExit):
                K.canary(["on", "extra"], False)

    def test_canary_installs_only_a_skill_whose_tests_exist_and_pass_and_leaves_the_rest_alone(self):
        repo = self.h / "repo"
        subprocess.run(["git", "init", "-q", "-b", "dev", str(repo)], check=True)
        passing = "import unittest\nclass T(unittest.TestCase):\n    def test_ok(self):\n        pass\n"
        for name, test in (("good", passing), ("bare", None), ("red", passing.replace("pass\n", "self.fail()\n"))):
            skill = repo / "skills" / name / "SKILL.md"
            skill.parent.mkdir(parents=True)
            skill.write_text(f"---\nname: {name}\ndescription: Test skill.\n---\n")
            if test:
                (skill.parent / f"{name}_test.py").write_text(test)
        script = repo / "skills/kit/packages.py"
        script.parent.mkdir(parents=True)
        script.touch()
        before = self.h / "installed/red"
        before.mkdir(parents=True)
        shared = self.h / ".agents/skills"
        shared.mkdir(parents=True)
        (shared / "red").symlink_to(before, target_is_directory=True)
        out = io.StringIO()
        with mock.patch.object(K, "__file__", str(script)), contextlib.redirect_stdout(out):
            self.assertEqual(K.canary([], False), 0)
        self.assertEqual((shared / "good/SKILL.md").resolve(), (repo / "skills/good/SKILL.md").resolve())
        self.assertFalse((shared / "bare").exists())
        self.assertEqual((shared / "red").resolve(), before.resolve())  # held: what the agent had stays
        self.assertIn("held: bare (no test checks it)", out.getvalue())
        self.assertIn("held: red (its tests fail", out.getvalue())

    def test_dev_sync_pushes_only_an_allowed_branch_and_links_after_push(self):
        repo, remote = self.h / "repo", self.h / "remote.git"
        subprocess.run(["git", "init", "-q", "-b", "dev", str(repo)], check=True)
        subprocess.run(["git", "init", "-q", "--bare", str(remote)], check=True)
        git = ["git", "-C", str(repo)]
        for name in ("kit", "bigbang", "dev-sync", "new-skill"):
            skill = repo / "skills" / name / "SKILL.md"
            skill.parent.mkdir(parents=True)
            skill.write_text(f"---\nname: {name}\ndescription: Test skill.\n---\n")
        script = repo / "skills/kit/packages.py"
        script.touch()
        subprocess.run([*git, "add", "skills"], check=True)
        subprocess.run([*git, "-c", "user.name=Kit Test", "-c", "user.email=test@example.com",
                        "commit", "-qm", "initial"], check=True)
        subprocess.run([*git, "remote", "add", "origin", str(remote)], check=True)
        link = self.h / ".agents/skills/dev-sync"
        with mock.patch.object(K, "__file__", str(script)), mock.patch.object(K, "main", return_value=0) as refresh:
            subprocess.run([*git, "switch", "-qc", "main"], check=True)
            with self.assertRaises(SystemExit):
                K.dev_sync([], False)
            self.assertEqual(K.dev_sync(["--allow-main"], True), 0)
            refresh.assert_not_called()
            self.assertFalse(link.exists())
            subprocess.run([*git, "switch", "-q", "dev"], check=True)
            untracked = repo / "skills/new-skill/new.py"
            untracked.touch()
            with self.assertRaises(SystemExit):
                K.dev_sync(["--push"], False)
            refresh.assert_not_called()
            gemini = self.h / ".gemini/config/skills"
            (gemini / "kit").mkdir(parents=True)
            (gemini / "kit/.kit-stub").write_text("kit-portable-v1\n")
            stale = gemini / "stale-skill"
            stale.symlink_to(self.h / ".agents/skills/stale-skill")
            self.assertEqual(K.dev_sync([], False), 0)
            self.assertTrue((self.h / ".claude/skills/new-skill").is_symlink())
            self.assertTrue((self.h / ".cursor/skills/new-skill").is_symlink())
            self.assertFalse((gemini / "new-skill").is_symlink())
            self.assertTrue((gemini / "new-skill/.kit-core").is_file())
            self.assertFalse((gemini / "kit").is_symlink())
            self.assertTrue((gemini / "kit/.kit-core").is_file())
            self.assertFalse(stale.is_symlink())
            self.assertEqual(subprocess.check_output(["git", "-C", str(remote), "for-each-ref"]), b"")
            untracked.unlink()
            refresh.reset_mock()
            self.assertEqual(K.dev_sync(["--push"], False), 0)
            refresh.assert_called_once_with(["kit-starter-pack"])
            self.assertEqual(link.resolve(), (repo / "skills/dev-sync").resolve())
            pushed = subprocess.check_output(["git", "-C", str(remote), "for-each-ref",
                                              "--format=%(refname)", "refs/heads"], text=True)
            self.assertEqual(pushed.splitlines(), ["refs/heads/dev"])

    def test_repository_skills_must_remain_model_invocable(self):
        repo = self.h / "repo"
        script = repo / "skills/kit/packages.py"
        skill = repo / "skills/kit/SKILL.md"
        skill.parent.mkdir(parents=True)
        script.touch()
        skill.write_text("---\nname: kit\ndescription: Router.\ndisable-model-invocation: true\n---\n")
        with mock.patch.object(K, "__file__", str(script)):
            with self.assertRaises(SystemExit):
                K.repository_skills()
            skill.write_text("---\nname: kit\ndescription: Router.\n---\n")
            policy = repo / "skills/kit/agents/openai.yaml"
            policy.parent.mkdir()
            policy.write_text("policy:\n  allow_implicit_invocation: false\n")
            with self.assertRaises(SystemExit):
                K.repository_skills()
            policy.write_text("policy:\n  allow_implicit_invocation: true\n")
            self.assertEqual(list(K.repository_skills()), ["kit"])

    def test_portable_links_cursor_and_agent_coverage_gates_missing_agents(self):
        repo = self.h / "repo"
        script = repo / "skills/kit/packages.py"
        core = repo / "skills/kit/SKILL.md"
        core.parent.mkdir(parents=True)
        script.touch()
        core.write_text("---\nname: kit\ndescription: Router.\n---\n")
        skill = K.MARKET / "plugins/pub/skills/demo/SKILL.md"
        skill.parent.mkdir(parents=True)
        skill.write_text('---\nname: demo\ndescription: >-\n  pub: Build a "demo".\n  Use when prototyping.\nmetadata:\n  publisher: pub\n---\n')
        (K.MARKET / ".claude-plugin").mkdir(parents=True)
        (K.MARKET / ".claude-plugin/marketplace.json").write_text(json.dumps({
            "plugins": [{"name": "pub", "source": "./plugins/pub"}]
        }))
        pack = mock.Mock(agents=["cursor", "zed", "antigravity"])
        with mock.patch.object(K, "__file__", str(script)), mock.patch.object(K.shutil, "which", return_value=None):
            problems, _ = K.agent_coverage(pack)
            self.assertTrue(any("cursor: missing core skill" in p for p in problems))
            self.assertTrue(any("cursor: missing 1/1 catalog aliases" in p for p in problems))
            for root in (self.h / ".agents/skills", self.h / ".cursor/skills"):
                root.mkdir(parents=True, exist_ok=True)
                (root / "kit").symlink_to(core.parent, target_is_directory=True)
            agy_kit = self.h / ".gemini/config/skills/kit"
            K.shutil.copytree(core.parent, agy_kit)
            (agy_kit / ".kit-core").write_text("kit-core-v1\n")
            K.portable()
            self.assertTrue((self.h / ".cursor/skills/pub-demo").is_symlink())
            self.assertFalse((self.h / ".gemini/config/skills/pub-demo").is_symlink())
            self.assertTrue((self.h / ".gemini/config/skills/pub-demo/SKILL.md").is_file())
            self.assertIn("disable-model-invocation: true", (self.h / ".agents/skills/pub-demo/SKILL.md").read_text())
            self.assertEqual(K.frontmatter(self.h / ".agents/skills/pub-demo/SKILL.md")[1],
                             'pub: Build a "demo". Use when prototyping.')
            problems, summary = K.agent_coverage(pack)
            self.assertEqual(problems, [])
            self.assertEqual(summary, [
                "cursor=1/1 core, 1/1 aliases",
                "zed=1/1 core, 1/1 aliases",
                "antigravity=1/1 core, 1/1 aliases",
            ])
            alias = self.h / ".agents/skills/pub-demo/SKILL.md"
            alias.write_text(alias.read_text().replace('pub: Build a \\"demo\\". Use when prototyping.', 'Open the Kit skill pub-demo.'))
            problems, _ = K.agent_coverage(pack)
            self.assertTrue(any("alias descriptions differ" in p for p in problems))
            agy_alias = self.h / ".gemini/config/skills/pub-demo"
            K.shutil.rmtree(agy_alias)
            agy_alias.symlink_to(self.h / ".agents/skills/pub-demo", target_is_directory=True)
            problems, _ = K.agent_coverage(pack)
            self.assertTrue(any("are symlinks (blocked by AGY read_file)" in p for p in problems))
            K.shutil.rmtree(agy_kit)
            agy_kit.symlink_to(core.parent, target_is_directory=True)
            problems, _ = K.agent_coverage(pack)
            self.assertTrue(any("core/reference skill(s)" in p and "are symlinks" in p for p in problems))

    def test_startup_context_checks_live_lists_and_fails_closed(self):
        manifest = K.MARKET / ".claude-plugin/marketplace.json"
        manifest.parent.mkdir(parents=True)
        manifest.write_text(json.dumps({"plugins": [{"name": "pub", "source": "./plugins/pub"}]}))
        skill = K.MARKET / "plugins/pub/skills/demo/SKILL.md"
        skill.parent.mkdir(parents=True)
        skill.touch()
        pack = mock.Mock(agents=["claude-code", "codex"])

        def probe(cmd, **kwargs):
            if cmd[0] == "claude":
                data = {"result": "### Skills\n\n| Skill | Source | Tokens |\n| kit | User | ~110 |\n" + claude_extra}
            else:
                data = [{"type": "message", "role": "developer", "content": [{"text":
                    "### Available skills\n- kit: Route requests. (file: /home/.agents/skills/kit/SKILL.md)\n" + codex_extra}]}]
            return subprocess.CompletedProcess(cmd, 0, json.dumps(data), "")

        claude_extra = codex_extra = ""
        with (mock.patch.object(K, "repository_skills", return_value={"kit": self.h}),
              mock.patch.object(K.shutil, "which", return_value=True),
              mock.patch.object(K, "run", side_effect=probe)):
            self.assertEqual(K.startup_context(pack), [])
            claude_extra = "| pub:demo | Plugin | ~100 |\n"
            codex_extra = "- pub:demo: Demo. (file: /home/plugins/demo/SKILL.md)\n"
            self.assertEqual(len([p for p in K.startup_context(pack) if "catalog skills loaded" in p]), 2)
            with mock.patch.object(K, "repository_skills", return_value={"missing": self.h}):
                self.assertEqual(len([p for p in K.startup_context(pack) if "core skills missing" in p]), 2)
        with (mock.patch.object(K, "repository_skills", return_value={"kit": self.h}),
              mock.patch.object(K.shutil, "which", return_value=True),
              mock.patch.object(K, "run", return_value=subprocess.CompletedProcess([], 0, "{}", ""))):
            self.assertEqual(len(K.startup_context(pack)), 2)

    def test_pack_tags_validate_and_filter_skills(self):
        import io
        from contextlib import redirect_stdout

        base = (
            "# Agents\n1. codex\n"
            "# Tags\n1. apple\n2. ios\n3. swift\n"
            "# Batteries included\n"
            "| Source | Skills | Tags |\n"
            "| --- | --- | --- |\n"
            "| [Tuist](https://github.com/tuist/agent-skills) | all | apple, ios |\n"
            "# Domains\n"
            "## ios\n"
            "Tags: apple, swift\n"
            "1. tuist/agent-skills: fix-flaky-tests, debug-generated-project\n"
        )
        pack = K.Pack(base)
        self.assertEqual(pack.tags, ["apple", "ios", "swift"])
        self.assertEqual(pack.repo_tags["tuist/agent-skills"], {"apple", "ios"})
        self.assertEqual(pack.domain_tags["ios"], {"apple", "swift"})
        self.assertEqual(pack.domains["ios"], ["tuist/agent-skills:fix-flaky-tests", "tuist/agent-skills:debug-generated-project"])

        with self.assertRaises(SystemExit):
            K.Pack(base + "Tags: undeclared\n")
        with self.assertRaises(SystemExit):
            K.Pack(base.replace("| apple, ios |", "| Bad_Tag |"))

        index = self.h / "index.json"
        index.write_text(json.dumps({
            "tuist/agent-skills": {"sha": "1", "skills": {
                "using-tuist-generated-projects": 10, "fix-flaky-tests": 10, "debug-generated-project": 10}}
        }))
        with mock.patch.object(K, "INDEX", index):
            buf = io.StringIO()
            with redirect_stdout(buf):
                self.assertEqual(K.use(pack, ["apple"]), 0)
            out = buf.getvalue()
            self.assertIn("domains: ios", out)
            self.assertIn("/tuist:using-tuist-generated-projects", out)
            self.assertIn("/tuist:fix-flaky-tests", out)

            buf = io.StringIO()
            with redirect_stdout(buf):
                self.assertEqual(K.filter_tags(pack, ["apple", "swift"]), 0)
            out = buf.getvalue()
            self.assertIn("/tuist:fix-flaky-tests", out)
            self.assertNotIn("/tuist:using-tuist-generated-projects", out)

            (K.MARKET / ".claude-plugin").mkdir(parents=True, exist_ok=True)
            (K.MARKET / ".claude-plugin/marketplace.json").write_text(json.dumps({"plugins": []}))
            with mock.patch.object(K, "repository_skills", return_value={}):
                problems, _ = K.agent_coverage(pack)
            self.assertTrue(any("unpublished skill(s)" in p and "tuist:fix-flaky-tests" in p for p in problems))

    def test_index_one_uses_cache_when_offline(self):
        cached = {"sha": "abc", "skills": {"demo": 10}}
        fail = subprocess.CompletedProcess(["git"], 128, "", "offline")
        with mock.patch.object(K, "run", return_value=fail):
            _, entry, err = K.index_one("o/r", cached)
            self.assertIsNone(entry)
            self.assertIn("does not resolve", err)
            (K.CACHE / "o@r").mkdir(parents=True)
            _, entry, err = K.index_one("o/r", cached)
            self.assertEqual(entry, cached)
            self.assertIsNone(err)

    def test_portable_inlines_skill_body_without_redirect_hop(self):
        skill = K.MARKET / "plugins/pub/skills/fix-root/SKILL.md"
        skill.parent.mkdir(parents=True)
        skill.write_text("---\nname: fix-root\ndescription: \"Fix the root cause.\"\n---\n\n# Fix Root\nTrace back first.\n")
        (K.MARKET / ".claude-plugin").mkdir(parents=True, exist_ok=True)
        (K.MARKET / ".claude-plugin/marketplace.json").write_text(json.dumps({
            "plugins": [{"name": "pub", "source": "./plugins/pub"}]
        }))
        with mock.patch.object(K, "dedupe_codex"):
            K.portable()
        dest = self.h / ".gemini/config/skills/pub-fix-root"
        self.assertFalse(dest.is_symlink())
        stub = (dest / "SKILL.md").read_text()
        self.assertIn("disable-model-invocation: true", stub)
        self.assertIn("# Fix Root\nTrace back first.", stub)
        self.assertNotIn("Open `~/", stub)


if __name__ == "__main__":
    unittest.main()
