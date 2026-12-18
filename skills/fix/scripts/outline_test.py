"""outline_test: every tracked top-level entry is named in the codebase outline, so junk cannot hide (owner, 2026-12-18)."""
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


class Outline(unittest.TestCase):
    def test_OUTLINE_1_every_tracked_top_level_entry_is_in_the_outline(self):
        files = subprocess.check_output(["git", "-C", str(ROOT), "ls-files"]).decode().split("\n")
        tops = {f.split("/")[0] + ("/" if "/" in f else "") for f in files if f}
        text = (ROOT / "spec/codebase-outline.memo.md").read_text(encoding="utf-8")
        self.assertEqual(sorted(t for t in tops if f"`{t}`" not in text), [])


if __name__ == "__main__":
    unittest.main()
