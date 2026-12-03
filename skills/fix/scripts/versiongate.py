"""versiongate: mechanical gate against agentic versioning slop (branches, commits, tags, and stranded worktrees).

 Modes:
  --pre-commit         verify active branch follows trunk-based naming (`main`, `slop*`, or `<type>/<kebab-slug>`)
  --commit-msg <file>  verify commit message uses Conventional Commits and contains no WIP or vague slop
  --tag <name>         verify tag is monotonic `vMAJOR.MINOR.PATCH` above existing `v*` tags or `dev.<channel>`
  --audit              verify repository has no rogue branches and no stranded temporary/detached worktrees
"""
from pathlib import Path
import re
import subprocess
import sys

TYPES = ("feat", "fix", "refactor", "test", "docs", "chore", "perf", "ci", "revert", "archive")
BRANCH_RE = re.compile(rf"^(main|dev|slop|(?:{'|'.join(TYPES)})/[a-z0-9][a-z0-9._-]*)$")
SUBJECT_RE = re.compile(rf"^(?:{'|'.join(TYPES)})(?:\([a-z0-9._/-]+\))?:\s+(.+)$")
SLOP_SUBJECT = re.compile(r"\b(wip|fixup!|squash!|todo|temp|tmp)\b|^(misc|update|updates|fix|fixes|stuff|changes)$", re.I)
SEMVER_RE = re.compile(r"^v(\d+)\.(\d+)\.(\d+)$")
CHANNEL_TAG_RE = re.compile(r"^dev\.[a-z0-9][a-z0-9._-]*$")


def git_out(root, *args):
    run = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
    return run.stdout.strip() if run.returncode == 0 else ""


def check_branch(branch):
    """Return error string if `branch` is agentic branch slop, else None."""
    name = (branch or "").strip()
    if not name or name == "HEAD":
        return "detached HEAD commit refused; switch to `main` or a short-lived `<type>/<slug>` branch"
    if not BRANCH_RE.match(name):
        return (f"branch `{name}` violates trunk-based naming; use `main`, `dev`, `slop`, or "
                f"`<{'|'.join(TYPES[:6])}>/<kebab-slug>`")
    return None


def check_commit_msg(text):
    """Return list of problems in a git commit message."""
    lines = [l for l in (text or "").splitlines() if not l.startswith("#")]
    while lines and not lines[0].strip():
        lines.pop(0)
    if not lines:
        return ["empty commit message"]
    subject = lines[0].strip()
    problems = []
    m = SUBJECT_RE.match(subject)
    if not m:
        problems.append(
            f'commit subject "{subject[:70]}" must use Conventional Commits: `<type>[(<scope>)]: <why>` '
            f"with type in ({', '.join(TYPES)})"
        )
        return problems
    summary = m.group(1).strip()
    if len(summary) < 10:
        problems.append(f'commit summary "{summary}" is too vague (< 10 chars); state why the change exists')
    if summary.endswith("."):
        problems.append("commit subject must not end with a period")
    if len(subject) > 100:
        problems.append(f"commit subject is {len(subject)} chars (max 100)")
    if SLOP_SUBJECT.search(subject) or SLOP_SUBJECT.search(summary):
        problems.append(f'commit subject "{subject[:70]}" contains WIP or vague agentic slop')
    return problems


def parse_semver(tag):
    m = SEMVER_RE.match((tag or "").strip())
    return (int(m.group(1)), int(m.group(2)), int(m.group(3))) if m else None


def check_tag(tag, existing_tags=()):
    """Verify `tag` is monotonic semver above `existing_tags` or an explicit `dev.<channel>` tag."""
    name = (tag or "").strip()
    if CHANNEL_TAG_RE.match(name):
        return None
    ver = parse_semver(name)
    if ver is None:
        return f"tag `{name}` must be `vMAJOR.MINOR.PATCH` or `dev.<channel>` (such as `dev.behavioral`)"
    prior = [v for t in existing_tags if (v := parse_semver(t)) is not None]
    if prior and ver <= max(prior):
        top = max(prior)
        return f"tag `{name}` regresses or duplicates highest release `v{top[0]}.{top[1]}.{top[2]}`"
    return None


def audit_repo(root="."):
    """Audit branches and worktrees in `root` for unarchived slop branches or stranded worktrees."""
    root = Path(root).resolve()
    problems = []
    branches = [b.strip() for b in git_out(root, "for-each-ref", "--format=%(refname:short)", "refs/heads/").splitlines() if b.strip()]
    for b in branches:
        err = check_branch(b)
        if err:
            problems.append(f"rogue local branch `{b}`: archive to `slop` and delete ({err})")
    blocks = git_out(root, "worktree", "list", "--porcelain").split("\n\n")
    for block in blocks[1:]:  # skip primary checkout
        lines = dict(l.split(" ", 1) if " " in l else (l, "") for l in block.splitlines() if l.strip())
        wt_path = lines.get("worktree", "")
        if "/.agents/pinned/" in wt_path or wt_path.endswith("/.bigbang/wt"):
            continue  # kit dev-sync and bigbang gate sanctioned worktrees
        if "prunable" in lines:
            problems.append(f"prunable worktree `{wt_path}`: run `git worktree prune`")
        elif "detached" in lines or wt_path.startswith(("/tmp/", "/private/tmp/")):
            problems.append(f"stranded worktree `{wt_path}`: archive its branch and run `git worktree remove`")
    return problems


def main(argv, out=print):
    if argv[:1] == ["--pre-commit"]:
        branch = git_out(".", "symbolic-ref", "--quiet", "--short", "HEAD")
        err = check_branch(branch)
        if err:
            out(f"FAIL: versiongate: {err}")
            return 1
        return 0
    if argv[:1] == ["--commit-msg"] and len(argv) == 2:
        problems = check_commit_msg(Path(argv[1]).read_text())
        for p in problems:
            out(f"FAIL: versiongate: {p}")
        return int(bool(problems))
    if argv[:1] == ["--tag"] and len(argv) == 2:
        existing = git_out(".", "tag", "--list").splitlines()
        err = check_tag(argv[1], existing)
        if err:
            out(f"FAIL: versiongate: {err}")
            return 1
        return 0
    if argv[:1] == ["--audit"]:
        problems = audit_repo(".")
        for p in problems:
            out(f"FAIL: versiongate: {p}")
        if not problems:
            out("ok: versiongate · branches and worktrees clean")
        return int(bool(problems))
    out("usage: versiongate.py --pre-commit | --commit-msg <file> | --tag <name> | --audit")
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
