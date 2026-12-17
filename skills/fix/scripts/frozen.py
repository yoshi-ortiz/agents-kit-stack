"""frozen: list the sessions whose last act was the plan's quota wall, with the reset time and the last order they were given.

  python3 frozen.py [PROJECTS_DIR]     default ~/.claude/projects, last 36 hours

CLI and Desktop are different subscriptions with separate 5-hour limits, so a Desktop peer can be frozen while this one is not.
`ListAgents` says only "idle"; this reads the transcript tail, so a peer's silence is not taken for rest. Run it before reporting a peer idle."""
import glob
import json
import os
import re
import sys
import time

WALL = re.compile(r"You've hit your ([\w-]+) limit · resets ([^\n\"]+)")


def texts(row):
    c = (row.get("message") or {}).get("content")
    return [c] if isinstance(c, str) else [b.get("text", "") for b in c or [] if isinstance(b, dict) and b.get("type") == "text"]


def scan(root, hours=36):
    out = []
    for f in glob.glob(os.path.join(root, "**", "*.jsonl"), recursive=True):
        if time.time() - os.path.getmtime(f) > hours * 3600:
            continue
        last_text, last_order = "", ""
        for line in open(f, errors="ignore"):
            try:
                row = json.loads(line)
            except ValueError:
                continue
            for t in texts(row):
                if (row.get("message") or {}).get("role") == "user" and t.strip() and "<system-reminder>" not in t[:40]:
                    last_order = t.strip()
                if (row.get("message") or {}).get("role") == "assistant" and t.strip():
                    last_text = t
        m = WALL.search(last_text)
        if m:
            out.append({"session": os.path.basename(f)[:-6], "limit": m[1], "resets": m[2].strip(), "last_order": last_order[:160].replace("\n", " ")})
    return sorted(out, key=lambda r: r["session"])


if __name__ == "__main__":
    for r in scan(sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/.claude/projects")):
        print(f"{r['session'][:8]}  {r['limit']} limit, resets {r['resets']}  last order: {r['last_order']}")
