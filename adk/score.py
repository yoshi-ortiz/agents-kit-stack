"""score: what one accepted result costs him, counted in his real chats: the messages he writes and the dollars at API prices for each result he calls a win, and the words of the usual answer he reads.

  python3 adk/score.py [project] [days]     by week and project, the whole weeks of the last 28 days; project is part of a folder's name

Accepted is his own grade, alone on the first line of a message: win, epic win, eureka. "cool", "ok" and "aight" let the work go on: he called counting them "AN OVERSTATEMENT" (03f681ed, 2026-12-26)."""
import json
import re
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from facepalm import local, spent  # noqa: E402
from flow import WON  # noqa: E402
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


def main(project="", days="28"):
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
