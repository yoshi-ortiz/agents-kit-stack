"""Cooking logic: a kept change needs a held-out campus that agrees, a better reward is never reverted, and a baseline was run."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cooking  # noqa: E402

RESULT = "Interval: -22 .. -8 (95% bootstrap, seed 7)\nN: 12\nMinimum effect: 6\nHeld-out: keynote agrees\nSettings tried: 1\nClean findings: 0 of 40 sessions (rule of three: at most 7.5%)\n"
KEPT = "Baseline: replay of 6 events\nChange: gate b\nWaste: 0 -> 0\nGoliath burn: 33 -> 18\nBreach: none\n" + RESULT + "Verdict: kept\n"


class CookingLogic(unittest.TestCase):
    def test_COOK_1_a_kept_record_needs_a_held_out_campus_that_agrees(self):
        self.assertEqual(cooking.judge(KEPT), [])
        without = "\n".join(l for l in KEPT.splitlines() if not l.startswith("Held-out:")) + "\n"
        self.assertIn("Held-out", cooking.judge(without)[0])
        self.assertIn("held-out", cooking.judge(KEPT.replace("agrees", "disagrees"))[0])
        self.assertIn("held-out", cooking.judge(KEPT.replace("keynote agrees", "none: only one campus has transcripts"))[0])

    def test_COOK_2_a_better_reward_with_no_breach_is_never_reverted(self):
        reverted = KEPT.replace("Verdict: kept", "Verdict: reverted")
        self.assertIn("better reward", cooking.judge(reverted)[0])
        self.assertEqual(cooking.judge(reverted.replace("Breach: none", "Breach: 80 findings on clean sessions")), [])
        self.assertEqual(cooking.judge(reverted.replace("33 -> 18", "33 -> 40")), [])

    def test_LOOP_3_a_one_campus_record_is_kept_only_when_its_window_passed_with_no_recurrence(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "a_test.py").write_text("def test_X_1_no_relay(): pass\n")
            record = "Campus: homelab\nGate: ask-after-order\nTest: test_X_1_no_relay\nSince: 2026-12-01\nExpires: 2026-12-08\nBreach: none\nVerdict: kept\n"
            self.assertEqual(cooking.judge(record, root=root), [])
            self.assertIn("window", cooking.judge(record.replace("2026-12-08", "2999-01-01"), root=root)[0])
            self.assertIn("test", cooking.judge(record.replace("test_X_1_no_relay", "test_missing"), root=root)[0])
            (root / ".bigbang/facepalms").mkdir(parents=True)
            (root / ".bigbang/facepalms/s.jsonl").write_text('{"what": "again", "rule": "ask-after-order", "ts": "2026-12-05", "session": "s"}\n')
            self.assertIn("came back", cooking.judge(record, root=root)[0])
            self.assertEqual(cooking.judge(record.replace("Verdict: kept", "Verdict: reverted"), root=root), [])

    def test_GOAL_6_a_worse_measured_change_is_not_excused_by_an_inconclusive_verdict(self):
        worse = KEPT.replace("33 -> 18", "1 -> 99").replace("Verdict: kept", "Verdict: inconclusive\nNeeds: more")
        self.assertIn("rotten", cooking.judge(worse)[0])

    def test_COOK_3_a_kept_record_needs_a_baseline_that_ran(self):
        self.assertIn("baseline", cooking.judge(KEPT.replace("replay of 6 events", "none run"))[0])
        provisional = KEPT.replace("Verdict: kept", "Verdict: provisional\nExpires: 2026-12-10").replace("replay of 6 events", "none run")
        self.assertEqual(cooking.judge(provisional), [])

    def test_COOK_4_a_main_eligible_record_is_kept_with_its_held_out_campus(self):
        self.assertTrue(cooking.main_eligible(KEPT))
        self.assertFalse(cooking.main_eligible(KEPT.replace("keynote agrees", "keynote disagrees")))

    def test_COOK_5_every_record_carries_its_interval_n_and_held_out_result(self):
        for line in ("Interval:", "N:", "Minimum effect:", "Held-out:", "Settings tried:", "Clean findings:"):
            cut = "\n".join(l for l in KEPT.splitlines() if not l.startswith(line)) + "\n"
            self.assertIn(line.rstrip(":"), cooking.judge(cut)[0], line)

    def test_COOK_6_a_small_sample_cannot_be_kept_or_reverted_only_inconclusive(self):
        small = KEPT.replace("N: 12", "N: 4")
        self.assertIn("inconclusive", cooking.judge(small)[0])
        open_ = small.replace("Verdict: kept", "Verdict: inconclusive\nNeeds: 9 more events")
        self.assertEqual(cooking.judge(open_), [])
        self.assertIn("Needs", cooking.judge(small.replace("Verdict: kept", "Verdict: inconclusive"))[0])

    def test_COOK_7_a_kept_interval_must_sit_below_zero_and_beat_the_minimum_effect(self):
        self.assertIn("interval", cooking.judge(KEPT.replace("-22 .. -8", "-22 .. 3"))[0])
        self.assertIn("minimum effect", cooking.judge(KEPT.replace("Minimum effect: 6", "Minimum effect: 30"))[0])

    def test_COOK_8_held_out_must_agree_to_keep_and_a_none_is_inconclusive(self):
        self.assertIn("held-out", cooking.judge(KEPT.replace("keynote agrees", "keynote disagrees"))[0])
        self.assertIn("held-out", cooking.judge(KEPT.replace("keynote agrees", "none: no second campus"))[0])

    def test_COOK_9_a_breach_reverts_at_any_sample_size(self):
        breached = KEPT.replace("N: 12", "N: 3").replace("Breach: none", "Breach: 44 of 114 clean sessions fired").replace("Verdict: kept", "Verdict: reverted")
        self.assertEqual(cooking.judge(breached.replace("Goliath burn: 33 -> 18", "Goliath burn: 33 -> 40")), [])


if __name__ == "__main__":
    unittest.main()
