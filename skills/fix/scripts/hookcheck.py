"""hookcheck: a SessionStart hook that tells the session, in its first line, how many gates are live in its own folder.

Gates are registered per checkout (`register_hooks.py` writes `.claude/settings.json`), so a session in a worktree built from an old
base runs none of them and nothing says so. This line is the always-on signal; it never blocks.
Register it once in ~/.claude/settings.json under SessionStart, with the path ~/.agents/skills/fix/scripts/hookcheck.py."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import frozen  # noqa: E402
import register_hooks as rh  # noqa: E402


def behind(installed=None):
    """Commits `dev` has that the checkout behind ~/.agents/skills/fix lacks: the global hooks run that copy, whatever branch it sits on."""
    import subprocess
    repo = Path(installed or Path.home() / ".agents/skills/fix").resolve().parent.parent
    r = subprocess.run(["git", "-C", str(repo), "rev-list", "--count", "HEAD..dev"], capture_output=True, text=True)
    return int(r.stdout) if r.returncode == 0 and r.stdout.strip().isdigit() else 0


def where(root):
    """One line that keeps the subscription, the checkout and the base apart: Desktop and CLI have separate 5-hour limits."""
    import os
    import subprocess
    sub = {"claude-desktop": "Desktop", "cli": "CLI"}.get(os.environ.get("CLAUDE_CODE_ENTRYPOINT", ""), "unknown")
    git = lambda *a: subprocess.run(["git", "-C", str(root), *a], capture_output=True, text=True).stdout.strip()
    try:
        branch, head = git("rev-parse", "--abbrev-ref", "HEAD") or "?", git("rev-parse", "--short", "HEAD") or "?"
    except OSError:
        branch = head = "?"
    return f"subscription: {sub} (Desktop and CLI have separate 5-hour limits); branch {branch} @ {head}"


def room(path=None):
    """The subscription with the most room in `.harness/tanks.jsonl`: the latest line of each, lowest of its two windows wins."""
    import os
    try:
        p = Path(path or os.environ.get("TANK_LOG") or ".harness/tanks.jsonl")
        last = {}
        for l in p.read_text().splitlines():
            r = json.loads(l)
            last[r["subscription"]] = r
        best = min(last.values(), key=lambda r: max(r["five"], r["week"]))
        return f"most room: {best['subscription']} ({max(best['five'], best['week'])}% used" + (f", resets {best['resets']}" if best.get("resets") else "") + ")"
    except Exception:
        return "most room: unread (no .harness/tanks.jsonl reading yet)"


def status(root, projects=None, installed=None):
    total = len(rh.HOOKS)
    live = total - len(rh.missing(rh.read(root)))
    line = f"{where(root)}; {room(Path(root) / '.harness/tanks.jsonl')}; gates live here: {live} of {total} ({root})"
    if live < total:
        line += f". The rest are not running in this folder: python3 ~/.agents/skills/fix/scripts/register_hooks.py --write (from this folder's checkout)"
    if n := behind(installed):
        line += f"; the global gates run a checkout {n} commits behind dev: git -C <it> merge dev"
    try:
        stuck = frozen.scan(projects or Path.home() / ".claude" / "projects", fast=True)
    except OSError:
        stuck = []
    if stuck:  # a peer on the other subscription may be stopped at the quota wall, not resting
        line += "; frozen: " + ", ".join(f"{r['session'][:8]} (resets {r['resets']})" for r in stuck)
    return line


def main(stdin=sys.stdin, out=sys.stdout):
    try:
        root = json.load(stdin).get("cwd") or "."
        line = status(root)
    except Exception:
        return 0
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": line}}), file=out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
