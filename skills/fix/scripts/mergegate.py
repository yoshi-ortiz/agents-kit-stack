"""mergegate: audit only. A `git merge` run in a turn where the owner's last words do not mention merging is logged; nothing is blocked.

  python3 mergegate.py < pretooluse-event.json   PreToolUse on Bash: appends {session, verdict, cmd, ts} to .harness/gates/mergegate/audit.jsonl
Facepalm b5d9410b: an agent ran an unrequested `git merge` into a branch while the owner had asked only to send a job; he interrupted it twice.
Verdicts: unrequested, requested (the owner's last message says merge), none (the command is not a merge). Stdlib, no model.
"""
import json
import re
import sys
import time
from pathlib import Path

MERGE = re.compile(r"(?:^|[;&|(]\s*|\s)git\s+(?:-C\s+\S+\s+|-c\s+\S+\s+)*merge(?=\s|$)(?!\s+--(?:abort|quit|continue)\b)")
WORD = re.compile(r"\b(merge[sd]?|merging|fusiona\w*|fusión)\b", re.I)
REMINDER = re.compile(r"<system-reminder>.*?</system-reminder>", re.S)


def last_owner(path):
    """The owner's last typed text with system reminders removed ('' when unreadable)."""
    last = ""
    try:
        lines = Path(path).read_text(errors="ignore").splitlines()
    except OSError:
        return ""
    for line in lines:
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if row.get("type") != "user" or row.get("isMeta") or row.get("isSidechain"):
            continue
        c = (row.get("message") or {}).get("content")
        text = c if isinstance(c, str) else " ".join(b.get("text", "") for b in c or [] if isinstance(b, dict) and b.get("type") == "text")
        text = REMINDER.sub("", text).strip()
        if text:
            last = text
    return last


def verdict(event):
    cmd = (event.get("tool_input") or {}).get("command", "") if event.get("tool_name") == "Bash" else ""
    if not MERGE.search(cmd):
        return "none", cmd[:120]
    return ("requested" if WORD.search(last_owner(event.get("transcript_path", ""))) else "unrequested"), cmd[:120]


def main(stdin=sys.stdin, out=sys.stdout):
    try:
        ev = json.load(stdin)
        v, cmd = verdict(ev)
        if v != "none":
            log = Path(ev.get("cwd") or ".") / ".harness/gates/mergegate/audit.jsonl"
            log.parent.mkdir(parents=True, exist_ok=True)
            with log.open("a") as f:
                f.write(json.dumps({"session": ev.get("session_id", ""), "verdict": v, "cmd": cmd, "ts": int(time.time())}) + "\n")
    except Exception:
        pass
    return 0  # audit: never blocks


if __name__ == "__main__":
    sys.exit(main())
