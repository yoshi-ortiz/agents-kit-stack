"""fx_cache: exchange rates fetched on a schedule and cached, so a quote can keep its own currency.

At most three fetches a day, at the Mexico City market slots 08:30, 13:00 and 15:00. A cached rate is fresh while
no later slot has passed since it was fetched, so the first call of a day always refetches. Offline with a due
slot, the rate reads `unverified` and the amount is None; nothing is guessed. Stdlib only.
Source: https://api.frankfurter.dev/v2/rate/{base}/{quote} returns {date, base, quote, rate}.
"""
from __future__ import annotations

import hashlib
import json
import urllib.request
from dataclasses import dataclass
from datetime import datetime, time, timedelta, timezone
from pathlib import Path
from typing import Callable
from zoneinfo import ZoneInfo

TZ = ZoneInfo("America/Mexico_City")
SLOTS = (time(8, 30), time(13, 0), time(15, 0))
URL = "https://api.frankfurter.dev/v2/rate/{base}/{quote}"


@dataclass(frozen=True)
class Rate:
    status: str  # verified | unverified
    rate: float | None
    receipt: dict


@dataclass(frozen=True)
class Converted:
    amount: float | None
    currency: str
    receipt: dict


def _fetch(url: str) -> bytes:
    with urllib.request.urlopen(url, timeout=10) as resp:
        return resp.read()


def _last_slot(now: datetime) -> datetime:
    local = now.astimezone(TZ)
    due = [datetime.combine(local.date(), s, TZ) for s in SLOTS if datetime.combine(local.date(), s, TZ) <= local]
    return max(due) if due else datetime.combine(local.date() - timedelta(days=1), SLOTS[-1], TZ)


def get_rate(base: str, quote: str, *, cache_dir: Path, now: datetime | None = None, fetcher: Callable[[str], bytes] | None = None) -> Rate:
    now = now or datetime.now(timezone.utc)
    path = Path(cache_dir) / f"fx-{base.upper()}-{quote.upper()}.json"
    try:
        cached = json.loads(path.read_text(encoding="utf-8"))
        if datetime.fromisoformat(cached["fetched_at"]) >= _last_slot(now):
            return Rate("verified", float(cached["rate"]), cached)
    except (OSError, ValueError, KeyError):
        pass
    try:
        body = (fetcher or _fetch)(URL.format(base=base.lower(), quote=quote.lower()))
        rate = float(json.loads(body)["rate"])
    except (OSError, ValueError, KeyError, TypeError):
        return Rate("unverified", None, {})
    entry = {"base": base.upper(), "quote": quote.upper(), "rate": rate, "fetched_at": now.isoformat(), "sha256": hashlib.sha256(body).hexdigest(), "source_url": URL}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(entry), encoding="utf-8")
    return Rate("verified", rate, entry)


def convert(amount: float, base: str, quote: str, *, cache_dir: Path, now: datetime | None = None, fetcher: Callable[[str], bytes] | None = None) -> Converted:
    if base.upper() == quote.upper():
        return Converted(amount, base.upper(), {})
    got = get_rate(base, quote, cache_dir=cache_dir, now=now, fetcher=fetcher)
    if got.rate is None:
        return Converted(None, quote.upper(), {})
    return Converted(round(amount * got.rate, 6), quote.upper(), got.receipt)
