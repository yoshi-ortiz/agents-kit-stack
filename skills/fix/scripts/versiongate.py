"""versiongate: mechanical gate against agentic versioning slop (branches, commit suffixes, tags, and worktrees).

Canonical commit & tag channel suffixes:
  - dev.docs         READMEs, root/context/vendor/design docs, and suite skill exploration (`**/FRAGMENTS.md`, `**/SPEC.md`, `**/specs/**`, `skills/suite/*/*.md`)
  - dev.skill        skill definitions (`SKILL.md`, `PACK.md`), domain manifests, and skill code (`skills/{kit,sketch,build,ship,check}/`)
  - dev.runbook      shared runbooks and harness memory rules (the runbooks in `RUNBOOKS`, `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.claude/rules/`)
  - dev.performance  testing, evals, dementia auto-healing, and gates (`skills/fix/`, `.harness/`, `*_test.py`, hooks, `guardrail.toml`)
  - dev.vendor       vendor model versions, distribution, harness specifications, and their rails

Modes:
  --pre-commit         verify active branch follows trunk-based naming (`main`, `dev`, `slop`, `<type>/<kebab-slug>`, or `dev.<channel>[/<slug>]`)
  --commit-msg <file>  verify Conventional Commit subject + `[dev.<channel>]` suffix + staged file alignment
  --tag <name>         verify tag is monotonic `vMAJOR.MINOR.PATCH` or a canonical channel tag
  --audit              verify repository has no rogue branches and no stranded temporary/detached worktrees
"""
from pathlib import Path
import fnmatch
import re
import subprocess
import sys

TYPES = ("feat", "fix", "refactor", "test", "docs", "chore", "perf", "ci", "revert", "archive")
CHANNELS = ("dev.docs", "dev.skill", "dev.runbook", "dev.performance", "dev.vendor")
LEGACY_TAGS = ("dev.behavioral",)
BRANCH_RE = re.compile(rf"^(main|dev|slop|(?:{'|'.join(TYPES)})/[a-z0-9][a-z0-9._-]*|dev\.(?:docs|skill|runbook|performance|vendor)(?:/[a-z0-9][a-z0-9._-]*)?)$")
SUBJECT_RE = re.compile(rf"^(?P<type>{'|'.join(TYPES)})(?:\([a-z0-9._/-]+\))?:\s+(?P<body>.+)$")
SUFFIX_RE = re.compile(r"^(?P<summary>.+?)\s+\[(?P<channel>dev\.[a-z0-9._-]+)\]$")
SLOP_SUBJECT = re.compile(r"\b(wip|fixup!|squash!|todo|temp|tmp)\b|^(misc|update|updates|fix|fixes|stuff|changes)$", re.I)
SEMVER_RE = re.compile(r"^v(\d+)\.(\d+)\.(\d+)$")
CHANNEL_TAG_RE = re.compile(r"^(dev\.(?:docs|skill|runbook|performance|vendor))(?:\.(\d+))?$")


# mirrors SOURCES in skills/suite/determdinistic/runbooks.py
RUNBOOKS = ["skills/suite/babysitting/[!p]*.md", "skills/suite/babysitting/personalities.md", "skills/suite/fat/*.md",
            "skills/suite/domain-snob/*.md", "skills/sketch/project.md", "skills/build/implement.md",
            "skills/ship/ship-and-land.md", "skills/check/observe.md", "skills/fix/facepalms.md", "skills/fix/fix-helper.md",
            "skills/kit/kit-helper.md"]


def git_out(root, *args):
    run = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
    return run.stdout.strip() if run.returncode == 0 else ""


def is_runbook(p):
    """True for a shared runbook: the runbook editor's SOURCES."""
    return any(fnmatch.fnmatchcase(p, g) and p.count("/") == g.count("/") for g in RUNBOOKS)


