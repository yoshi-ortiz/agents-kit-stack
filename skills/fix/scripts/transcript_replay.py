"""transcript_replay: run the stateless gates over every real tool call in the session transcripts and count, per gate, the calls
it would have blocked before its commit date, after it, and on the held-out sessions (30%, chosen by a hash of the session id).

  python3 transcript_replay.py [--root ~/.claude/projects] [--json]

Before = the mistake the gate names, already happening when it was written. After = it still happens once the gate exists
(the gate is only a promise until a hook registers it, so any after-count is a mistake that returned). Stdlib only.
"""
import glob
import io
import json
import os
import subprocess
import sys
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import askgate  # noqa: E402
import babysitgate  # noqa: E402
import railgate  # noqa: E402

BRIEF_TOOLS = ("mcp__ccd_turn__wrap_up", "AskUserQuestion")  # the tools that put a question to the owner


def blocked_message(call):
    return bool(babysitgate.verdict(call))


def blocked_brief(call):
    return railgate.brief({"tool_name": call["tool_name"], "tool_input": call["tool_input"], "cwd": "."}, err=io.StringIO()) == 2


# gate -> (the tools it watches, the function that says "blocked")
GATES = {
    "babysitgate": (("SendMessage", "mcp__ccd_session_mgmt__send_message", "mcp__claude-code-remote__send_message"), blocked_message),
    "railgate.brief": (BRIEF_TOOLS, blocked_brief),
}


def gate_date(name):
    """The day the gate file first landed in git (UTC date string); an empty string when git does not know it."""
    path = f"{name.split('.')[0].split(' ')[0]}.py"  # relative to this folder, where git runs
    out = subprocess.run(["git", "log", "--diff-filter=A", "--format=%cI", "-1", "--", path], cwd=HERE, capture_output=True, text=True).stdout.strip()
    return out[:10]


def held_out(session):
    return zlib.crc32(session.encode()) % 10 < 3


def calls(root):
    """(session, day, tool_name, tool_input) for each tool call in each transcript; one session id appears once even when forked."""
    seen = set()
    for f in sorted(glob.glob(os.path.join(root, "**", "*.jsonl"), recursive=True)):
        sid = Path(f).stem
        for line in open(f, errors="ignore"):
            try:
                row = json.loads(line)
            except ValueError:
                continue
            content = (row.get("message") or {}).get("content")
            for c in content if isinstance(content, list) else []:
                if isinstance(c, dict) and c.get("type") == "tool_use" and c.get("id") not in seen:
                    seen.add(c.get("id"))
                    yield sid, str(row.get("timestamp", ""))[:10], c.get("name", ""), c.get("input") or {}


def asks(root):
    """askgate's own measure: replies that end on a question. Counted per transcript day, since the gate reads the reply, not a tool call."""
    out = []
    for f in sorted(glob.glob(os.path.join(root, "**", "*.jsonl"), recursive=True)):
        day = ""
        for line in open(f, errors="ignore"):
            try:
                day = str(json.loads(line).get("timestamp", ""))[:10] or day
            except ValueError:
                pass
        try:
            n, total = askgate.counts(f)
        except OSError:
            continue
        out.append((Path(f).stem, day, n, total))
    return out


def report(root):
    table = {g: {"date": gate_date(g), "seen": 0, "before": 0, "after": 0, "held_out": 0, "held_out_seen": 0} for g in GATES}
    for sid, day, name, tool_input in calls(root):
        for g, (tools, blocked) in GATES.items():
            if name not in tools:
                continue
            t = table[g]
            t["seen"] += 1
            t["held_out_seen"] += held_out(sid)
            try:
                hit = blocked({"tool_name": name, "tool_input": tool_input})
            except Exception:
                continue
            if hit:
                t["held_out"] += held_out(sid)
                t["before" if day and day < t["date"] else "after"] += 1
    ask = {"date": gate_date("askgate"), "seen": 0, "before": 0, "after": 0, "held_out": 0, "held_out_seen": 0}
    for sid, day, n, total in asks(root):
        ask["seen"] += total
        ask["held_out_seen"] += total * held_out(sid)
        ask["before" if day and day < ask["date"] else "after"] += n
        ask["held_out"] += n * held_out(sid)
    table["askgate (reply ends asking)"] = ask
    return table


if __name__ == "__main__":
    root = next((a for a in sys.argv[1:] if not a.startswith("-")), os.path.expanduser("~/.claude/projects"))
    t = report(root)
    if "--json" in sys.argv:
        print(json.dumps(t, indent=2))
    else:
        print(f"{'gate':30} {'since':10} {'seen':>6} {'before':>7} {'after':>6}  held-out hits/seen")
        for g, v in t.items():
            print(f"{g:30} {v['date']:10} {v['seen']:6} {v['before']:7} {v['after']:6}  {v['held_out']}/{v['held_out_seen']}")
