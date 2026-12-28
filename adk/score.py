"""score: what one accepted result costs him, counted in his real chats: the messages he writes and the dollars at API prices for each result he calls a win, and the words of the usual answer he reads.

  python3 adk/score.py shift [UTC START]    the shift card: what each seat of each campus spent since then, the last 5 hours with no start
  python3 adk/score.py [project] [days]     by week and project, the whole weeks of the last 28 days; project is part of a folder's name

Accepted is his own grade, alone on the first line of a message: win, epic win, eureka. "cool", "ok" and "aight" let the work go on: he called counting them "AN OVERSTATEMENT" (03f681ed, 2026-12-26)."""
import contextlib
import json
import re
import statistics
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from facepalm import local, spent  # noqa: E402
from flow import WON  # noqa: E402
from rules import KITCHENS  # noqa: E402
from turn import steps, typed  # noqa: E402


def accepts(words):
    return re.sub(r"^\W+|\W+$", "", words.strip().split("\n")[0]).lower() in WON[1:]


def session(path):
    """(project, {his message: (when, accepted)}, {answer: (when, dollars, or None with no price; its words, as a tuple, when it ends a turn)}) of a chat and its goldfish, or None for a trial in a scratch folder."""
    if not path:
        return None
    lines = [line for p in [path, *path.with_suffix("").glob("subagents/**/*.jsonl")] for line in p.read_text(errors="ignore").split("\n") if line.endswith("}") and '"timestamp"' in line]
    rows = [r for line in lines if (r := json.loads(line)).get("timestamp")]
    home = next((r["cwd"] for r in rows if r.get("cwd")), "/tmp").split("/.claude/worktrees/")[0]
    if home.startswith(("/private/", "/tmp", "/var/")) or "clean-adk-proof" in home or "/rail/" in home:
        return None
    said = steps([r for r in rows if not r.get("isSidechain")])
    his = {(s.at, s.text[:80]): (s.at, accepts(typed(s.text))) for s in said if s.who == "him" and typed(s.text).strip() and not s.text.startswith("[Request interrupted")}
    read = {(s.at, s.text[:80]): (s.at, (len(s.text.split()),)) for s, after in zip(said, [*said[1:], None]) if his and s.who == "say" and (not after or after.who in ("him", "note"))}
    return Path(home).name, his, read | {r["message"].get("id") or r.get("uuid"): (r["timestamp"], spent([r])[1]) for r in rows if r.get("type") == "assistant" and (r.get("message") or {}).get("usage")}


def counted(since, until="9", project=""):
    """{(week, project): messages, accepted, usd, unpriced}. A fork carries a copy of its chat: each message and each answer counts once, in the oldest."""
    start, seen, table = datetime.fromisoformat(since).timestamp(), set(), {}
    with ProcessPoolExecutor(8) as pool:
        got = filter(None, pool.map(session, [p for p in Path.home().glob(".claude/projects/*/*.jsonl") if p.stat().st_mtime >= start]))
    for name, his, answers in sorted(got, key=lambda g: min((at for at, _ in g[1].values()), default="9")):
        for key, (at, value) in [*his.items(), *answers.items()]:
            if key in seen or not since <= at < until or project not in name:
                continue
            seen.add(key)
            day = datetime.fromisoformat(local(at))
            row = table.setdefault((f"{day - timedelta(days=day.weekday()):%Y-%m-%d}", name), Counter())
            row.update({"messages": 1, "accepted": value} if key in his else {"unpriced": 1} if value is None else {value: 1} if isinstance(value, tuple) else {"usd": value})
    return table


def buckets(rows, shifts=(), corrections=()):
    """Partition assistant turn tokens into 4 shift buckets: onb, code, prose, rework."""
    by_id = {}
    for i, r in enumerate(rows):
        if r.get("type") == "assistant" and (r.get("message") or {}).get("usage"):
            by_id[(r["message"].get("id") or i)] = r
    ordered = sorted(by_id.values(), key=lambda r: str(r.get("timestamp") or ""))
    promoted = min((str(s.get("ts") or "") for s in shifts if s.get("result") in ("red", "pass", "win", "epic win", "eureka")), default="")
    for r in ordered:
        for b in (r["message"].get("content") or []):
            if isinstance(b, dict) and b.get("type") == "tool_use" and b.get("name") == "Bash" and "flow.py" in str((b.get("input") or {}).get("command") or "") and " name " in str((b.get("input") or {}).get("command") or ""):
                ts = str(r.get("timestamp") or "")
                promoted = min(promoted, ts) if promoted else ts
    rework_ids = set()
    for c in corrections:
        sent = str(c.get("sent") or "")
        prev = [r for r in ordered if str(r.get("timestamp") or "") < sent]
        if prev:
            rework_ids.add(id(prev[-1]))
    out = {"onb": 0, "code": 0, "prose": 0, "rework": 0}
    for r in ordered:
        tok = spent([r])[0]
        ts = str(r.get("timestamp") or "")
        blocks = r["message"].get("content") or []
        is_code = any(isinstance(b, dict) and b.get("type") == "tool_use" and (b.get("name") in ("Edit", "Write", "MultiEdit", "NotebookEdit") or b.get("name") == "Bash") for b in blocks)
        key = "rework" if id(r) in rework_ids else "onb" if promoted and ts <= promoted else "code" if is_code else "prose"
        out[key] += tok
    return out


