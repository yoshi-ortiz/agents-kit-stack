import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).absolute().parent))
import claims  # noqa: E402

ROW = dict.fromkeys(claims.FIELDS, "")


def row(**kw):
    return {**ROW, **kw}


class ClaimsTest(unittest.TestCase):
    def test_verdict_is_computed_from_exit_code_and_raw_file(self):
        v = claims.verdict
        self.assertEqual(v("none", None, False), "unfalsifiable")
        self.assertEqual(v("unresolved", None, False), "unfalsifiable")
        self.assertEqual(v("tests", 1, True), "refuted")
        self.assertEqual(v("tests", 0, True), "backed")
        self.assertEqual(v("tests", 0, False), "provisional")
        self.assertEqual(v("cmd", None, False), "provisional")

    def test_every_contract_row_resolves_to_existing_tests(self):
        tests = claims.test_files()
        for r in claims.seed([]):
            kind, payload = claims.resolve(r, tests)
            self.assertIn(kind, ("tests", "none"), f"{r['claim']}: {payload}")

    def test_seed_is_idempotent_and_keeps_hand_rows(self):
        hand = row(id="G-9", claim="x", kind="goal", falsifier="none", verdict="unfalsifiable")
        once = claims.seed([hand])
        twice = claims.seed(once)
        self.assertEqual(once, twice)
        self.assertEqual(twice[-1]["id"], "G-9")

    def test_unresolved_falsifier_cannot_be_backed(self):
        bad = row(id="G-1", kind="measure", falsifier="probe:nope", verdict="backed", result="exit 0")
        self.assertTrue(any("no resolvable falsifier" in p for p in claims.check_rows([bad], {})))

    def test_backed_row_needs_a_committed_raw_file(self):
        r = row(id="G-1", kind="measure", falsifier="probe:agents-lines", verdict="backed", result="exit 0",
                last_run="abc:.harness/evals/audit/none.txt")
        self.assertTrue(any("backed with no committed raw output" in p for p in claims.check_rows([r], {})))

    def test_uncited_cured_fails_and_a_backed_citation_passes(self):
        backed = row(id="G-1", verdict="backed")
        hits, _ = claims.scan("d.md", "A campus is cured while nothing reaches the owner.", [backed])
        self.assertEqual(hits, [(1, "cured")])
        hits, _ = claims.scan("d.md", "A campus is cured while x. claim:G-1", [backed])
        self.assertEqual(hits, [])
        hits, _ = claims.scan("d.md", "A campus is cured while x. claim:G-1", [row(id="G-1", verdict="refuted")])
        self.assertEqual(len(hits), 1)

    def test_dementia_cure_is_a_strict_word(self):
        hits, _ = claims.scan("d.md", "the dementia cure is proven", [])
        self.assertEqual(hits, [(1, "dementia cure")])

    def test_defined_words_are_counted_not_failed(self):
        hits, soft = claims.scan("d.md", "a ticket is live and a method edit is kept", [])
        self.assertEqual((hits, soft), ([], 1))

    def test_prereg_commit_precedes_every_audit_result(self):
        root = claims.ROOT
        OLD = "rail"  # the audit lived here before 2026-12-16
        log = subprocess.run("git log --diff-filter=A --format=%ct --name-only --no-renames -- .harness/evals/audit " + OLD + "/evals/audit", shell=True, cwd=root,
                             capture_output=True, text=True).stdout.splitlines()
        times, ts = {}, 0
        for l in log:
            if l.isdigit():
                ts = int(l)
            elif l:
                key = l.replace(OLD + "/", ".harness/", 1)
                times[key] = min(ts, times.get(key, ts))
        pre = times.get(".harness/evals/audit/PREREG.md")
        if pre is None:
            self.skipTest("PREREG.md not committed on this branch")
        later = {f: t for f, t in times.items() if f != ".harness/evals/audit/PREREG.md" and "/owner-patches/" not in f}
        self.assertTrue(all(t >= pre for t in later.values()), [f for f, t in later.items() if t < pre])


if __name__ == "__main__":
    unittest.main()
