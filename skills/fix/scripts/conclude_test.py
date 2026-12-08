"""CONCLUDE: a verdict is kept, reverted or inconclusive, the same on every run, and a small or noisy sample never keeps."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conclude  # noqa: E402

BIG = [-1000.0 - i for i in range(12)]


class Conclude(unittest.TestCase):
    def test_the_interval_is_seeded_and_holds_the_mean(self):
        a, b = conclude.interval(BIG), conclude.interval(BIG)
        self.assertEqual(a, b)
        self.assertTrue(a[1] <= a[0] <= a[2])

    def test_a_breach_reverts_at_any_n_and_a_small_sample_is_inconclusive(self):
        self.assertEqual(conclude.verdict([-5.0] * 3, "clean session fired", True)[0], "reverted")
        label, why = conclude.verdict([-5.0] * 3, "", True)
        self.assertEqual(label, "inconclusive")
        self.assertIn("7 more", why)

    def test_a_clear_gain_kept_only_with_the_held_out_campus(self):
        self.assertEqual(conclude.verdict(BIG, "", True)[0], "kept")
        self.assertEqual(conclude.verdict(BIG, "", False)[0], "inconclusive")

    def test_a_gain_inside_the_noise_is_inconclusive_and_a_loss_is_reverted(self):
        noisy = [-3000.0, 5000.0, -4000.0, 6000.0, -2000.0, 1000.0, -1000.0, 2000.0, -500.0, 700.0]
        self.assertEqual(conclude.verdict(noisy, "", True)[0], "inconclusive")
        self.assertEqual(conclude.verdict([100.0 + i for i in range(12)], "", True)[0], "reverted")

    def test_the_noise_floor_is_positive_for_a_spread_and_zero_for_a_constant(self):
        self.assertGreater(conclude.noise_floor([1.0, 9.0, 3.0, 20.0]), 0)
        self.assertEqual(conclude.noise_floor([4.0] * 6), 0)

    def test_every_committed_record_judges_clean_and_agrees_with_its_verdict(self):
        root = Path(__file__).resolve().parents[3]
        lines = []
        self.assertEqual(conclude.run(root, lines.append), 0, "\n".join(lines))


if __name__ == "__main__":
    unittest.main()