def median_lambda(corrections):
    """Median rework tokens per facepalm family."""
    by_fam = {}
    for c in corrections:
        fam, tok = c.get("family"), c.get("tokens")
        if fam and fam != "none" and isinstance(tok, (int, float)) and tok > 0:
            by_fam.setdefault(fam, []).append(tok)
    return {fam: float(statistics.median(vals)) for fam, vals in by_fam.items()}


def shift_metrics(b, tank_onb_pct=0.0, verified_delta=0, confirmed=False, facepalms=0, lam=0.0):
    """Shift metrics: T_work, R_code, and ROI_10."""
    t_work = max(0.0, 95.0 - float(tank_onb_pct))
    code_denom = b["code"] + b["prose"] + b["rework"]
    r_code = b["code"] / code_denom if code_denom > 0 else 0.0
    roi_denom = sum(b.values()) + float(lam) * int(facepalms)
    roi_10 = (float(verified_delta) if confirmed else 0.0) / roi_denom if roi_denom > 0 else 0.0
    return {"T_work": t_work, "R_code": r_code, "ROI_10": roi_10}


def seat(home, title):
    """The seat of the line of command that a chat holds, by its name and its folder."""
    if "/.claude/worktrees/" in home:
        return "goldfish"
    return "babysitter" if "babysitter" in title.lower() else "adk cooker" if Path(home).name in KITCHENS else "campus lead"


def shift(since, chats=None, until="9"):
    """[(usd, tokens, login, campus, seat, what)], dearest first: each chat and each helper it called, by the work it was called for."""
    start, found = datetime.fromisoformat(since[:19] + "+00:00").timestamp(), []
    claude_chats = [p for p in chats if p.name != "transcript.jsonl"] if chats is not None else [p for p in Path.home().glob(".claude/projects/*/*.jsonl") if p.stat().st_mtime >= start]
    seen = set()  # a fork carries a copy of its chat: each answer counts once, in the oldest
    for path in sorted(claude_chats, key=lambda p: getattr(p.stat(), "st_birthtime", 0)):
        home = title = ""
        login = "cli"  # the app and the command line are signed in to two subscriptions of his
        for file in [path, *sorted(path.with_suffix("").glob("subagents/**/*.jsonl"))]:
            rows = []
            for line in file.read_text(errors="ignore").split("\n"):
                with contextlib.suppress(ValueError):
                    r = json.loads(line)
                    if file == path:
                        home, title = home or r.get("cwd") or "", r.get("customTitle") or r.get("aiTitle") or title
                    if file == path and r.get("entrypoint") == "claude-desktop":
                        login = "desktop"
                    if since[:19] <= str(r.get("timestamp") or "") < until:
                        rows.append(r)
            ids = {(r.get("message") or {}).get("id") for r in rows if r.get("type") == "assistant"} - {None}
            tokens, usd = spent([r for r in rows if r.get("type") != "assistant" or (r.get("message") or {}).get("id") not in seen])
            seen |= ids
            if not tokens or home.startswith(("/private/", "/tmp", "/var/")):
                continue
            what, meta = title or path.stem[:8], file.with_suffix(".meta.json")
            if file != path:
                what = json.loads(meta.read_text()).get("description", "") if meta.exists() else ""
            found.append((usd, tokens, login, Path(home.split("/.claude/worktrees/")[0]).name, seat(home, title) if file == path else "helper", what))
    agy_chats = [p for p in chats if p.name == "transcript.jsonl"] if chats is not None else [p for p in Path.home().glob(".gemini/antigravity/brain/*/.system_generated/logs/transcript.jsonl") if p.stat().st_mtime >= start]
    for path in agy_chats:
        try:
            lines = path.read_text(errors="ignore").split("\n")
        except OSError:
            continue
        tokens, campuses, what = 0, Counter(), ""
        for line in lines:
            with contextlib.suppress(ValueError):
                r = json.loads(line)
                if r.get("type") == "USER_INPUT" and (row_txt := str(r.get("content") or "")):
                    if not what:  # the first request that says something: "/ponytail full" names a tool, not the work
                        m = re.search(r"<USER_REQUEST>\s*(.*?)\s*</USER_REQUEST>", row_txt, re.S)
                        said = re.sub(r"(?<!\S)/[\w:-]+(?!\S)", "", m[1] if m else row_txt).split()
                        what = " ".join(said)[:60] if len(said) > 1 else ""
                if r.get("type") == "PLANNER_RESPONSE":
                    campuses.update(re.findall(r"/Development/(?:gear/)?(?!gear\b)(\w[\w.-]*)", json.dumps(r.get("tool_calls") or [])))
                    if str(r.get("created_at") or "") >= since[:19]:
                        tokens += int(r.get("input_tokens") or 0) + int(r.get("cache_read_tokens") or 0) + int(r.get("output_tokens") or 0)
        campus = max(campuses, key=lambda c: (campuses[c], c not in KITCHENS), default="antigravity")  # where it worked most; a tie goes to the app
        if tokens:
            found.append((None, tokens, "antigravity", campus, "adk cooker" if campus in KITCHENS else "campus lead", what))
    return sorted(found, key=lambda r: (-(r[0] or 0), -r[1]))


