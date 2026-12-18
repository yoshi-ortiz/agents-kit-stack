#!/usr/bin/env python3
"""coach: the LAB's campus visit. Reads the campus's own AGENTS.md, guardrail.toml and backlog, and gives its CEO one live decision.

    python3 coach.py <campus>      goal, what changed, its source, and the check that decides it
What it cannot find it names as unverified; it never fills a gap with a guess.
"""
import re
import subprocess
import sys
import tomllib
from pathlib import Path

GOAL_FILES = ("ROADMAP.md", "GOAL.md", "TODO.md")


def homes(root):
    """The campus folder, then each folder above it up to the repository's top: a nested campus is ruled by the root's files too."""
    top = subprocess.run(["git", "-C", str(root), "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip()
    out, here = [], Path(root).resolve()
    while True:
        out.append(here)
        if str(here) == top or here.parent == here or not top:
            return out
        here = here.parent


def goal_of(root):
    """The first sentence under a Goal or Goliath heading, else the first paragraph after the title."""
    for name in GOAL_FILES:
      for home in homes(root):
        path = home / name
        if not path.is_file():
            continue
        text = path.read_text()
        epic = re.search(r"^#{1,3}\s*EPIC WIN\s*[·:\-]\s*(.+)$", text, re.M)  # the heading itself states it
        heading = re.search(r"^#{1,3}\s*(?:the\s+)?(?:goals?|goliath|end state)\b.*\n+((?:.+\n?)+)", text, re.I | re.M)
        found = epic.group(1).strip() if epic else heading.group(1).strip().split("\n")[0].strip() if heading else ""
        if found:
            return found, str(path.relative_to(home.parent if home != Path(root).resolve() else home))
    return "", ""


def decision(campus):
    root = Path(campus)
    goal, source = goal_of(root)
    rail = {}
    for home in homes(root):
        try:
            rail = tomllib.loads((home / "guardrail.toml").read_text())
            break
        except (OSError, ValueError):
            continue
    check = rail.get("test") if isinstance(rail.get("test"), str) else ""
    log = subprocess.run(["git", "-C", str(root), "log", "-3", "--format=%s"], capture_output=True, text=True)
    missing = [name for name, found in (("AGENTS.md", any((h / "AGENTS.md").is_file() for h in homes(root))), ("goal", bool(goal)), ("check", bool(check))) if not found]
    return {"goal": goal, "source": source, "check": check, "changed": [c for c in log.stdout.split("\n") if c][:3] if log.returncode == 0 else [], "missing": missing}


def render(d):
    changed = d["changed"]
    lines = [f"goal: {d['goal'] or 'unverified: no Goal heading in ROADMAP.md, GOAL.md or TODO.md'}",
             f"changed: {'; '.join(changed) or 'unverified: no commits read'}",
             f"source: {d['source'] or 'unverified'}",
             f"deciding check: {d['check'] or 'unverified: no `test` in guardrail.toml'}"]
    if "AGENTS.md" in d["missing"]:
        lines.append("unverified: the campus has no AGENTS.md; its facts cannot win over this repo's")
    return "\n".join(lines)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: coach.py <campus>")
    import firing
    got = decision(sys.argv[1])
    print(render(got))
    firing.log("coach", 1 if got["missing"] else 0, None, base=Path(__file__).resolve().parents[3] / ".harness/gates")
    raise SystemExit(1 if got["missing"] else 0)
