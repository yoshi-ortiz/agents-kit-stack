"""heal_land: land a staged fix through versiongate: a valid branch name, then one commit per channel suffix.

  python3 heal_land.py <type> <slug> "<why>"      run in the repo that holds the staged fix; prints each commit

Replaces hand-written landing scripts, which failed against versiongate twice on 2026-12-17 (branch name, mixed suffixes)."""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import versiongate  # noqa: E402

ORDER = ("dev.performance", "dev.skill", "dev.runbook", "dev.docs", "dev.vendor")  # code first, words after


def git(repo, *args):
    r = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"git {' '.join(args[:2])} failed: {(r.stdout + r.stderr).strip()}")  # say why, never a bare traceback
    return r.stdout.strip()


def channel(path):
    allowed = versiongate.classify_path(path) & set(versiongate.CHANNELS)
    return next((c for c in ORDER if c in allowed), None)


def land(repo, kind, slug, why):
    """Commit the staged files grouped by suffix; return the new commit ids. A file with no channel stops the landing, nothing is committed."""
    staged = [f for f in git(repo, "diff", "--cached", "--name-only").splitlines() if f]
    groups = {}
    for f in staged:
        groups.setdefault(channel(f), []).append(f)
    if None in groups:
        raise SystemExit(f"no channel for {groups[None]}: add it to versiongate.classify_path or split the change")
    if versiongate.check_branch(git(repo, "branch", "--show-current")):
        git(repo, "branch", "-m", f"{kind}/{slug}")
    git(repo, "reset", "-q")
    made = []
    for ch in sorted(groups, key=ORDER.index):
        git(repo, "add", "--", *groups[ch])
        git(repo, "commit", "-qm", f"{kind}: {why} [{ch}]")
        made.append(git(repo, "rev-parse", "HEAD"))
    return made


if __name__ == "__main__":
    print("\n".join(land(".", *sys.argv[1:4])))
