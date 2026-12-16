import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import specgate  # noqa: E402

TABLE = "Two designs.\n\n| Task | Tool |\n| --- | --- |\n| Models | Ollama |\n"
DESIGN = {"type": "user", "message": {"content": "<command-name>/pstack:architect</command-name>"}}
FOLLOW = {"type": "user", "message": {"content": "how to virtualize this gpu?"}}


def tool(name):
    return {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": name, "input": {}}]}}


def run(rows, reply=TABLE, **event):
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "t.jsonl"
        path.write_text("\n".join(json.dumps(r) for r in rows))
        return specgate.why({"transcript_path": str(path), "last_assistant_message": reply, **event})


class SpecGate(unittest.TestCase):
    def test_SPEC_1_design_findings_left_in_chat_are_held(self):
        self.assertIn("file", run([DESIGN, FOLLOW, tool("Read")]))

    def test_SPEC_2_findings_written_this_turn_pass(self):
        self.assertEqual(run([DESIGN, FOLLOW, tool("Write")]), "")

    def test_SPEC_3_a_write_in_an_earlier_turn_does_not_count(self):
        self.assertTrue(run([DESIGN, tool("Write"), FOLLOW]))

    def test_SPEC_4_no_design_command_no_table_or_second_stop_pass(self):
        self.assertEqual(run([FOLLOW]), "")
        self.assertEqual(run([DESIGN, FOLLOW], reply="Yes, it passes."), "")
        self.assertEqual(run([DESIGN, FOLLOW], stop_hook_active=True), "")


if __name__ == "__main__":
    unittest.main()
