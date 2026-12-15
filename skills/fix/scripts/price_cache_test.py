import hashlib
import json
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import price_cache as pc  # noqa: E402


class PriceCacheTests(unittest.TestCase):
    def test_PRICE_1_fresh_cache_returns_verified_quote_with_receipt(self):
        with tempfile.TemporaryDirectory() as d:
            cache_dir = Path(d)
            now = datetime(2026, 12, 14, 16, 0, 0, tzinfo=timezone.utc)
            prices = {
                "gemini-3.1-pro": {
                    "input_per_1m_usd": 2.0,
                    "output_per_1m_usd": 10.0,
                    "cache_read_per_1m_usd": 0.5,
                    "context_window": 1_048_576,
                }
            }
            raw_bytes = json.dumps(prices).encode("utf-8")
            (cache_dir / "prices.json").write_bytes(raw_bytes)
            (cache_dir / "meta.json").write_text(json.dumps({
                "source_url": "https://openrouter.ai/api/v1/models",
                "fetched_at": now.isoformat().replace("+00:00", "Z"),
                "ttl_seconds": 86_400,
                "etag": '"v1"',
                "last_modified": None,
                "sha256": hashlib.sha256(raw_bytes).hexdigest(),
            }))

            quote = pc.quote_cost(
                "gemini-3.1-pro",
                tokens_in=1_000_000,
                tokens_out=500_000,
                cache_dir=cache_dir,
                now=now + timedelta(hours=1),
            )
            self.assertEqual(quote.status, "verified")
            self.assertAlmostEqual(quote.total_usd, 7.0)
            self.assertEqual(quote.receipt["source_url"], "https://openrouter.ai/api/v1/models")
            self.assertEqual(quote.receipt["sha256"], hashlib.sha256(raw_bytes).hexdigest())

    def test_PRICE_9_cli_quote_prints_the_total_and_a_receipt_the_gate_accepts(self):
        import io
        from contextlib import redirect_stdout
        with tempfile.TemporaryDirectory() as d:
            now = datetime(2026, 12, 14, 16, 0, 0, tzinfo=timezone.utc)
            raw = json.dumps({"m": {"input_per_1m_usd": 2.0, "output_per_1m_usd": 10.0, "cache_read_per_1m_usd": None, "context_window": 1}}).encode()
            (Path(d) / "prices.json").write_bytes(raw)
            (Path(d) / "meta.json").write_text(json.dumps({"fetched_at": now.isoformat().replace("+00:00", "Z"), "sha256": hashlib.sha256(raw).hexdigest()}))
            out = io.StringIO()
            with redirect_stdout(out):
                code = pc.main(["quote", "m", "1000000", "500000", "--cache", d], now=now)
            self.assertEqual(code, 0)
            self.assertIn("total_usd=7.0", out.getvalue())
            self.assertIn("price_quote:sha256=" + hashlib.sha256(raw).hexdigest()[:12], out.getvalue())
            out2 = io.StringIO()
            with redirect_stdout(out2):
                code2 = pc.main(["quote", "nope", "1", "1", "--cache", d], now=now)
            self.assertEqual(code2, 1)
            self.assertIn("unverified", out2.getvalue())

    def test_PRICE_2_expired_cache_revalidates_304_200_and_fails_closed_offline(self):
        with tempfile.TemporaryDirectory() as d:
            cache_dir = Path(d)
            old_ts = datetime(2026, 12, 10, 0, 0, 0, tzinfo=timezone.utc)
            now = old_ts + timedelta(days=2)
            v1 = {"gpt-6.2-sol": {"input_per_1m_usd": 3.0, "output_per_1m_usd": 15.0, "context_window": 500_000}}
            v1_bytes = json.dumps(v1).encode("utf-8")
            (cache_dir / "prices.json").write_bytes(v1_bytes)
            (cache_dir / "meta.json").write_text(json.dumps({
                "source_url": "https://openrouter.ai/api/v1/models",
                "fetched_at": old_ts.isoformat().replace("+00:00", "Z"),
                "ttl_seconds": 86_400,
                "etag": '"etag-1"',
                "last_modified": None,
                "sha256": hashlib.sha256(v1_bytes).hexdigest(),
            }))

            # 1) Offline -> fails closed (stale_offline, total_usd=None)
            def offline(_url, _headers):
                raise ConnectionError("offline")

            q_off = pc.quote_cost("gpt-6.2-sol", 1_000_000, 0, cache_dir=cache_dir, now=now, fetcher=offline)
            self.assertEqual(q_off.status, "stale_offline")
            self.assertIsNone(q_off.total_usd)

            # 2) 304 Not Modified -> bumps fetched_at and verifies
            seen_headers = {}

            def not_modified(_url, headers):
                seen_headers.update(headers)
                return 304, {"ETag": '"etag-1"'}, b""

            q_304 = pc.quote_cost("gpt-6.2-sol", 1_000_000, 0, cache_dir=cache_dir, now=now, fetcher=not_modified)
            self.assertEqual(seen_headers.get("If-None-Match"), '"etag-1"')
            self.assertEqual(q_304.status, "verified")
            self.assertAlmostEqual(q_304.total_usd, 3.0)

            # 3) Later expiry + 200 OK with updated price -> atomic swap returns new price
            v2 = {"gpt-6.2-sol": {"input_per_1m_usd": 1.5, "output_per_1m_usd": 8.0, "context_window": 500_000}}
            v2_bytes = json.dumps(v2).encode("utf-8")

            def updated(_url, _headers):
                return 200, {"ETag": '"etag-2"'}, v2_bytes

            q_200 = pc.quote_cost("gpt-6.2-sol", 1_000_000, 0, cache_dir=cache_dir, now=now + timedelta(days=2), fetcher=updated)
            self.assertEqual(q_200.status, "verified")
            self.assertAlmostEqual(q_200.total_usd, 1.5)
            self.assertEqual(q_200.receipt["sha256"], hashlib.sha256(v2_bytes).hexdigest())

    def test_PRICE_3_unknown_model_returns_unknown_model_and_none(self):
        with tempfile.TemporaryDirectory() as d:
            cache_dir = Path(d)
            now = datetime(2026, 12, 14, 16, 0, 0, tzinfo=timezone.utc)
            raw_bytes = json.dumps({}).encode("utf-8")
            (cache_dir / "prices.json").write_bytes(raw_bytes)
            (cache_dir / "meta.json").write_text(json.dumps({
                "source_url": "https://openrouter.ai/api/v1/models",
                "fetched_at": now.isoformat().replace("+00:00", "Z"),
                "ttl_seconds": 86_400,
                "sha256": hashlib.sha256(raw_bytes).hexdigest(),
            }))
            q = pc.quote_cost("nonexistent-model", 1000, 1000, cache_dir=cache_dir, now=now)
            self.assertEqual(q.status, "unknown_model")
            self.assertIsNone(q.total_usd)

    def test_PRICE_4_normalizes_openrouter_and_litellm_raw_feeds(self):
        with tempfile.TemporaryDirectory() as d:
            cache_dir = Path(d)
            now = datetime(2026, 12, 14, 16, 0, 0, tzinfo=timezone.utc)
            openrouter_raw = json.dumps({
                "data": [{
                    "id": "google/gemini-3.1-pro",
                    "context_length": 1_048_576,
                    "pricing": {"prompt": "0.000002", "completion": "0.000010", "input_cache_read": "0.0000005"},
                }]
            }).encode("utf-8")

            q_or = pc.quote_cost(
                "google/gemini-3.1-pro",
                1_000_000,
                500_000,
                cache_dir=cache_dir,
                now=now,
                fetcher=lambda _u, _h: (200, {"ETag": '"or-1"'}, openrouter_raw),
            )
            self.assertEqual(q_or.status, "verified")
            self.assertAlmostEqual(q_or.total_usd, 7.0)

            litellm_raw = json.dumps({
                "gpt-6.2-sol": {
                    "input_cost_per_token": 0.000003,
                    "output_cost_per_token": 0.000015,
                    "max_input_tokens": 500_000,
                }
            }).encode("utf-8")
            q_ll = pc.quote_cost(
                "gpt-6.2-sol",
                1_000_000,
                0,
                cache_dir=cache_dir,
                now=now + timedelta(days=2),
                fetcher=lambda _u, _h: (200, {"ETag": '"ll-1"'}, litellm_raw),
            )
            self.assertEqual(q_ll.status, "verified")
            self.assertAlmostEqual(q_ll.total_usd, 3.0)

    def test_PRICE_5_tank_aware_router_penalizes_top_at_85_and_blocks_at_89(self):
        candidates = [
            {"model_id": "gemini-4-neon", "tier": "top", "api_cost_usd": 2.0, "benchmark": 90.0},
            {"model_id": "gemini-4-carbon", "tier": "mid", "api_cost_usd": 1.0, "benchmark": 82.0},
            {"model_id": "gemini-3.8-flash", "tier": "small", "api_cost_usd": 0.3, "benchmark": 72.0},
        ]
        # Under 85% -> M_tank=1.0; small has lowest effective cost
        normal = pc.route_model(candidates, tank_pct=50.0)
        self.assertEqual(normal["status"], "ok")
        self.assertEqual(normal["selected"], "gemini-3.8-flash")

        # At 86% -> top gets M_tank = 1 / (1 - 0.86) = ~7.14x penalty
        alert = pc.route_model(candidates, tank_pct=86.0)
        self.assertEqual(alert["status"], "alert")
        self.assertGreater(alert["costs"]["gemini-4-neon"], normal["costs"]["gemini-4-neon"] * 6.0)

        # At >= 89% -> blocks new subscription dispatch
        blocked = pc.route_model(candidates, tank_pct=89.0)
        self.assertEqual(blocked["status"], "tank_blocked")
        self.assertIsNone(blocked["selected"])

    def test_PRICE_6_declared_subscriptions_gate_non_grounded_tank_readings(self):
        for key in ("google_ai_pro", "claude_pro", "codex_pro", "cursor_plus"):
            self.assertIn(key, pc.SUBSCRIPTIONS)
            self.assertTrue(pc.SUBSCRIPTIONS[key]["cli_probe"])

        candidates = [
            {"model_id": "claude-sonnet", "tier": "mid", "api_cost_usd": 1.0},
            {"model_id": "claude-haiku", "tier": "small", "api_cost_usd": 0.25},
        ]
        # Non-grounded (tank_pct=None) -> refuses to route and names the deterministic CLI probe
        ungrounded = pc.route_subscription("claude_pro", candidates, tank_pct=None)
        self.assertEqual(ungrounded["status"], "ungrounded")
        self.assertIsNone(ungrounded["selected"])
        self.assertIn("tankgate.py", ungrounded["cli_probe"])

        # Grounded (tank_pct=40.0) -> deterministic route
        grounded = pc.route_subscription("claude_pro", candidates, tank_pct=40.0)
        self.assertEqual(grounded["status"], "ok")
        self.assertEqual(grounded["selected"], "claude-haiku")
        self.assertEqual(grounded["plan"], "Claude Pro")


if __name__ == "__main__":
    unittest.main()
