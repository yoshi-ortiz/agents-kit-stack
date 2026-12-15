"""price_cache: dynamic conditional-HTTP pricing cache and attested cost quotes.

Prevents hallucinated drafted quotes: prices are revalidated via ETag/If-Modified-Since,
stale offline caches return total_usd=None (never guessed), and every verified quote
carries a sha256 + fetched_at receipt. Stdlib only.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import urllib.error
import urllib.request
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Literal

QuoteStatus = Literal["verified", "stale_offline", "unknown_model"]
DEFAULT_SOURCE_URL = "https://openrouter.ai/api/v1/models"
DEFAULT_TTL_SECONDS = 86_400


@dataclass(frozen=True)
class CacheMeta:
    source_url: str
    fetched_at: str
    ttl_seconds: int
    etag: str | None
    last_modified: str | None
    sha256: str


@dataclass(frozen=True)
class PriceEntry:
    model_id: str
    input_per_1m_usd: float
    output_per_1m_usd: float
    cache_read_per_1m_usd: float | None
    context_window: int
    meta: CacheMeta


@dataclass(frozen=True)
class PriceQuote:
    status: QuoteStatus
    model_id: str
    total_usd: float | None
    receipt: dict[str, str]


def _parse_iso(ts: str) -> datetime:
    dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
    return dt if dt.tzinfo is not None else dt.replace(tzinfo=timezone.utc)


def _iso(dt: datetime) -> str:
    aware = dt if dt.tzinfo is not None else dt.replace(tzinfo=timezone.utc)
    return aware.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def _atomic_write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(f"{path.suffix}.{os.getpid()}.tmp")
    tmp.write_bytes(data)
    tmp.replace(path)


def _header(headers: dict[str, str], name: str) -> str | None:
    target = name.lower()
    for k, v in headers.items():
        if k.lower() == target:
            return v
    return None


def _nonneg_float(val: object) -> float | None:
    if val is None or val == "" or isinstance(val, bool):
        return None
    try:
        num = float(val)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return None
    return num if math.isfinite(num) and num >= 0 else None


def _default_fetcher(url: str, headers: dict[str, str]) -> tuple[int, dict[str, str], bytes]:
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status, dict(resp.headers), resp.read()
    except urllib.error.HTTPError as err:
        if err.code == 304:
            return 304, dict(err.headers or {}), b""
        raise


def _load_cache(cache_dir: Path) -> tuple[dict, CacheMeta | None]:
    prices_path = cache_dir / "prices.json"
    meta_path = cache_dir / "meta.json"
    if not prices_path.is_file() or not meta_path.is_file():
        return {}, None
    try:
        prices = json.loads(prices_path.read_text(encoding="utf-8"))
        raw_meta = json.loads(meta_path.read_text(encoding="utf-8"))
        meta = CacheMeta(
            source_url=raw_meta.get("source_url", DEFAULT_SOURCE_URL),
            fetched_at=raw_meta["fetched_at"],
            ttl_seconds=int(raw_meta.get("ttl_seconds", DEFAULT_TTL_SECONDS)),
            etag=raw_meta.get("etag"),
            last_modified=raw_meta.get("last_modified"),
            sha256=raw_meta.get("sha256", ""),
        )
    except (OSError, ValueError, KeyError, TypeError):
        return {}, None
    return prices if isinstance(prices, dict) else {}, meta


def _save_meta(cache_dir: Path, meta: CacheMeta) -> None:
    payload = json.dumps({
        "source_url": meta.source_url,
        "fetched_at": meta.fetched_at,
        "ttl_seconds": meta.ttl_seconds,
        "etag": meta.etag,
        "last_modified": meta.last_modified,
        "sha256": meta.sha256,
    }, indent=2).encode("utf-8")
    _atomic_write(cache_dir / "meta.json", payload)


def normalize_feed(raw_bytes: bytes) -> dict[str, dict]:
    """Normalize OpenRouter, LiteLLM, or pre-normalized JSON into {model_id: {input_per_1m_usd, ...}}."""
    raw = json.loads(raw_bytes.decode("utf-8"))
    if isinstance(raw, dict) and isinstance(raw.get("data"), list):
        out: dict[str, dict] = {}
        for item in raw["data"]:
            if not isinstance(item, dict):
                continue
            mid = item.get("id")
            p = item.get("pricing") or {}
            if not mid or not isinstance(p, dict):
                continue
            pin, pout = _nonneg_float(p.get("prompt")), _nonneg_float(p.get("completion"))
            if pin is None or pout is None:
                continue
            cr = _nonneg_float(p.get("input_cache_read"))
            out[mid] = {
                "input_per_1m_usd": pin * 1_000_000,
                "output_per_1m_usd": pout * 1_000_000,
                "cache_read_per_1m_usd": cr * 1_000_000 if cr is not None else None,
                "context_window": int(item.get("context_length") or 0),
            }
        return out
    if isinstance(raw, dict):
        out = {}
        for mid, row in raw.items():
            if not isinstance(row, dict):
                continue
            pin_1m = _nonneg_float(row.get("input_per_1m_usd"))
            pout_1m = _nonneg_float(row.get("output_per_1m_usd"))
            if pin_1m is not None and pout_1m is not None:
                out[mid] = {
                    "input_per_1m_usd": pin_1m,
                    "output_per_1m_usd": pout_1m,
                    "cache_read_per_1m_usd": _nonneg_float(row.get("cache_read_per_1m_usd")),
                    "context_window": int(row.get("context_window") or 0),
                }
                continue
            pin = _nonneg_float(row.get("input_cost_per_token"))
            pout = _nonneg_float(row.get("output_cost_per_token"))
            if pin is not None and pout is not None:
                cr = _nonneg_float(row.get("cache_read_input_token_cost"))
                out[mid] = {
                    "input_per_1m_usd": pin * 1_000_000,
                    "output_per_1m_usd": pout * 1_000_000,
                    "cache_read_per_1m_usd": cr * 1_000_000 if cr is not None else None,
                    "context_window": int(row.get("max_input_tokens") or row.get("max_tokens") or 0),
                }
        return out
    return {}


def _refresh_cache(
    cache_dir: Path,
    prices: dict,
    meta: CacheMeta | None,
    *,
    now: datetime,
    ttl_seconds: int,
    fetcher: Callable[[str, dict[str, str]], tuple[int, dict[str, str], bytes]],
) -> tuple[dict, CacheMeta | None]:
    url = meta.source_url if meta else DEFAULT_SOURCE_URL
    headers: dict[str, str] = {}
    if meta and meta.etag:
        headers["If-None-Match"] = meta.etag
    if meta and meta.last_modified:
        headers["If-Modified-Since"] = meta.last_modified
    try:
        status, resp_headers, body = fetcher(url, headers)
    except Exception:
        return prices, None

    if status == 304 and meta is not None:
        bumped = CacheMeta(
            source_url=meta.source_url,
            fetched_at=_iso(now),
            ttl_seconds=ttl_seconds,
            etag=_header(resp_headers, "ETag") or meta.etag,
            last_modified=_header(resp_headers, "Last-Modified") or meta.last_modified,
            sha256=meta.sha256,
        )
        _save_meta(cache_dir, bumped)
        return prices, bumped

    if status == 200 and body:
        try:
            normalized = normalize_feed(body)
        except (ValueError, UnicodeDecodeError):
            return prices, None
        if not normalized:
            return prices, None
        _atomic_write(cache_dir / "prices.json", json.dumps(normalized).encode("utf-8"))
        new_meta = CacheMeta(
            source_url=url,
            fetched_at=_iso(now),
            ttl_seconds=ttl_seconds,
            etag=_header(resp_headers, "ETag"),
            last_modified=_header(resp_headers, "Last-Modified"),
            sha256=hashlib.sha256(body).hexdigest(),
        )
        _save_meta(cache_dir, new_meta)
        return normalized, new_meta

    return prices, None


def resolve_price(
    model_id: str,
    *,
    cache_dir: Path,
    ttl_seconds: int = DEFAULT_TTL_SECONDS,
    allow_refresh: bool = True,
    now: datetime | None = None,
    fetcher: Callable[[str, dict[str, str]], tuple[int, dict[str, str], bytes]] | None = None,
) -> tuple[Literal["verified", "stale_offline", "unknown_model"], PriceEntry | None]:
    """Return ('verified', PriceEntry) only if cache is fresh or revalidated; fail closed otherwise."""
    cur_now = now or datetime.now(timezone.utc)
    if cur_now.tzinfo is None:
        cur_now = cur_now.replace(tzinfo=timezone.utc)
    prices, meta = _load_cache(cache_dir)
    effective_ttl = min(ttl_seconds, meta.ttl_seconds) if meta is not None else ttl_seconds
    expired = meta is None or (cur_now - _parse_iso(meta.fetched_at)).total_seconds() > effective_ttl

    if expired:
        if not allow_refresh:
            return "stale_offline", None
        prices, meta = _refresh_cache(
            cache_dir,
            prices,
            meta,
            now=cur_now,
            ttl_seconds=ttl_seconds,
            fetcher=fetcher or _default_fetcher,
        )
        if meta is None:
            return "stale_offline", None

    row = prices.get(model_id)
    if not row:
        return "unknown_model", None

    return "verified", PriceEntry(
        model_id=model_id,
        input_per_1m_usd=float(row["input_per_1m_usd"]),
        output_per_1m_usd=float(row["output_per_1m_usd"]),
        cache_read_per_1m_usd=float(row["cache_read_per_1m_usd"]) if row.get("cache_read_per_1m_usd") is not None else None,
        context_window=int(row.get("context_window", 0)),
        meta=meta,
    )


def quote_cost(
    model_id: str,
    tokens_in: int,
    tokens_out: int,
    cache_read_tokens: int = 0,
    *,
    cache_dir: Path,
    ttl_seconds: int = DEFAULT_TTL_SECONDS,
    allow_refresh: bool = True,
    now: datetime | None = None,
    fetcher: Callable[[str, dict[str, str]], tuple[int, dict[str, str], bytes]] | None = None,
) -> PriceQuote:
    """Compute an attested USD quote, returning total_usd=None when stale offline or unknown."""
    if tokens_in < 0 or tokens_out < 0 or cache_read_tokens < 0:
        raise ValueError("Token counts must be non-negative")
    status, entry = resolve_price(
        model_id,
        cache_dir=cache_dir,
        ttl_seconds=ttl_seconds,
        allow_refresh=allow_refresh,
        now=now,
        fetcher=fetcher,
    )
    if status != "verified" or entry is None:
        return PriceQuote(status=status, model_id=model_id, total_usd=None, receipt={})

    billable_in = max(0, tokens_in - cache_read_tokens)
    cache_rate = entry.cache_read_per_1m_usd if entry.cache_read_per_1m_usd is not None else entry.input_per_1m_usd
    total = (
        (billable_in / 1_000_000) * entry.input_per_1m_usd
        + (cache_read_tokens / 1_000_000) * cache_rate
        + (tokens_out / 1_000_000) * entry.output_per_1m_usd
    )
    return PriceQuote(
        status="verified",
        model_id=model_id,
        total_usd=round(total, 8),
        receipt={
            "source_url": entry.meta.source_url,
            "fetched_at": entry.meta.fetched_at,
            "sha256": entry.meta.sha256,
            "formula": f"({billable_in}/1e6)*{entry.input_per_1m_usd}+({cache_read_tokens}/1e6)*{cache_rate}+({tokens_out}/1e6)*{entry.output_per_1m_usd}",
        },
    )


_TIER_BURN_WEIGHT = {"small": 0.2, "mid": 1.0, "top": 4.0}

SUBSCRIPTIONS: dict[str, dict[str, str]] = {
    "google_ai_pro": {
        "plan": "Google AI Pro",
        "quota_windows": "5h_rolling+weekly",
        "certainty": "declared_plan_live_pct_requires_cli",
        "cli_probe": "python3 skills/kit/bigbang/tokens.py",
    },
    "claude_pro": {
        "plan": "Claude Pro",
        "quota_windows": "5h_rolling+weekly",
        "certainty": "declared_plan_live_pct_requires_cli",
        "cli_probe": "python3 skills/fix/scripts/tankgate.py status",
    },
    "codex_pro": {
        "plan": "Codex Pro",
        "quota_windows": "weekly_only_no_5h",
        "certainty": "declared_plan_live_pct_requires_cli",
        "cli_probe": "codex debug models",
    },
    "cursor_plus": {
        "plan": "Cursor Plus",
        "quota_windows": "monthly_pool",
        "certainty": "declared_plan_live_pct_requires_cli",
        "cli_probe": "cursor --version",
    },
}


def route_subscription(subscription_key: str, candidates: list[dict], *, tank_pct: float | None) -> dict:
    """Gate non-grounded tank readings; route deterministically only when tank_pct is measured."""
    sub = SUBSCRIPTIONS.get(subscription_key)
    if sub is None:
        return {"status": "unknown_subscription", "selected": None, "costs": {}}
    if tank_pct is None:
        return {
            "status": "ungrounded",
            "plan": sub["plan"],
            "selected": None,
            "costs": {},
            "cli_probe": sub["cli_probe"],
            "reason": f"Non-grounded tank reading for {sub['plan']}; run `{sub['cli_probe']}` first.",
        }
    out = route_model(candidates, tank_pct=tank_pct)
    out["plan"] = sub["plan"]
    out["cli_probe"] = sub["cli_probe"]
    return out


def route_model(candidates: list[dict], *, tank_pct: float) -> dict:
    """Rank candidate models by subscription burn weight and tankgate.py (85/89/95) pressure."""
    if not math.isfinite(tank_pct) or tank_pct < 0 or tank_pct >= 89.0:
        return {"status": "tank_blocked", "selected": None, "costs": {}}
    top_penalty = (1.0 / max(0.01, 1.0 - tank_pct / 100.0)) if tank_pct >= 85.0 else 1.0
    costs = {}
    for c in candidates:
        tier = str(c.get("tier", "mid")).lower()
        w_sub = _TIER_BURN_WEIGHT.get(tier, 1.0)
        m_tank = top_penalty if tier == "top" else 1.0
        costs[c["model_id"]] = round(float(c["api_cost_usd"]) * w_sub * m_tank, 6)
    selected = min(costs, key=costs.get) if costs else None
    return {"status": "alert" if tank_pct >= 85.0 else "ok", "selected": selected, "costs": costs}


def main(argv: list[str], now: datetime | None = None) -> int:
    """`price_cache.py quote <model> <tokens_in> <tokens_out> [--cache DIR]`: print the total and the receipt the price gate accepts."""
    if len(argv) < 4 or argv[0] != "quote":
        print(__doc__)
        return 2
    cache = Path(argv[argv.index("--cache") + 1]) if "--cache" in argv else Path(".bigbang/price-cache")
    cache.mkdir(parents=True, exist_ok=True)
    quote = quote_cost(argv[1], int(argv[2]), int(argv[3]), cache_dir=cache, now=now)
    if quote.total_usd is None:
        print(f"unverified: {quote.status} for {argv[1]}")
        return 1
    print(f"total_usd={quote.total_usd} price_quote:sha256={quote.receipt['sha256'][:12]}")
    return 0


if __name__ == "__main__":
    import sys

    sys.exit(main(sys.argv[1:]))
