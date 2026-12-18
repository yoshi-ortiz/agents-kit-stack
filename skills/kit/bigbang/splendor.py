"""splendor: total quality assurance and optimal elegance, gated so it is never an empty promise.

Each check is objective and cheap. A checkout passes only when every one holds:
  homes     every top-level path is tracked or ignored, no strays
  leftovers no live ticket leaves a TODO(<id>) on base
  captures  every live ticket's receipt holds the evidence its `kind:` names (journey.md), else any capture
  drift     no base commit since the last burndown row skips the epic's tickets
  tidy      no worktree or local branch is left over once its branch is merged into base
  cold      each base commit since the last burndown row that changes a skill, a runbook, a template or the
            glossary carries `Cold-Run: <path>` to a committed record whose `verdict:` is pass (rotten food)
"""
import re
from pathlib import Path

from base import Fail, Module, git, git_out

CAPTURES = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".mp4", ".txt")
# A receipt kind = (what proves it, the files that must hold it). journey.md declares it as `kind: <name>`.
KINDS = {
    "ui": ("a screenshot, GIF or video of the visible result and layout.txt from skills/kit/bigbang/overlap.js",
           lambda fs: any(f.endswith(CAPTURES[:-1]) for f in fs) and "layout.txt" in fs),
    "cli": ("a terminal transcript: the command, its output and exit code", lambda fs: any(f.endswith(".txt") for f in fs)),
    "fix": ("the repro test red before the fix and green after", lambda fs: {"red.txt", "green.txt"} <= set(fs)),
    "upgrade": ("the same eval or benchmark before and after", lambda fs: {"before.txt", "after.txt"} <= set(fs)),
}
KIND = re.compile(r"^kind:\s*(\S+)", re.M)
LAYOUT_OK = re.compile(r"\A(overlaps: 0\b[^\n]*\n?)+\Z")  # every width overlap.js ran at found nothing

CHECKS = ("homes", "leftovers", "captures", "drift", "cold", "tidy")
# What changes a method: a cold session must run it before it is done (specs/value-contracts.md).
HARNESS = re.compile(r"^(AGENTS\.md|GLOSSARY\.md|skills/[^/]+/SKILL\.md|skills/[^/]+/PACK\.md|skills/[^/]+/[^/]+/SKILL\.md|skills/suite/.*\.md|skills/kit/bigbang/templates/.*|runbooks/.*)$")
VERDICT = re.compile(r"^verdict:\s*(pass|fail)\b", re.M | re.I)


def uncooked(root, since, sha):
    """[(short sha, subject, why)] for harness commits in since..sha without a passing cold-run record.
    A `Bigbang-Rail:` rollout carries the LAB's already-cooked change, so a campus restamp is exempt."""
    log = git(root, "log", "--first-parent", "--format=%h%x1f%s%x1f%(trailers:key=Cold-Run,valueonly)%x1f"
              "%(trailers:key=Bigbang-Rail,valueonly)%x1e", f"{since}..{sha}")
    out = []
    for record in (r.strip() for r in log.stdout.split("\x1e") if r.strip()) if log.returncode == 0 else []:
        short, subject, cold, rail = (record.split("\x1f") + ["", "", ""])[:4]
        changed = git_out(root, "diff-tree", "--no-commit-id", "--name-only", "-r", short).splitlines()
        if rail.strip() or not any(HARNESS.match(f) for f in changed):
            continue
        path = cold.strip().splitlines()[0] if cold.strip() else ""
        said = VERDICT.search(git_out(root, "show", f"{sha}:{path}")) if path else None
        if not path:
            out.append((short, subject, "no Cold-Run: trailer"))
        elif not said:
            out.append((short, subject, f"{path} is not committed or names no verdict"))
        elif said.group(1).lower() != "pass":
            out.append((short, subject, f"{path} says verdict: fail"))
    return out


def strays(root):
    """Untracked, unignored paths nobody homed (keeps nested paths instead of blaming tracked top-level dirs)."""
    listed = git_out(root, "ls-files", "--others", "--exclude-standard", "--directory", "--no-empty-directory")
    return sorted({line for line in listed.splitlines() if line})


