"""spend: the pits ledger, `.harness/pits.jsonl`, and the campus `[budget]` it is held to.

fix pits records one row per measured session. `bigbang brief` prints the `spend:` line from it, and the bigbang
burndown probe fails a campus over its `[budget]` before the next dispatch. Numbers come from measured transcripts,
never an estimate.
"""
import json
import re
import time
import os
from datetime import datetime
from pathlib import Path

LEDGER = ".harness/pits.jsonl"


DIR = ".harness/pits"  # one file per session, one for the tank: no two writers share a file


def record(root, row):
    """A session row goes in that session's own file; a reading with no session goes in the tank's."""
    name = re.sub(r"[^\w.-]", "-", str(row.get("session") or "tank"))[:80]
    path = Path(root) / DIR / f"{name}.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a") as stream:
        stream.write(json.dumps({**row, "seq": time.time_ns()}, sort_keys=True) + "\n")  # seq orders writers who share a second


def rows(root):
    """Every ledger row from every writer, oldest first: the old single file, then each own file."""
    out = []
    for path in [Path(root) / LEDGER, *sorted((Path(root) / DIR).glob("*.jsonl"))]:
        if path.is_file():
            for text in path.read_text().splitlines():
                try:
                    row = json.loads(text)
                except ValueError:
                    continue
                if isinstance(row, dict):
                    out.append(row)
    return sorted(out, key=lambda r: (str(r.get("ts") or ""), r.get("seq", 0)))


def sessions(root):
    """{session: its latest row}: a replayed transcript replaces its earlier measurement."""
    return {row["session"]: row for row in rows(root) if row.get("session")}


def previous(root, key, **where):
    """`key` from the latest ledger row matching `where` (before this run appends), or None."""
    for row in reversed(rows(root)):
        if key in row and all(row.get(k) == v for k, v in where.items()):
            return row[key]
    return None


def line(root, live):
    latest = sessions(root)
    if not latest:
        return "spend: unmeasured · fix: run fix pits on each role's transcript; never estimate tokens"
    total = sum(int(r.get("input", 0)) for r in latest.values())
    out = sum(int(r.get("output", 0)) for r in latest.values())
    per = f" · {total // live:,} input per live ticket" if live else " · no live ticket yet"
    starts = sorted(int(r["startup"]) for r in latest.values() if int(r.get("startup") or 0) > 0)
    startup = (f" · startup {starts[len(starts) // 2]:,}/call, {100 * sum(starts[len(starts) // 2] * int(r.get('calls', 0))
               for r in latest.values()) // total if total else 0}% of input" if starts else "")
    return f"spend: {len(latest)} session(s) measured · input {total:,} · output {out:,}{per}{startup} (from {LEDGER})"


def record_tank(root, plan, five, week, five_resets=None, week_resets=None, extra=False):
    """One plan-usage reading (percent of the 5-hour and weekly limits), as `get_usage` reports it."""
    record(root, {"kind": "tank", "ts": datetime.now().astimezone().isoformat(timespec="seconds"), "plan": plan,
                  "five": int(five), "week": int(week), "five_resets": five_resets, "week_resets": week_resets,
                  "extra": bool(extra)})


def tanks(root):
    return [row for row in rows(root) if row.get("kind") == "tank"]


TANK_FRESH_MINUTES = 60


def tank_line(root, now=None, budget=None):
    """The subscription tank: percent of the plan's limits, never tokens. The plan is a hard stop without extra usage."""
    rows, now = tanks(root), now or datetime.now().astimezone()
    if not rows:
        return ("tank: unmeasured · fix: read get_usage and run python3 scripts/pits.py --tank plan=<plan> 5h=<pct> "
                "week=<pct>; never estimate the plan")
    last = rows[-1]
    window = [r for r in rows if r.get("week_resets") == last.get("week_resets")]
    move = int(last["week"]) - int(window[0]["week"])
    logged = _ts(last.get("ts"))
    age = int((now - logged).total_seconds() // 60) if logged else None
    when = f" · logged {age} min ago" + (" · stale: re-read get_usage" if age and age > TANK_FRESH_MINUTES else "") \
        if age is not None else ""
    hard = "extra usage on" if last.get("extra") else "no extra usage, the limit is a hard stop"
    careful = tank_careful(last, budget)
    mode = f" · DRIVE CAREFULLY past {careful}: finish the open ticket, hand off, no new CTO window" if careful else ""
    return (f"tank: {last.get('plan')} · 5h {last['five']}% · week {last['week']}% ({move:+d} since the first log "
            f"this weekly window) · {hard}{when}{mode}")


def _ts(text):
    try:
        return datetime.fromisoformat(str(text).replace("Z", "+00:00"))
    except ValueError:
        return None


def last_new_live(history, tickets):
    """Timestamp of the last newly live ticket; restoring an earlier live state gets no extra budget."""
    rise, seen = None, None
    for row in history:
        states = row.get("states", {})
        live = {ticket for ticket in tickets if states.get(ticket) == "live"}
        if seen is None:
            seen = live
        elif live - seen:
            rise = row.get("ts")
            seen.update(live)
    return rise


PROJECTS = Path.home() / ".claude/projects"
CODEX = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))


