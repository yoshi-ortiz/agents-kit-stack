"""handoffgate: audit only. A reply that shares no word with the handoff's one `Goliath:` line is logged; nothing is ever blocked.

  python3 handoffgate.py < stop-event.json   Stop hook: appends {session, verdict, ts} to .harness/gates/handoffgate/audit.jsonl
The goal lives once, in `.harness/handoff.md` as `Goliath: YYYY-MM-DD text`; `.harness/resume.md` links it and never restates it.
Verdicts: pass (a 5+ letter word in common), mismatch, missing (no Goliath line). Stdlib, no model.
"""
import json
import re
import sys
import time
from pathlib import Path

LINE = re.compile(r"(?m)^Goliath: (\d{4}-\d\d-\d\d) (.+)$")
STOP = {"which", "their", "there", "about", "would", "should", "could", "these", "those", "first", "after", "before", "where", "while"}


def goliath(root):
    p = Path(root) / ".harness/handoff.md"
    m = LINE.search(p.read_text()) if p.is_file() else None
    return (m.group(1), m.group(2).strip()) if m else None


def words(text):
    return {w for w in re.findall(r"[a-z0-9]{5,}", text.lower()) if w not in STOP}


def verdict(goal, reply):
    if not goal:
        return "missing", "no `Goliath: DATE text` line in .harness/handoff.md"
    common = words(goal[1]) & words(reply)
    return ("pass", ",".join(sorted(common))) if common else ("mismatch", f"reply shares no word with the goal of {goal[0]}")


def main(stdin=sys.stdin, out=sys.stdout):
    try:
        ev = json.load(stdin)
        root = ev.get("cwd") or "."
        v, why = verdict(goliath(root), ev.get("last_assistant_message", ""))
        log = Path(root) / ".harness/gates/handoffgate/audit.jsonl"
        log.parent.mkdir(parents=True, exist_ok=True)
        with log.open("a") as f:
            f.write(json.dumps({"session": ev.get("session_id", ""), "verdict": v, "why": why, "ts": int(time.time())}) + "\n")
    except Exception:
        pass
    return 0  # audit: never blocks


if __name__ == "__main__":
    sys.exit(main())