class Splendor(Module):
    name, always = "splendor", True

    def probe(self, ctx):
        import burndown
        root, fails = ctx.root, []
        if not git_out(root, "rev-parse", "--quiet", "--verify", "HEAD"):
            self.held = []
            return []
        loose = strays(root)
        if loose:
            fails.append(Fail(f"homes: untracked paths nobody homed: {', '.join(loose[:6])}",
                              "commit each where it belongs, or ignore it in .gitignore"))
        roadmap, rows = burndown.read_roadmap(ctx), burndown.rows(ctx)
        sha = burndown.base_sha(ctx)
        if roadmap and roadmap.epic and rows and sha:
            latest = rows[-1]
            live = [t for t in roadmap.order if latest["states"].get(t) == "live"]
            for ticket in live:
                if git(root, "grep", "-q", "-F", f"TODO({ticket})", sha).returncode == 0:
                    fails.append(Fail(f"leftovers: live {ticket} still has TODO({ticket}) on base",
                                      f"finish or remove each TODO({ticket}) site"))
                files = burndown.receipt_files(ctx, sha, ticket)
                names = [Path(f).name.lower() for f in files]
                journey = next((f for f in files if f.endswith("/journey.md")), None)
                said = KIND.search(git_out(root, "show", f"{sha}:{journey}")) if journey else None
                kind = said.group(1).lower() if said else None
                if kind and kind not in KINDS:
                    fails.append(Fail(f"captures: live {ticket}'s receipt names kind `{kind}`",
                                      f"use one of {', '.join(KINDS)} in receipts/{ticket}/journey.md"))
                elif kind and not KINDS[kind][1](names):
                    fails.append(Fail(f"captures: live {ticket}'s {kind} receipt lacks {KINDS[kind][0]}",
                                      f"commit it in receipts/{ticket}/ (runbook loop step 6)"))
                elif kind == "ui" and not LAYOUT_OK.search(git_out(root, "show", f"{sha}:{burndown.receipts_conf(ctx.rail)[0]}/{ticket}/layout.txt")):
                    fails.append(Fail(f"captures: live {ticket}'s layout.txt reports overlapping parts",
                                      f"fix the layout, rerun overlap.js at each width, commit receipts/{ticket}/layout.txt"))
                elif not kind and not any(n.endswith(CAPTURES) for n in names):
                    fails.append(Fail(f"captures: live {ticket}'s receipt has no capture",
                                      f"commit a screenshot, GIF or terminal transcript in receipts/{ticket}/"))
            previous = next((r for r in reversed(rows[:-1]) if r.get("sha") != latest.get("sha")), None)
            for short, subject, why in uncooked(root, previous["sha"], latest["sha"]) if previous else []:
                fails.append(Fail(f"cold: {short} \"{subject[:60]}\" changes a method with {why}",
                                  "run it on a cold session, commit evals/cold/<date>-<slug>.md (campus, role, session "
                                  "id, verdict, dementia signals, fix) and land the change with `Cold-Run: <path>`"))
            open_ = [t for t in roadmap.order if latest["states"].get(t) not in ("live", "parked")]
            if previous and open_ and set(previous.get("states", {})) & set(roadmap.order):
                off, commits = burndown.drift(ctx, roadmap, previous["sha"], latest["sha"])
                if off:
                    fails.append(Fail(f"drift: {off}/{commits} base commits name no epic ticket",
                                      "land only ticket work on base while the epic is open"))
        base = ctx.rail.get("base", "dev")
        if git_out(root, "rev-parse", "--quiet", "--verify", base):
            here = git_out(root, "branch", "--show-current")
            merged = [b.strip(" *+") for b in git_out(root, "branch", "--merged", base).splitlines()]
            merged = [b for b in merged if b and b not in (base, here)]
            listed = git_out(root, "worktree", "list", "--porcelain").split("\n\n")[1:]  # the first is this checkout
            trees = [w.split("\n")[0][9:] for w in listed if any(
                line == f"branch refs/heads/{b}" for b in merged for line in w.splitlines())]
            if merged:
                fails.append(Fail(f"tidy: {len(trees)} worktree(s) and {len(merged)} local branch(es) already merged into "
                                  f"{base}", "the CTO removes them: `git worktree remove <path>` for each merged worktree, "
                                  f"then `git branch -d <branch>` (refuses anything unmerged)"))
        self.held = fails
        return fails

    def report(self, ctx):
        held = getattr(self, "held", None)
        if held is None:
            return []
        return [f"splendor: {len(CHECKS) - len({f.problem.split(':')[0] for f in held})}/{len(CHECKS)} checks hold"
                + (f" · {', '.join(sorted({f.problem.split(':')[0] for f in held}))} broken" if held else "")]
