"""rail_check: is a campus on the LAB's rails? Four facts, each read from a file, never from a claim.

  python3 rail_check.py CAMPUS [LAB]   compass, skills, hooks, model: ok or what is missing (exit 1 when any rail is missing)
1. compass: the campus guardrail.toml turns on `goals` and `babysitter` (bigbang's chain and the owner's words), not only `tanks`.
2. skills: the agents' skill folders (~/.agents/skills/fix, kit, babysit) resolve into the LAB checkout, not a stale worktree.
3. hooks: the LAB's grantgate is registered in a settings file the campus session reads (the campus tree, its repo, or the home settings).
4. model: the campus loads the LAB's campus model (a CLAUDE.md in or above it imports skills/babysit/MODEL.md: the Super Human and the roles).
Found on loklik-icraft 2026-12-09: compass = ["tanks"], ~/.agents/skills/fix pointing at an old worktree, no hooks, no import of the LAB model. Stdlib.
"""
import json
import re
import sys
import tomllib
from pathlib import Path



def lab_root(top):
    """The LAB's main checkout, even from a linked worktree: a worktree path dies with its session, so no rail may point at one."""
    dot = Path(top) / ".git"
    if dot.is_file():
        gitdir = Path(dot.read_text().removeprefix("gitdir:").strip())
        if gitdir.parent.name == "worktrees" and gitdir.parent.parent.name == ".git":
            return gitdir.parent.parent.parent
    return Path(top)


LAB = lab_root(Path(__file__).resolve().parents[3])
NEED = ("goals", "babysitter")
GATES = ("grantgate.py",)


def guardrail(campus):
    for d in (Path(campus), *Path(campus).parents):
        if (d / "guardrail.toml").is_file():
            return tomllib.loads((d / "guardrail.toml").read_text())
    return {}


def compass(campus):
    have = guardrail(campus).get("compass", [])
    gone = [c for c in NEED if c not in have]
    return (not gone, f"compass is {have}; add {', '.join(gone)} (an Owner-Approved commit to guardrail.toml)" if gone else "goals and babysitter are on")


def skill_links(lab=LAB, home=Path.home(), names=("fix", "kit", "babysit")):
    bad = []
    for n in names:
        link = Path(home) / ".agents/skills" / n
        if not link.exists():
            bad.append(f"{n}: not installed")
            continue
        real = link.resolve()
        top = Path(lab).resolve()
        if top not in (real, *real.parents) or (top / ".harness") in (real, *real.parents):  # a worktree kept under .harness is another checkout
            bad.append(f"{n}: stale, points at {real}")
    return (not bad, "; ".join(bad) if bad else "every skill resolves into the LAB checkout")


def settings_files(campus, home):
    out = [Path(home) / ".claude/settings.json"]
    for d in (Path(campus), *Path(campus).parents):
        out += [d / ".claude/settings.json", d / ".claude/settings.local.json"]
    return out


def hooks(campus, home=Path.home(), gates=GATES):
    text = ""
    for f in settings_files(campus, home):
        if f.is_file():
            try:
                s = json.loads(f.read_text())
            except ValueError:
                continue
            text += " ".join(h.get("command", "") for gs in (s.get("hooks") or {}).values() for g in gs for h in g.get("hooks", []))
    gone = [g for g in gates if g not in text]
    return (not gone, f"no hook registered for {', '.join(gone)}" if gone else "gates are registered")


def loaded_model(campus, lab=LAB):
    """The campus reads the LAB's campus model: a CLAUDE.md, AGENTS.md or GEMINI.md in the campus or above it imports skills/babysit/MODEL.md."""
    target = re.escape(f"{Path(lab)}/skills/babysit/MODEL.md")
    for d in (Path(campus), *Path(campus).parents):
        for name in ("CLAUDE.md", "AGENTS.md", "GEMINI.md"):
            p = d / name
            if p.is_file() and re.search(rf"(?m)^@{target}\s*$", p.read_text()):
                return True, f"{p} imports the LAB's campus model"
    return False, "no CLAUDE.md, AGENTS.md or GEMINI.md imports the LAB's skills/babysit/MODEL.md: the campus never reads the Super Human, the roles or where the Manager is launched"


def run(campus, lab=LAB, home=Path.home()):
    return [("compass", *compass(campus)), ("skills", *skill_links(lab, home)), ("hooks", *hooks(campus, home)), ("model", *loaded_model(campus, lab))]


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    rows = run(Path(argv[0]), Path(argv[1]) if len(argv) > 1 else LAB)
    for name, ok, why in rows:
        print(f"{'ok  ' if ok else 'FAIL'}: {name:8} {why}")
    return 0 if all(r[1] for r in rows) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
