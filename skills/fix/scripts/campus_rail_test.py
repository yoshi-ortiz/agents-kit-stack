import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import campus_rail as cr  # noqa: E402
import rail_check as rc  # noqa: E402


class CampusRail(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = Path(tmp.name)
        self.lab = self.d / "lab"
        (self.lab / "skills/babysit").mkdir(parents=True)
        (self.lab / "skills/babysit/MODEL.md").write_text("# Model\n\nThe Super Human is the owner.\n")
        self.home = self.d / "home"
        (self.home / ".agents/skills").mkdir(parents=True)
        self.repo = self.d / "repo"
        self.campus = self.repo / "loklik"
        self.campus.mkdir(parents=True)
        (self.repo / "guardrail.toml").write_text('base = "main"\ncompass = ["tanks"]\n')
        (self.repo / "AGENTS.md").write_text("# Repo\n")
        subprocess.run(["git", "init", "-q", str(self.repo)], check=True)
        subprocess.run(["git", "-C", str(self.repo), "add", "-A"], check=True)
        subprocess.run(["git", "-C", str(self.repo), "-c", "user.email=a@b", "-c", "user.name=x", "commit", "-qm", "init"], check=True)

    def test_CAMP_1_the_lead_of_a_campus_with_no_guardrail_of_its_own_is_the_architect(self):
        self.assertEqual(cr.lead_role(self.campus), "Architect")
        self.assertEqual(cr.lead_role(self.repo), "Manager")

    def test_CAMP_2_the_patch_turns_on_the_babysitter_imports_the_digest_and_registers_the_gate(self):
        patch = cr.patch(self.campus, self.lab)
        self.assertIn('compass = ["goals", "babysitter", "tanks"]', patch)
        self.assertIn(f"@{self.lab}/skills/babysit/MODEL.md", patch)
        self.assertIn("grantgate.py", patch)
        self.assertNotIn("Cyber Yoshi", patch)

    def test_CAMP_3_the_patch_applies_to_the_campus_repo_and_leaves_it_railed(self):
        patch = cr.patch(self.campus, self.lab)
        (self.d / "p.patch").write_text(patch)
        subprocess.run(["git", "-C", str(self.repo), "apply", "--check", str(self.d / "p.patch")], check=True)
        subprocess.run(["git", "-C", str(self.repo), "apply", str(self.d / "p.patch")], check=True)
        self.assertTrue(rc.compass(self.campus)[0])
        self.assertTrue(rc.hooks(self.campus, self.home)[0])
        self.assertTrue(rc.loaded_model(self.campus, self.lab)[0])

    def test_CAMP_4_a_second_patch_after_the_first_is_empty_so_running_it_twice_changes_nothing(self):
        (self.d / "p.patch").write_text(cr.patch(self.campus, self.lab))
        subprocess.run(["git", "-C", str(self.repo), "apply", str(self.d / "p.patch")], check=True)
        self.assertEqual(cr.patch(self.campus, self.lab).strip(), "")

    def test_CAMP_5_the_link_commands_point_every_lab_skill_at_this_checkout(self):
        cmds = cr.link_commands(self.lab, self.home)
        for name in ("fix", "kit", "babysit"):
            self.assertTrue(any(f"{self.lab}/skills/{name}" in c and f"{self.home}/.agents/skills/{name}" in c for c in cmds), name)

    def test_CAMP_6_a_gate_already_registered_with_or_without_quotes_is_not_registered_again(self):
        (self.repo / ".claude").mkdir()
        (self.repo / ".claude/settings.json").write_text('{"hooks": {"Stop": [{"hooks": [{"type": "command", "command": "python3 %s/skills/fix/scripts/grantgate.py"}]}]}}' % self.lab)
        self.assertNotIn("settings.json", cr.patch(self.campus, self.lab))


if __name__ == "__main__":
    unittest.main()
