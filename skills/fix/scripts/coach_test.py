"""coach: the LAB's campus visit gives the CEO one live decision, from the campus's own files, and says what it could not find."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coach  # noqa: E402


def campus(files, commit="ship the thing"):
    tmp = Path(tempfile.mkdtemp())
    for rel, text in files.items():
        (tmp / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp / rel).write_text(text)
    for args in (["init", "-q"], ["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", commit]):
        subprocess.run(["git", "-C", str(tmp), *args], check=True, capture_output=True)
    return tmp


class Coach(unittest.TestCase):
    def test_COACH_1_one_decision_with_goal_change_source_and_check(self):
        root = campus({"AGENTS.md": "# Campus\n", "guardrail.toml": 'test = "python3 -m unittest"\n', "ROADMAP.md": "# Roadmap\n\n## Goal\n\nShip the cutter calibration.\n\n## Order\n\n1. one\n"})
        got = coach.decision(root)
        self.assertEqual((got["goal"], got["source"], got["check"]), ("Ship the cutter calibration.", "ROADMAP.md", "python3 -m unittest"))
        self.assertEqual(got["changed"], ["ship the thing"])
        self.assertEqual(got["missing"], [])

    def test_COACH_3_an_epic_win_heading_is_the_goal(self):
        got = coach.decision(campus({"AGENTS.md": "x", "ROADMAP.md": "# Roadmap\n\n## EPIC WIN · blade ready\n\ntext\n"}))
        self.assertEqual(got["goal"], "blade ready")

    def test_COACH_2_what_is_missing_is_named_not_guessed(self):
        got = coach.decision(campus({"README.md": "x"}))
        self.assertEqual(got["goal"], "")
        self.assertEqual(sorted(got["missing"]), ["AGENTS.md", "check", "goal"])
        self.assertIn("unverified", coach.render(got))


if __name__ == "__main__":
    unittest.main()
