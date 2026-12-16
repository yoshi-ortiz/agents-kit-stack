import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import proposalgate  # noqa: E402

ROOT = "/repo"


def call(tool, path, **extra):
    return {"tool_name": tool, "tool_input": {"file_path": path, **extra}, "cwd": ROOT}


class ProposalGate(unittest.TestCase):
    def test_PROPOSE_1_a_direct_edit_of_the_board_is_refused_with_the_way_through(self):
        for path in ("/repo/skills/suite/babysitting/babysitter.md", "/repo/draft/behaviors.csv", "/repo/draft/blocks.csv", "/repo/.harness/runbooks.layout.csv"):
            why = proposalgate.verdict(call("Edit", path), ROOT)
            self.assertIn("proposal.py propose", why, path)

    def test_PROPOSE_2_ui_code_tests_and_other_files_pass(self):
        for path in ("/repo/skills/suite/determdinistic/app/review.js", "/repo/skills/fix/scripts/askgate.py", "/repo/skills/suite/determdinistic/editor.py", "/repo/draft/learnings.md", "/repo/AGENTS.md", "/elsewhere/skills/suite/x.md"):
            self.assertEqual(proposalgate.verdict(call("Write", path), ROOT), "", path)

    def test_PROPOSE_3_reads_and_other_tools_pass(self):
        self.assertEqual(proposalgate.verdict(call("Read", "/repo/skills/suite/babysitting/babysitter.md"), ROOT), "")

    def test_PROPOSE_4_the_apps_own_accept_is_not_a_tool_call_so_it_is_never_blocked(self):
        self.assertEqual(proposalgate.verdict({"tool_name": "Bash", "tool_input": {"command": "ls"}, "cwd": ROOT}, ROOT), "")


if __name__ == "__main__":
    unittest.main()