def classify_path(relpath):
    """Return the set of allowed `dev.<channel>` suffixes for a repository-relative path."""
    p = relpath.strip().removeprefix("./")
    name = Path(p).name
    # Dedicated vendor sources must use the vendor channel; shared implementations can
    # also carry their original channel for changes unrelated to vendor distribution.
    if p.startswith(("vendors/", "skills/kit/specs/vendors/", "docs/openai/", "docs/anthropic/", "docs/google/")) or p == "skills/kit/bigbang/vendors.toml":
        return {"dev.vendor"}
    if p in ("skills/kit/bigbang/shots.py", "skills/kit/bigbang/tokens.py"):
        return {"dev.skill", "dev.vendor"}
    # Companion artifacts allowed alongside adjacent commits so pre-commit hooks never deadlock:
    if p.startswith(".harness/evals/cooking/"):
        return {"dev.performance", "dev.runbook", "dev.skill", "dev.vendor"}
    if p == "draft/contracts.md":
        return {"dev.docs", "dev.performance", "dev.vendor"}
    if p in ("CHANGELOG.md", ".harness/runbooks.html"):  # the compiled runbook page rides with the runbook edit that rebuilt it
        return set(CHANNELS)
    # 1. dev.performance: tests, evals, dementia auto-healing, hooks, guardrails
    if (
        name.endswith("_test.py")
        or name.startswith("test_")
        or p.startswith(("skills/fix/", ".harness/", ".harness/hooks/", ".githooks/"))
        or p in (".agents/hooks.json", "guardrail.toml", "determdinistic.py")
    ):
        return {"dev.performance", "dev.vendor"}
    # 2. dev.runbook: shared behavioral runbooks and harness memory/rule files
    if (
        is_runbook(p)
        or p.startswith(".claude/")
        or p in ("AGENTS.md", "CLAUDE.md", "GEMINI.md")
    ):
        return {"dev.runbook"}
    # 3. dev.docs: READMEs, root/context/vendor/design docs, and suite skill exploration Markdown
    if (
        name in ("README.md", "SPEC.md", "FRAGMENTS.md")
        or "/specs/" in f"/{p}"
        or (p.startswith("skills/suite/") and p.count("/") >= 3 and p.endswith(".md") and name != "SKILL.md")
        or p.startswith(("context/", "draft/", "vendors/", "docs/", "design/"))
        or (p.count("/") == 0 and p.endswith(".md"))
    ):
        return {"dev.docs"}
    # 4. dev.skill: skill definitions, domain manifests, and skill implementations
    if p.startswith("skills/"):
        return {"dev.skill"}
    # Fallback for root config (.gitignore, etc.)
    return set(CHANNELS)


def check_branch(branch):
    """Return error string if `branch` is agentic branch slop, else None."""
    name = (branch or "").strip()
    if not name or name == "HEAD":
        return "detached HEAD commit refused; switch to `main` or a short-lived `<type>/<slug>` branch"
    if not BRANCH_RE.match(name):
        return (f"branch `{name}` violates trunk-based naming; use `main`, `dev`, `slop`, `<{'|'.join(TYPES[:6])}>/<kebab-slug>`, "
                f"or a channel branch `dev.<docs|skill|runbook|performance|vendor>[/<kebab-slug>]`")
    return None


def check_commit_msg(text, staged_files=None):
    """Return list of problems in a git commit message (and optional staged file list)."""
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
            f'commit subject "{subject[:70]}" must use Conventional Commits with suffix: '
            f'`<type>[(<scope>)]: <why> [<{"|".join(CHANNELS)}>]`'
        )
        return problems
    commit_type, body = m.group("type"), m.group("body").strip()
    if len(subject) > 100:
        problems.append(f"commit subject is {len(subject)} chars (max 100)")
    if commit_type == "archive":
        summary = body
        channel = None
    else:
        sm = SUFFIX_RE.match(body)
        if not sm:
            problems.append(
                f'commit subject must end with a suffix tag `[<channel>]` from ({", ".join(CHANNELS)}), '
                f'for example: `{subject[:55]} [dev.performance]`'
            )
            return problems
        summary, channel = sm.group("summary").strip(), sm.group("channel")
        if channel not in CHANNELS:
            problems.append(f"unknown commit suffix `[{channel}]`; use one of ({', '.join(CHANNELS)})")
            return problems
    if len(summary) < 10:
        problems.append(f'commit summary "{summary}" is too vague (< 10 chars); state why the change exists')
    if summary.endswith("."):
        problems.append("commit summary must not end with a period")
    if SLOP_SUBJECT.search(commit_type + ": " + summary) or SLOP_SUBJECT.search(summary):
        problems.append(f'commit subject "{subject[:70]}" contains WIP or vague agentic slop')
    if channel and staged_files:
        bad = [(f, sorted(classify_path(f))) for f in staged_files if f and channel not in classify_path(f)]
        if bad:
            sample = ", ".join(f"`{f}` -> [{'/'.join(want)}]" for f, want in bad[:3])
            problems.append(
                f"staged file(s) mismatch `[{channel}]` ({sample}); split into atomic commits by suffix"
            )
    return problems


def parse_semver(tag):
    m = SEMVER_RE.match((tag or "").strip())
    return (int(m.group(1)), int(m.group(2)), int(m.group(3))) if m else None


def check_tag(tag, existing_tags=()):
    """Verify `tag` is monotonic semver above `existing_tags` or a canonical `dev.<channel>[.<n>]` tag."""
    name = (tag or "").strip()
    if CHANNEL_TAG_RE.match(name):
        return None
    ver = parse_semver(name)
    if ver is None:
        return (f"tag `{name}` must be monotonic `vMAJOR.MINOR.PATCH` or `<{'|'.join(CHANNELS)}>[.<n>]`")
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
        if "/.agents/pinned/" in wt_path or wt_path.endswith("/.harness/wt"):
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
        staged = [f for f in git_out(".", "diff", "--cached", "--name-only").splitlines() if f.strip()]
        problems = check_commit_msg(Path(argv[1]).read_text(), staged_files=staged)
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
    import firing
    code = main(sys.argv[1:])
    if sys.argv[1:2] in (["--pre-commit"], ["--commit-msg"]):
        firing.log("versiongate", code, None, base=".harness/gates")
    raise SystemExit(code)
