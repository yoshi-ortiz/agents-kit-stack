"""campus_rail: the LAB's rails for one campus, as a patch the owner applies and the commands that are the LAB's own to run.

  python3 campus_rail.py CAMPUS [LAB]   writes .bigbang/campus-rail/<campus>.patch, prints how to apply it and the link commands
The patch holds what lives in the campus repo: guardrail.toml (owner-owned: it lands with an Owner-Approved trailer) turns on `goals` and
`babysitter`; CLAUDE.md imports the LAB's campus model (skills/babysit/MODEL.md, never the LAB's AGENTS.md, which makes its reader the LAB director);
.claude/settings.json registers the grantgate Stop hook by absolute path. Running it twice yields an empty patch. `lead_role` says who leads the
campus: the Manager on a root campus, the Architect on a nested one. Stdlib, no model.
"""
import difflib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rail_check import LAB  # noqa: E402  the main checkout, never a linked worktree

NEED = ("goals", "babysitter")


def repo_root(campus):
    for d in (Path(campus), *Path(campus).parents):
        if (d / "guardrail.toml").is_file():
            return d
    return Path(campus)


def lead_role(campus):
    """The Manager is launched on the root campus (its own guardrail.toml); a campus nested under one is led by the Architect."""
    return "Manager" if (Path(campus) / "guardrail.toml").is_file() else "Architect"


def compass_text(text):
    m = re.search(r"(?m)^compass\s*=\s*\[(.*?)\]", text)
    have = re.findall(r'"([^"]+)"', m.group(1)) if m else []
    want = [*NEED, *[c for c in have if c not in NEED]]
    line = "compass = [" + ", ".join(f'"{c}"' for c in want) + "]"
    if m:
        return text if set(NEED) <= set(have) else text[:m.start()] + line + text[m.end():]
    return text.rstrip("\n") + "\n" + line + "\n"


def claude_text(text, root, lab):
    imports = [f"@{lab}/skills/babysit/MODEL.md"] + (["@AGENTS.md"] if (root / "AGENTS.md").is_file() else [])
    missing = [i for i in imports if i not in text.splitlines()]
    return text if not missing else "\n".join(missing) + "\n" + text


def settings_text(text, lab):
    s = json.loads(text) if text.strip() else {}
    cmd = f'python3 "{lab}/skills/fix/scripts/grantgate.py"'
    have = [h.get("command", "") for g in (s.get("hooks") or {}).get("Stop", []) for h in g.get("hooks", [])]
    if any(f"{lab}/skills/fix/scripts/grantgate.py" in c for c in have):  # registered already, quoted or not: the file stays as it is
        return text
    s.setdefault("hooks", {}).setdefault("Stop", []).append({"hooks": [{"type": "command", "command": cmd}]})
    return json.dumps(s, indent=2) + "\n"


def diff(rel, old, new):
    if old == new:
        return ""
    head = f"diff --git a/{rel} b/{rel}\n" + ("new file mode 100644\n" if old is None else "")
    lines = difflib.unified_diff((old or "").splitlines(True), new.splitlines(True), "/dev/null" if old is None else f"a/{rel}", f"b/{rel}")
    return head + "".join(l if l.endswith("\n") else l + "\n" for l in lines)


def patch(campus, lab=LAB):
    root, lab = repo_root(campus), Path(lab)
    out = []
    for rel, fn in (("guardrail.toml", lambda t: compass_text(t)), ("CLAUDE.md", lambda t: claude_text(t, root, lab)), (".claude/settings.json", lambda t: settings_text(t, lab))):
        p = root / rel
        old = p.read_text() if p.is_file() else None
        out.append(diff(rel, old, fn(old or "")))
    return "".join(out)


def link_commands(lab=LAB, home=Path.home()):
    return [f"ln -sfn {lab}/skills/{n} {home}/.agents/skills/{n}" for n in ("fix", "kit", "babysit")]


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    campus = Path(argv[0]).resolve()
    lab = Path(argv[1]) if len(argv) > 1 else LAB
    root = repo_root(campus)
    text = patch(campus, lab)
    out = lab / ".bigbang/campus-rail" / f"{campus.name}.patch"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text)
    print(f"lead of {campus.name}: {lead_role(campus)}")
    print(f"patch: {out}  ({len(text.splitlines())} lines)" if text else "patch: nothing to change, the campus is railed")
    if text:
        print(f"apply (campus repo, owner-owned guardrail: commit with an Owner-Approved trailer):\n  git -C {root} apply {out}")
    print("LAB links (yours to run):")
    for c in link_commands(lab):
        print("  " + c)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
