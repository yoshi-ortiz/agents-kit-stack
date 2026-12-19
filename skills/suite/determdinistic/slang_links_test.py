import tempfile
import unittest
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import slang_links as S


class SlangLinksTest(unittest.TestCase):
    def test_real_links_csv_has_no_dangling_paths(self):
        self.assertEqual(S.check(), [])
        self.assertTrue(S.lookup("cook"))
        self.assertTrue(S.lookup("solution approval"))
        self.assertTrue(any("guardrail.py" in r["gate"] for r in S.lookup("parachute")))

    def test_check_flags_missing_runbook_or_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = Path(tmp) / "links.csv"
            csv_path.write_text("slang,term,runbook,gate\nfoo,Foo,nope.md,missing.py\n", encoding="utf-8")
            bad = S.check(root=tmp, path=csv_path)
            self.assertEqual(len(bad), 2)
            self.assertIn("nope.md", bad[0])
            self.assertIn("missing.py", bad[1])


if __name__ == "__main__":
    unittest.main()