def daily(now=None):
    """[{campus, login, today, ahead}], dearest first: the dollars each project spent since his midnight, and with the usual spend of the last 7 days for the hours left. Two logins are never added."""
    now = now or datetime.now().astimezone()
    dawn = now.replace(hour=0, minute=0, second=0, microsecond=0)
    left = 1 - (now - dawn).total_seconds() / 86400

    def usd(since):
        spent_ = Counter()
        for dollars, _, login, campus, *_ in shift(since.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")):
            spent_[campus, login] += dollars or 0
        return spent_
    today, week = usd(dawn), usd(dawn - timedelta(days=7))
    found = [{"campus": campus, "login": login, "today": round(today[campus, login], 2), "ahead": round(today[campus, login] + (dollars - today[campus, login]) / 7 * left, 2)} for (campus, login), dollars in week.items()]
    return sorted((d for d in found if d["ahead"] >= 1), key=lambda d: (-d["today"], -d["ahead"], d["campus"]))


def card(since=""):
    since = since or f"{datetime.now(timezone.utc) - timedelta(hours=5):%Y-%m-%dT%H:%M:%S}"
    print(f"shift since {since} UTC, at API prices; each login is its own subscription and its own tank")
    rows = shift(since)
    for login in dict.fromkeys(r[2] for r in rows):
        mine = [r for r in rows if r[2] == login]
        whole, seats = sum(r[0] or 0 for r in mine), Counter()
        for usd, _, _, campus, who, _ in mine:
            seats[campus, who] += usd or 0
        print(f"{'Antigravity' if login == 'antigravity' else f'Claude {login}'}: ${whole:.2f}")
        for (campus, who), usd in seats.most_common():
            print(f"  {usd / (whole or 1):>4.0%} {usd:>6.2f} usd  {campus[:24]:25}{who}")
        print("  dearest pieces of work")
        for usd, tokens, _, campus, who, what in mine[:8]:
            print(f"  {'no price' if usd is None else f'{usd:.2f} usd':>9} {tokens:>11,}  {campus[:18]:19}{who:12}{what[:60]}")


def main(project="", days=""):
    if project == "shift":
        return card(days)
    days = days or "28"
    first = datetime.now() - timedelta(days=float(days))
    table = counted(f"{first - timedelta(days=first.weekday()):%Y-%m-%d}", project=project)
    for week in sorted({week for week, _ in table}, reverse=True):
        rows = {name: row for (at, name), row in table.items() if at == week}
        print(f"\nweek of {week}")
        for name, row in [("all", sum(rows.values(), Counter())), *sorted(rows.items(), key=lambda r: -r[1]["usd"])]:
            words = sorted(n for key, times in row.items() if isinstance(key, tuple) for n in key * times) or [0]
            n, each = row["accepted"], f"{row['messages'] / row['accepted']:.0f} messages and ${row['usd'] / row['accepted']:.0f} each" if row["accepted"] else ""
            print(f"  {name[:24]:25}{row['messages']:>5} messages {row['usd']:>6.0f} usd {words[len(words) // 2]:>4} words an answer {n:>3} accepted  {each}" + (f"  ({row['unpriced']} answers with no price left out)" if row["unpriced"] else ""))


if __name__ == "__main__":
    main(*sys.argv[1:])
