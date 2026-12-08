import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import oragate  # noqa: E402


class OraGate(unittest.TestCase):
    def event(self, text, campus=True, active=False):
        d = Path(tempfile.mkdtemp())
        if campus:
            (d / "guardrail.toml").write_text("")
        t = d / "t.jsonl"
        t.write_text(json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": text}]}}) + "\n")
        return {"cwd": str(d), "transcript_path": str(t), "stop_hook_active": active}

    def test_ORA_5_a_campus_reply_without_a_tldr_is_blocked_once(self):
        self.assertIn("TLDR:", oragate.verdict(self.event("Done.")))
        self.assertEqual(oragate.verdict(self.event("Done.", active=True)), "")

    def test_ORA_5_a_closing_tldr_or_a_non_campus_passes(self):
        self.assertEqual(oragate.verdict(self.event("Hecho.\n\nTLDR: todo listo; decide si sigo.")), "")
        self.assertEqual(oragate.verdict(self.event("Done.", campus=False)), "")
        self.assertIn("TLDR:", oragate.verdict(self.event("x\n\nTLDR: " + "palabra " * 26)))


if __name__ == "__main__":
    unittest.main()
