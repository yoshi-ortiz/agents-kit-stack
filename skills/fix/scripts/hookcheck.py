"""hookcheck: a SessionStart hook that tells the session, in its first line, how many gates are live in its own folder.

Gates are registered per checkout (`register_hooks.py` writes `.claude/settings.json`), so a session in a worktree built from an old
base runs none of them and nothing says so. This line is the always-on signal; it never blocks.
Register it once in ~/.claude/settings.json under SessionStart, with the path ~/.agents/skills/fix/scripts/hookcheck.py."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import register_hooks as rh  # noqa: E402


def status(root):
    total = len(rh.HOOKS)
    live = total - len(rh.missing(rh.read(root)))
    line = f"gates live here: {live} of {total} ({root})"
    if live < total:
        line += f". The rest are not running in this folder: python3 ~/.agents/skills/fix/scripts/register_hooks.py --write (from this folder's checkout)"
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
