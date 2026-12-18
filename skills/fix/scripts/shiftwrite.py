"""shiftwrite: audit only. At a Stop it appends or updates this session's `Shift` line in .harness/handoff.md; it never blocks.

  python3 shiftwrite.py < stop-event.json
Line: `Shift <id8>: Goliath: <handoff Goliath text> | Next: <reply's Next:> | Check: <reply's Check:>`.
No Goliath line, or no `Next:` in the reply: `Shift <id8>: missing`. Nothing is invented. Other sessions' lines are never touched. Always returns 0."""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import handoffgate  # noqa: E402


def field(reply, name):
    m = re.search(rf"(?im)^[\s>*_-]*{name}\W*:\s*\**\s*(.+?)\s*$", reply or "")
    return m[1].replace("|", "/").strip(" *_`") if m else ""


def line_for(sid8, goal, reply):
    nxt, chk = field(reply, "Next"), field(reply, "Check")
    if not goal or not nxt:
        return f"Shift {sid8}: missing"
    return f"Shift {sid8}: Goliath: {goal[1]} | Next: {nxt} | Check: {chk or 'missing'}"


def main(stdin=sys.stdin):
    try:
        ev = json.load(stdin)
        root, sid8 = ev.get("cwd") or ".", (ev.get("session_id") or "")[:8]
        p = Path(root) / ".harness/handoff.md"
        if sid8 and sid8 not in ("new", "probe") and p.is_file():  # probes fire every Stop hook on the real checkout
            new = line_for(sid8, handoffgate.goliath(root), ev.get("last_assistant_message", ""))
            lines = p.read_text().splitlines()
            own = [i for i, l in enumerate(lines) if l.startswith(f"Shift {sid8}:")]
            if own:
                lines[own[0]] = new
                lines = [l for i, l in enumerate(lines) if i not in own[1:]]
            else:
                lines.append(new)
            p.write_text("\n".join(lines) + "\n")
    except Exception:
        pass
    return 0  # audit: never blocks


if __name__ == "__main__":
    sys.exit(main())
