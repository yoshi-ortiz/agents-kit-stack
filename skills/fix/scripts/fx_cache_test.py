import json
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fx_cache as fx  # noqa: E402

# Mexico City is UTC-6 all year since 2022, so 14:00Z is 08:00 local, 15:00Z is 09:00, 19:30Z is 13:30 and 22:00Z is 16:00.


def utc(day, hh, mm=0):
    return datetime(2026, 12, day, hh, mm, tzinfo=timezone.utc)


class Feed:
    def __init__(self, rate=18.5, fail=False):
        self.calls, self.rate, self.fail = 0, rate, fail

    def __call__(self, url):
        self.calls += 1
        if self.fail:
            raise OSError("offline")
        return json.dumps({"date": "2026-12-15", "base": "USD", "quote": "MXN", "rate": self.rate}).encode()


class FxCacheTests(unittest.TestCase):
    def test_FX_1_one_fetch_per_slot_and_a_new_fetch_after_the_next_slot(self):
        with tempfile.TemporaryDirectory() as d:
            feed = Feed()
            first = fx.get_rate("USD", "MXN", cache_dir=Path(d), now=utc(15, 14, 40), fetcher=feed)  # 08:40 local, slot 08:30 passed
            self.assertEqual((first.status, first.rate), ("verified", 18.5))
            fx.get_rate("USD", "MXN", cache_dir=Path(d), now=utc(15, 17, 0), fetcher=feed)  # 11:00 local, same slot
            self.assertEqual(feed.calls, 1)
            fx.get_rate("USD", "MXN", cache_dir=Path(d), now=utc(15, 19, 30), fetcher=feed)  # 13:30 local, slot 13:00 passed
            self.assertEqual(feed.calls, 2)
            fx.get_rate("USD", "MXN", cache_dir=Path(d), now=utc(15, 22, 0), fetcher=feed)  # 16:00 local, slot 15:00 passed
            self.assertEqual(feed.calls, 3)
            fx.get_rate("USD", "MXN", cache_dir=Path(d), now=utc(16, 1, 0), fetcher=feed)  # 19:00 local, still the 15:00 slot
            self.assertEqual(feed.calls, 3)

    def test_FX_2_before_the_first_slot_the_previous_close_still_counts(self):
        with tempfile.TemporaryDirectory() as d:
            feed = Feed()
            fx.get_rate("USD", "MXN", cache_dir=Path(d), now=utc(15, 22, 0), fetcher=feed)  # 16:00 local
            fx.get_rate("USD", "MXN", cache_dir=Path(d), now=utc(16, 13, 0), fetcher=feed)  # 07:00 local next day
            self.assertEqual(feed.calls, 1)

    def test_FX_3_offline_with_a_due_slot_reads_unverified_and_never_guesses(self):
        with tempfile.TemporaryDirectory() as d:
            fx.get_rate("USD", "MXN", cache_dir=Path(d), now=utc(15, 14, 40), fetcher=Feed())
            late = fx.get_rate("USD", "MXN", cache_dir=Path(d), now=utc(15, 19, 30), fetcher=Feed(fail=True))
            self.assertEqual((late.status, late.rate), ("unverified", None))
            nothing = fx.get_rate("USD", "MXN", cache_dir=Path(d) / "empty", now=utc(15, 19, 30), fetcher=Feed(fail=True))
            self.assertEqual((nothing.status, nothing.rate), ("unverified", None))

    def test_FX_4_convert_keeps_the_currency_and_carries_the_receipt(self):
        with tempfile.TemporaryDirectory() as d:
            got = fx.convert(2.0, "USD", "MXN", cache_dir=Path(d), now=utc(15, 14, 40), fetcher=Feed(rate=20.0))
            self.assertEqual((got.amount, got.currency), (40.0, "MXN"))
            self.assertEqual(len(got.receipt["sha256"]), 64)
            same = fx.convert(2.0, "USD", "USD", cache_dir=Path(d), now=utc(15, 14, 40), fetcher=Feed(fail=True))
            self.assertEqual((same.amount, same.currency), (2.0, "USD"))
            off = fx.convert(2.0, "USD", "MXN", cache_dir=Path(d) / "x", now=utc(15, 14, 40), fetcher=Feed(fail=True))
            self.assertIsNone(off.amount)


if __name__ == "__main__":
    unittest.main()