def count(usage, key):
    value = usage.get(key, 0)
    if type(value) is not int or value < 0:
        raise ValueError(f"{key} must be a nonnegative integer")
    return value


def codex_usage(rows, seen):
    """Measured usage by source row, preferring response records over cumulative counters."""
    session = next((r.get("payload", {}).get("id") for r in rows if r.get("type") == "session_meta"), None)
    records = any(r.get("type") == "token_usage_record" for r in rows)
    if records and not session:
        raise ValueError("Codex response usage needs session_meta.id to exclude other threads")
    prior = None
    keys = "input_tokens", "output_tokens"
    for number, row in enumerate(rows):
        payload = row.get("payload") or {}
        if row.get("type") == "token_usage_record" and payload.get("thread_id") == session:
            response = payload.get("response_id")
            if not response:
                raise ValueError("Codex usage record has no response_id")
            if response in seen:
                yield number, None
                continue
            usage = payload.get("usage") or {}
            if not all(key in usage for key in keys):
                raise ValueError("Codex response record has no measured usage")
            seen.add(response)
            yield number, tuple(count(usage, key) for key in keys)
        elif not records and row.get("type") == "event_msg" and payload.get("type") == "token_count":
            info = payload.get("info") or {}
            if not (usage := info.get("total_token_usage")):
                continue
            current = tuple(count(usage, key) for key in keys)
            if prior is None:
                if not (last := info.get("last_token_usage")):
                    raise ValueError("Codex opening cumulative balance needs last_token_usage; "
                                     "cannot distinguish resumed history from new usage")
                prior = tuple(n - count(last, key) for n, key in zip(current, keys))
                if min(prior) < 0:
                    raise ValueError("Codex last usage exceeds cumulative usage")
            delta = tuple(n - previous for n, previous in zip(current, prior))
            if min(delta) < 0:
                raise ValueError("Codex cumulative usage decreased; split the transcript by session")
            prior = current
            if any(delta):
                yield number, delta


def codex_input(root, since):
    root, seen, total = Path(root).resolve(), set(), 0
    for directory in (CODEX / "sessions", CODEX / "archived_sessions"):
        for path in directory.rglob("rollout-*.jsonl"):
            if since and path.stat().st_mtime < since.timestamp():
                continue
            with path.open(errors="ignore") as stream:
                try:
                    header = json.loads(stream.readline())
                except ValueError:
                    continue
                cwd = (header.get("payload") or {}).get("cwd") if isinstance(header, dict) else None
                if not cwd or not Path(cwd).resolve().is_relative_to(root):
                    continue
                rows = [header] + [json.loads(line) for line in stream if line.endswith("\n") and line.strip()]
            for number, usage in codex_usage(rows, seen):
                when = _ts(rows[number].get("timestamp"))
                if usage is not None and (since is None or (when and when > since)):
                    total += usage[0]
    return total


