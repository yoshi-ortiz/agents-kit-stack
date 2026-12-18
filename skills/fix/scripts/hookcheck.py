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


def status(root, projects=None, installed=None):
    total = len(rh.HOOKS)
    live = total - len(rh.missing(rh.read(root)))
    line = f"gates live here: {live} of {total} ({root})"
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
