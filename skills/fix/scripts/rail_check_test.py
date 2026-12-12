import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rail_check as rc  # noqa: E402


class RailCheck(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = Path(tmp.name)
        self.lab = self.d / "lab"
        (self.lab / "skills/fix").mkdir(parents=True)
        (self.lab / "skills/kit").mkdir(parents=True)
        (self.lab / "AGENTS.md").write_text("# LAB\n\n## Who you are\n\nThe Super Human is the owner.\n")
        self.repo = self.d / "repo"
        self.campus = self.repo / "campus"
        self.campus.mkdir(parents=True)
        self.home = self.d / "home"
        (self.home / ".agents/skills").mkdir(parents=True)

    def test_RAIL_1_a_campus_whose_compass_leaves_out_the_babysitter_is_not_railed(self):
        (self.repo / "guardrail.toml").write_text('compass = ["tanks"]\n')
        ok, why = rc.compass(self.campus)
        self.assertFalse(ok)
        self.assertIn("babysitter", why)
        (self.repo / "guardrail.toml").write_text('compass = ["goals", "babysitter", "tanks"]\n')
        self.assertTrue(rc.compass(self.campus)[0])

    def test_RAIL_2_the_agents_skills_must_resolve_into_the_lab_checkout_not_a_stale_worktree(self):
        stale = self.d / "stale/skills/fix"
        stale.mkdir(parents=True)
        os.symlink(stale, self.home / ".agents/skills/fix")
        ok, why = rc.skill_links(self.lab, self.home, names=("fix",))
        self.assertFalse(ok)
        self.assertIn("stale", why)
        (self.home / ".agents/skills/fix").unlink()
        os.symlink(self.lab / "skills/fix", self.home / ".agents/skills/fix")
        self.assertTrue(rc.skill_links(self.lab, self.home, names=("fix",))[0])

    def test_RAIL_3_a_gate_must_be_registered_in_a_settings_file_the_campus_session_reads(self):
        ok, why = rc.hooks(self.campus, self.home, gates=("grantgate.py",))
        self.assertFalse(ok)
        (self.repo / ".claude").mkdir()
        (self.repo / ".claude/settings.json").write_text(json.dumps({"hooks": {"Stop": [{"hooks": [{"type": "command", "command": f'python3 "{self.lab}/skills/fix/scripts/grantgate.py"'}]}]}}))
        self.assertTrue(rc.hooks(self.campus, self.home, gates=("grantgate.py",))[0])

    def test_RAIL_4_the_campus_must_load_the_lab_model_through_an_import_of_the_lab_files(self):
        (self.campus / "AGENTS.md").write_text("# Campus\n\nits own rules\n")
        self.assertFalse(rc.loaded_model(self.campus, self.lab)[0])
        (self.repo / "CLAUDE.md").write_text(f"@{self.lab}/skills/babysit/MODEL.md\n@AGENTS.md\n")  # at the repo root, above the campus
        self.assertTrue(rc.loaded_model(self.campus, self.lab)[0])

    def test_RAIL_5_the_report_names_each_missing_rail_and_exits_nonzero(self):
        rows = rc.run(self.campus, self.lab, self.home)
        self.assertEqual([r[0] for r in rows], ["compass", "skills", "hooks", "model"])
        self.assertTrue(any(not r[1] for r in rows))

    def test_RAIL_2_a_worktree_inside_the_lab_checkout_is_still_stale(self):
        inner = self.lab / ".bigbang/wt/ora-goal/skills/fix"
        inner.mkdir(parents=True)
        os.symlink(inner, self.home / ".agents/skills/fix")
        ok, why = rc.skill_links(self.lab, self.home, names=("fix",))
        self.assertFalse(ok)
        self.assertIn("stale", why)

    def test_RAIL_2_run_from_a_linked_worktree_the_lab_is_the_main_checkout(self):
        wt = self.d / "wt"
        wt.mkdir()
        (wt / ".git").write_text(f"gitdir: {self.lab}/.git/worktrees/wt\n")
        self.assertEqual(rc.lab_root(wt), self.lab)
        self.assertEqual(rc.lab_root(self.lab), self.lab)


if __name__ == "__main__":
    unittest.main()
