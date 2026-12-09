import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import facepalm  # noqa: E402


class Facepalm(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "context").mkdir()
        (self.root / "context/learnings.md").write_text("```csv\nid,rule\nL-1,closing-ask\nL-2,patronizing\n```\n")

    def test_FACE_1_each_session_writes_its_own_file_and_one_line_per_facepalm(self):
        facepalm.log(self.root, "s1", "asked on a decided step", "L-1")
        facepalm.log(self.root, "s1", "asked again", "L-1")
        facepalm.log(self.root, "s2", "praised the owner", "L-2")
        files = sorted(p.name for p in (self.root / ".bigbang/facepalms").iterdir())
        self.assertEqual(files, ["s1.jsonl", "s2.jsonl"])
        self.assertEqual(len((self.root / ".bigbang/facepalms/s1.jsonl").read_text().splitlines()), 2)

    def test_FACE_2_count_merges_on_read_and_the_same_rule_twice_is_a_breach(self):
        facepalm.log(self.root, "s1", "a", "L-1")
        facepalm.log(self.root, "s2", "b", "L-1")
        facepalm.log(self.root, "s2", "c", "L-2")
        out = facepalm.count(self.root)
        self.assertEqual((out["total"], out["by_rule"], out["breaches"]), (3, {"L-1": 2, "L-2": 1}, ["L-1"]))

    def test_FACE_3_a_facepalm_with_no_rule_or_an_unknown_rule_opens_a_ticket_to_write_one(self):
        facepalm.log(self.root, "s1", "new mistake", "none")
        facepalm.log(self.root, "s1", "old mistake", "L-9")
        out = facepalm.count(self.root)
        self.assertEqual(sorted(w["what"] for w in out["unruled"]), ["new mistake", "old mistake"])

    def test_FACE_4_a_verdict_needs_enough_facepalms_each_with_a_rule_and_none_repeated(self):
        self.assertEqual(facepalm.verdict(facepalm.count(self.root))[0], "unproven")  # none yet
        for i in range(10):
            facepalm.log(self.root, f"s{i}", f"m{i}", "L-1" if i < 5 else "L-2")
        self.assertEqual(facepalm.verdict(facepalm.count(self.root))[0], "repeating")  # ten, but a rule broke again
        other = Path(tempfile.mkdtemp())
        (other / "context").mkdir()
        (other / "context/learnings.md").write_text("```csv\nid,rule\n" + "".join(f"L-{n},r{n}\n" for n in range(1, 11)) + "```\n")
        for i in range(10):
            facepalm.log(other, f"s{i}", f"m{i}", f"L-{i + 1}")
        self.assertEqual(facepalm.verdict(facepalm.count(other))[0], "learned")
        facepalm.log(other, "s99", "again", "L-3")
        self.assertEqual(facepalm.verdict(facepalm.count(other))[0], "repeating")


if __name__ == "__main__":
    unittest.main()
