"""proseburn_test: a changed runbook is burned only when prose lines fall and a gate or csv block is added."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import proseburn  # noqa: E402

OLD = "# R\n\nTrigger: x.\nFirst think hard.\nThen decide well.\nBe careful.\n"
NEW = "# R\n\nTrigger: x.\n\n```python\nif not evidence: stop('ask')\n```\n"


class ProseBurn(unittest.TestCase):
    def test_BURN_1_less_prose_and_a_new_gate_is_a_burn(self):
        self.assertTrue(proseburn.burn(OLD, NEW)["burned"])

    def test_BURN_2_shorter_prose_alone_is_not_a_burn(self):
        self.assertFalse(proseburn.burn(OLD, "# R\n\nTrigger: x.\n")["burned"])

    def test_BURN_3_a_gate_added_beside_all_the_old_prose_is_not_a_burn(self):
        self.assertFalse(proseburn.burn(OLD, OLD + "```csv\na,b\n```\n")["burned"])


if __name__ == "__main__":
    unittest.main()