def transcript_input(root, since, projects=None):
    """Input tokens of every Claude call this campus's sessions made after `since` (a datetime), read from the
    transcripts themselves, so the gate needs no pits replay. Worktree sessions share the campus's folder prefix."""
    import glob
    import re
    projects = projects or PROJECTS
    prefix = re.sub(r"[^A-Za-z0-9]", "-", str(Path(root).resolve()))
    total, cutoff = 0, since.timestamp() if since else 0
    seen = set()
    for path in glob.glob(f"{glob.escape(str(projects))}/{glob.escape(prefix)}*/**/*.jsonl", recursive=True):
        if os.path.getmtime(path) < cutoff:
            continue
        with open(path, errors="ignore") as stream:
            for text in stream:
                if '"usage"' not in text:
                    continue
                try:
                    row = json.loads(text)
                except ValueError:
                    continue
                message = row.get("message") or {}
                usage, when = message.get("usage"), _ts(row.get("timestamp", ""))
                if row.get("type") != "assistant" or not usage or message.get("id") in seen or not when:
                    continue
                if message.get("id"):
                    seen.add(message["id"])
                if since is None or when > since:
                    total += sum(int(usage.get(k) or 0) for k in
                                 ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
    return total


def tank_careful(row, budget):
    """The limits (`[budget] careful_five_hour`, `careful_week`, percent of the plan) the latest reading has reached."""
    names = {"five": ("careful_five_hour", "5-hour"), "week": ("careful_week", "weekly")}
    hit = [f"{label} {(budget or {})[key]}%" for k, (key, label) in names.items()
           if (budget or {}).get(key) and int(row[k]) >= budget[key]]
    return " and ".join(hit)


def dispatch_tank(root, budget, now=None):
    """(problem, fix) when a new CTO or goldfish window may not start: the plan has no fresh reading, or it is at a
    `careful_*` percent. Work already running finishes, commits and hands off; only new windows are refused."""
    if not (budget or {}).get("careful_five_hour") and not (budget or {}).get("careful_week"):
        return None
    rows, now = tanks(root), now or datetime.now().astimezone()
    logged = _ts(rows[-1].get("ts")) if rows else None
    how = "read get_usage, then run python3 ~/.agents/skills/fix/scripts/pits.py --tank plan=<plan> 5h=<pct> week=<pct>"
    if not logged or (now - logged).total_seconds() > TANK_FRESH_MINUTES * 60:
        return ("the plan tank has no reading from the last hour", how)
    hit = tank_careful(rows[-1], budget)
    if hit:
        return (f"the plan is past its careful line ({hit}): no new CTO or goldfish window",
                "finish and commit the open ticket, save the handoff, and brief the reset time; start the next window after the reset")
    return None


def tank_fails(root, budget, now=None):
    """A freeze only when the plan is empty: a reading at 100% of a limit. Past `careful_*` the shot drives carefully."""
    rows = tanks(root)
    names = {"five": "5-hour", "week": "weekly"}
    return [(f"plan tank {names[k]} limit is at {rows[-1][k]}%, the plan has stopped",
             "pause dispatch with the cached handoff; resume after the limit resets")
            for k in names if rows and int(rows[-1][k]) >= 100]


def flat_spent(root, flat, rise_ts):
    """Input tokens spent since the live count last rose: the one measure of flat burndown, 0 with no `flat_stop`."""
    since = _ts(rise_ts) if rise_ts else None
    return transcript_input(root, since) + codex_input(root, since) if flat else 0


def cache_rise(root, fresh_days=None):
    """(timestamp of the last newly live ticket, whether a usable burndown cache exists), from `.harness/burndown.jsonl`
    alone. With `fresh_days`, a cache whose last row is older than that is unusable: the live count was not re-read, so
    the rise is unknown and a gate must not judge flat from it."""
    try:
        rows = [json.loads(t) for t in (Path(root) / ".harness/burndown.jsonl").read_text().splitlines() if t.strip()]
    except (OSError, ValueError):
        return None, False
    if fresh_days is not None:
        last = _ts(rows[-1].get("ts", "")) if rows else None
        if not last or (datetime.now(last.tzinfo) - last).total_seconds() > fresh_days * 86400:
            return None, False
    tickets = {t for r in rows for t in r.get("states", {})}
    return (last_new_live(rows, tickets) or (rows[0].get("ts") if rows else None)), bool(rows)


def budget_fails(root, budget, live, rise_ts):
    """[(problem, fix)] for a `[budget]` table: `per_live_ticket` and `flat_stop` are input tokens."""
    if not budget:
        return []
    latest, fails = sessions(root), []
    total = sum(int(r.get("input", 0)) for r in latest.values())
    cap = budget.get("per_live_ticket")
    if cap and total > cap * max(live, 1):
        fails.append((f"spend {total:,} input for {live} live ticket(s), over [budget] per_live_ticket {cap:,}",
                      "stop dispatching; the CEO reports the burndown and the largest pits cost to the owner"))
    fails += tank_fails(root, budget)
    flat = budget.get("flat_stop")
    try:
        spent = flat_spent(root, flat, rise_ts)
    except (OSError, ValueError) as error:
        fails.append((f"flat budget usage is unreadable: {error}", "repair usage evidence before dispatch"))
        return fails
    if flat and spent > flat:
        fails.append((f"burndown flat: {spent:,} input spent since the live count last rose, over [budget] "
                      f"flat_stop {flat:,}", "pause with the cached handoff; resume with verified progress or an explicit recovery allowance"))
    return fails
