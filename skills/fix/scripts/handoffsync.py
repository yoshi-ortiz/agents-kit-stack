"""handoffsync: at session close, list this session's branch, worktree path and commits not in `dev`. Audit only: it lists, never deletes or merges.

  python3 handoffsync.py < stop-event.json   Stop hook: upserts one line per branch in .harness/handoff-branches.md
`.harness/handoff.md` links that file, so a session that starts on another subscription finds the work that is not in dev yet.
"""
import json
import subprocess
import sys
from pathlib import Path

FILE = ".harness/handoff-branches.md"
HEAD = "# Branches not yet in dev\n\nOne line per branch, rewritten at each session close. Listed only; nothing here is merged or deleted.\n\n"


def git(root, *a):
    r = subprocess.run(["git", "-C", str(root), *a], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def line(root):
    top, branch = git(root, "rev-parse", "--show-toplevel"), git(root, "rev-parse", "--abbrev-ref", "HEAD")
    if not top or not branch:
        return None
    n = git(root, "rev-list", "--count", f"dev..{branch}")
    return f"- {branch} · {Path(top).resolve()} · {n if n and n.isdigit() else '?'} commits not in dev"


def update(root):
    new = line(root)
    if not new:
        return
    p = Path(git(root, "rev-parse", "--show-toplevel")) / FILE
    key = new.split(" · ")[0] + " ·"
    old = [l for l in (p.read_text().splitlines() if p.is_file() else []) if l.startswith("- ") and not l.startswith(key)]
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(HEAD + "\n".join(old + [new]) + "\n")


def main(stdin=sys.stdin, out=sys.stdout):
    try:
        update(json.load(stdin).get("cwd") or ".")
    except Exception:
        pass
    return 0  # audit: never blocks


if __name__ == "__main__":
    sys.exit(main())
