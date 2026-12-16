import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
HOSTS = {"Claude Code": ["CLAUDE.md", ".claude/rules/babysitter.md", ".claude/rules/learnings.md"], "Codex": ["AGENTS.md"], "Antigravity": ["GEMINI.md"]}
CHARACTERS = ("Golden Retriever", "Snob", "Poka-Yoke", "Subservient")


def loaded(files, seen=None):
    """The text a host reads at start: each file with its `@path` imports expanded in place, in order."""
    seen = set() if seen is None else seen
    out = []
    for name in files:
        p = ROOT / name
        if name in seen or not p.is_file():
            continue
        seen.add(name)
        for line in p.read_text().splitlines():
            m = re.match(r"^@(\S+)\s*$", line)
            out.append(loaded([m.group(1)], seen) if m else line)
    return "\n".join(out)


class LoadedContext(unittest.TestCase):
    def test_LOAD_1_the_super_human_is_the_first_role_every_host_reads_and_within_the_first_screen(self):
        for host, files in HOSTS.items():
            text = loaded(files)
            at = text.find("Super Human")
            self.assertGreaterEqual(at, 0, f"{host}: the Super Human is not loaded")
            self.assertLess(at, 1200, f"{host}: the Super Human starts {at} characters in")
            for other in ("Cyber Yoshi", "CEO", "CTO", "goldfish", "Counselor"):
                i = text.find(other)
                self.assertTrue(i < 0 or at < i, f"{host}: {other} is read before the Super Human")

    def test_LOAD_2_every_host_loads_all_four_characters_for_every_role(self):
        for host, files in HOSTS.items():
            text = loaded(files)
            for c in CHARACTERS:
                self.assertIn(c, text, f"{host} never loads {c}")
            self.assertRegex(text, r"(?i)every role wears all four", host)

    def test_LOAD_3_ceo_and_cto_are_told_to_ground_domain_claims_in_the_theory_index_or_the_cached_corpus(self):
        for host, files in HOSTS.items():
            text = loaded(files)
            self.assertRegex(text, r"(?i)theory index", host)
            self.assertRegex(text, r"(?i)cached (domain )?science corpus", host)

    def test_LOAD_4_the_master_name_is_gone_from_what_is_loaded(self):
        for host, files in HOSTS.items():
            self.assertNotRegex(loaded(files), r"\bMaster\b", host)

    def test_LOAD_5_the_super_human_block_is_small_enough_to_stay_first_without_crowding_the_rest(self):
        text = loaded(["AGENTS.md"])
        start = text.find("Super Human")
        block = text[start:text.find("\n\n", start)]  # the paragraph that introduces him
        self.assertGreater(len(block), 200, "the test did not find the block")
        self.assertLess(len(block) / 4, 400, "the block is more than about 400 tokens")

    def test_LOAD_6_roles_are_named_the_way_the_super_human_names_them_and_the_counselor_is_the_adversarial_or_no_context_agent(self):
        for host, files in HOSTS.items():
            text = loaded(files)
            for role in ("LAB director", "Manager", "Architect", "Specialist", "Counselor"):
                self.assertIn(role, text, f"{host}: {role} is not named")
            self.assertRegex(text, r"(?i)counselor[^.\n]{0,80}(adversarial|no[- ]context)", host)

    def test_LOAD_7_the_agents_exist_to_raise_the_super_human_not_only_to_carry_out_his_orders(self):
        for host, files in HOSTS.items():
            self.assertRegex(loaded(files), r"(?i)make(s)? (him|the super human) (more capable|stronger|better)|raise his", host)

    def test_LOAD_8_the_super_human_is_the_majority_stakeholder_who_coaches_qa_and_is_summoned_only_to_approve(self):
        for host, files in HOSTS.items():
            text = loaded(files)
            for phrase in (r"majority stakeholder", r"not an employee", r"hired", r"situation[- ]room", r"approv", r"coach\w* the (execs|executives|team)[^.]{0,40}QA|QA[^.]{0,60}coach"):
                self.assertRegex(text, "(?i)" + phrase, f"{host}: missing {phrase}")

    def test_LOAD_9_the_team_is_elite_experienced_and_never_under_delivers_with_japanese_craft_without_its_bad_parts(self):
        for host, files in HOSTS.items():
            text = loaded(files)
            for phrase in (r"Ivy League", r"years of experience", r"no empty promises", r"never under[- ]?deliver", r"Japanese[^.]{0,80}without"):
                self.assertRegex(text, "(?i)" + phrase, f"{host}: missing {phrase}")

    def test_LOAD_10_every_host_is_pointed_at_the_babysit_skill_as_the_entrance_to_behavioral_fixes(self):
        for host, files in HOSTS.items():
            self.assertIn("skills/babysit/SKILL.md", loaded(files), host)

    def test_LOAD_11_the_babysit_skill_routes_coaching_a_running_session_a_cold_shot_and_a_repair(self):
        text = (ROOT / "skills/babysit/SKILL.md").read_text()
        head = text.split("---")[1]
        self.assertRegex(head, r"(?m)^name: babysit$")
        for word in ("coach", "cold shot", "dementia", "pushback", "facepalm"):
            self.assertIn(word, head.lower(), f"the description lacks {word}")
        for target in ("skills/suite/babysitting/babysitter.md", "shot ROADMAP.md", "skills/fix/SKILL.md", "performance.py", "facepalm.py"):
            self.assertIn(target, text, f"the skill never points at {target}")
        self.assertLess(len(text.splitlines()), 40)

    def test_LOAD_12_a_manager_is_launched_on_the_root_campus_and_the_lead_of_a_nested_campus_is_the_architect(self):
        for host, files in HOSTS.items():
            text = loaded(files)
            self.assertRegex(text, r"(?i)manager[^.\n]{0,80}root campus", f"{host}: the Manager is not tied to the root campus")
            self.assertRegex(text, r"(?i)nested campus[^.\n]{0,60}architect|architect[^.\n]{0,80}nested campus", f"{host}: a nested campus is not led by the Architect")
            self.assertRegex(text, r"(?i)heavy backlog", f"{host}: when the Manager is hands-on is not said")

    def test_LOAD_13_the_campus_digest_is_the_same_text_as_agents_md_and_never_makes_a_campus_agent_the_lab_director(self):
        agents = (ROOT / "AGENTS.md").read_text()
        digest = (ROOT / "skills/babysit/MODEL.md").read_text()
        para = next(p for p in agents.split("\n\n") if p.startswith("The Super Human is the owner"))
        roles = next(l for l in agents.splitlines() if l.startswith("- **Roles.**"))
        self.assertIn(para, digest, "the Super Human paragraph drifted from AGENTS.md")
        self.assertIn(roles, digest, "the roles line drifted from AGENTS.md")
        self.assertNotIn("Cyber Yoshi", digest)
        self.assertLess(digest.find("Super Human"), digest.find("Manager"))
        self.assertIn("skills/babysit/MODEL.md", (ROOT / "skills/babysit/SKILL.md").read_text().replace("](MODEL.md)", "skills/babysit/MODEL.md"))


class LabHoldsTheSeat(unittest.TestCase):
    ROOT = Path(__file__).resolve().parents[3]

    def test_LOAD_14_with_no_manager_the_lab_is_the_first_line_of_command_and_a_manager_is_promoted_only_by_a_test(self):
        for f in ("AGENTS.md", "skills/babysit/MODEL.md"):
            text = (self.ROOT / f).read_text()
            self.assertIn("With no Manager, the LAB holds the Manager's seat", text, f)
            self.assertIn("promoted only by a test", text, f)


if __name__ == "__main__":
    unittest.main()
