import shutil
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import manifest_run as mr  # noqa: E402


class ManifestRun(unittest.TestCase):
    def test_MAN_1_cad_check_fails_on_an_empty_repo_and_passes_on_one_with_a_makefile(self):
        r = mr.run("cad")
        self.assertEqual((r["empty"], r["conforming"]), ("fail", "pass"))

    def test_MAN_2_sketch_stops_on_purpose_until_the_brief_is_filled(self):
        r = mr.run("sketch")
        self.assertEqual(r["scaffolded"], "fail")  # the fresh brief has empty fields
        self.assertEqual(r["conforming"], "pass")  # the same check passes once they are written

    @unittest.skipUnless(shutil.which("pandoc"), "pandoc is not installed")
    def test_MAN_3_book_scaffold_builds(self):
        self.assertEqual(mr.run("book")["scaffolded"], "pass")

    def test_MAN_4_a_domain_whose_steps_need_the_network_is_reported_not_run_never_passed(self):
        r = mr.run("astro")
        self.assertEqual(r["scaffolded"], "not run")
        self.assertIn("steps", r["why"])

    def test_MAN_5_the_verdict_is_proven_only_when_every_domain_ran_and_behaved(self):
        good = {"cad": {"ok": True, "ran": True}, "book": {"ok": True, "ran": True}}
        self.assertEqual(mr.verdict(good)[0], "proven")
        self.assertEqual(mr.verdict({**good, "astro": {"ok": True, "ran": False}})[0], "unproven")
        self.assertEqual(mr.verdict({**good, "cad": {"ok": False, "ran": True}})[0], "broken")


if __name__ == "__main__":
    unittest.main()
