"""worktree_env: a worktree holds tracked files only, so a tool that needs `.venv` or `node_modules` dies there. Find them, link them, list the dead worktrees.

  python3 worktree_env.py check MAIN WORKTREE [--only .venv,node_modules]   the gitignored environments of MAIN that WORKTREE lacks (exit 1 when any)
  python3 worktree_env.py link  MAIN WORKTREE   symlink each missing one to MAIN's; never replaces what the worktree has
  python3 worktree_env.py prunable MAIN         worktrees registered in MAIN whose directory is gone (`git worktree prune` clears them)
Read from the loklik-icraft campus (2026-12-09): both `.venv` folders exist only in the main checkout, so in the `dev` worktree every bridge and
measurement tool failed ("bridge runtime missing: .../dev/.../.venv/bin/python", "Start directory is not importable"); 14 of 43 registered worktrees
point at directories that are gone. Run a tool in a linked worktree with the worktree on PYTHONPATH: an editable install points at MAIN's code. Stdlib.
"""
import os
import subprocess
import sys
from pathlib import Path

ENV_NAMES = (".venv", "venv", "node_modules")


def git(root, *a):
    return subprocess.run(["git", "-C", str(root), *a], capture_output=True, text=True).stdout


def ignored(main, rel):
    """Ignored by a rule, or by the folder's own .gitignore (`*`), which `git check-ignore` does not report for the folder itself."""
    if subprocess.run(["git", "-C", str(main), "check-ignore", "-q", str(rel)]).returncode == 0:
        return True
    return git(main, "status", "--porcelain", "--ignored", "--", str(rel)).startswith("!!")


def envs(main, only=ENV_NAMES):
    """Relative paths of the ignored environment folders in the main checkout, outermost only; other worktrees nested in it are not its own."""
    found = []
    for name in only:
        for p in sorted(Path(main).rglob(name)):
            rel = p.relative_to(main)
            if ".git" in rel.parts or ".worktrees" in rel.parts or rel.parts[:2] == (".claude", "worktrees") or ".claude/worktrees" in str(rel) or not p.is_dir() or any(str(rel).startswith(f + os.sep) for f in found):
                continue
            if ignored(main, rel):
                found.append(str(rel))
    return found


def missing(main, worktree, only=ENV_NAMES):
    return [r for r in envs(main, only) if not (Path(worktree) / r).exists()]


def link(main, worktree, only=ENV_NAMES):
    done = []
    for r in missing(main, worktree, only):
        dest = Path(worktree) / r
        dest.parent.mkdir(parents=True, exist_ok=True)
        os.symlink((Path(main) / r).resolve(), dest)
        done.append(r)
    return done


def prunable(main):
    out, cur = [], None
    for line in git(main, "worktree", "list", "--porcelain").splitlines():
        if line.startswith("worktree "):
            cur = line[9:]
        elif line.startswith("prunable") and cur:
            out.append(cur)
    return out


def main(argv):
    only = tuple(argv[argv.index("--only") + 1].split(",")) if "--only" in argv else ENV_NAMES
    if "--only" in argv:
        i = argv.index("--only")
        argv = argv[:i] + argv[i + 2:]
    cmd = argv[0] if argv else ""
    if cmd == "check" and len(argv) == 3:
        gone = missing(argv[1], argv[2], only)
        for r in gone:
            print("missing:", r)
        print("worktree has every environment" if not gone else f"{len(gone)} environments missing: python3 worktree_env.py link {argv[1]} {argv[2]}")
        return 1 if gone else 0
    if cmd == "link" and len(argv) == 3:
        for r in link(argv[1], argv[2], only):
            print("linked:", r)
        return 0
    if cmd == "prunable" and len(argv) == 2:
        dead = prunable(argv[1])
        for p in dead:
            print("gone:", p)
        print(f"{len(dead)} registered worktrees have no directory: git -C {argv[1]} worktree prune")
        return 1 if dead else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
