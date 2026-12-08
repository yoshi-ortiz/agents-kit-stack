"""The context map: every glossary word, role, rule and gate fence, with what the repo can actually show for it.

Levels, never above the evidence:
  hooked    the script named as evidence is registered as an agent hook
  observed  the evidence `path::symbol` exists, so a program can see it
  written   words only
  broken    evidence is claimed and is not in the code
"""
import csv
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import runbooks as rb  # noqa: E402


def glossary(root):
    """{term: {section, definition, avoid}}"""
    path = root / "GLOSSARY.md"
    out, section, cur = {}, "", None
    for line in path.read_text().splitlines() if path.is_file() else []:
        if line.startswith("## "):
            section, cur = line[3:].strip(), None
        elif m := re.match(r"^\*\*([^*]+)\*\*(?:\s*\([^)]*\))?\s*:?\s*$", line):
            cur = out[m.group(1)] = {"section": section, "definition": "", "avoid": ""}
        elif cur is not None and line.startswith("_Avoid_"):
            cur["avoid"] = line.split(":", 1)[-1].strip()
        elif cur is not None and line.strip():
            cur["definition"] += (" " if cur["definition"] else "") + line.strip()
    return out


def hook_commands(root, home):
    out = []
    for path in (home / ".claude/settings.json", root / ".claude/settings.json", root / ".claude/settings.local.json", root / ".codex/hooks.json"):
        try:
            text = path.read_text()
            json.loads(text)
        except (OSError, ValueError):
            continue
        out += re.findall(r'"command"\s*:\s*"((?:[^"\\]|\\.)*)"', text)
    return out


def level(root, evidence, hooks):
    if not evidence:
        return "written"
    rel, _, symbol = evidence.partition("::")
    path = root / rel
    if not path.is_file() or (symbol and not re.search(rf"\b{re.escape(symbol)}\b", path.read_text(errors="ignore"))):
        return "broken"
    return "hooked" if any(re.search(rf"(^|[/ ]){re.escape(path.name)}\b", c) for c in hooks) else "observed"


def build(root, home=None):
    root, home = Path(root), Path(home) if home else Path.home()
    terms = glossary(root)
    table = root / "context/coverage.csv"
    rows = {r["id"]: r for r in csv.DictReader(table.read_text().splitlines())} if table.is_file() else {}
    for name in terms:
        rows.setdefault("term:" + name, {"id": "term:" + name, "kind": "term", "name": name, "evidence": "", "observable": "none", "note": ""})
    hooks = hook_commands(root, home)
    methods = [(f"{f['slug']}--{m['slug']}", (m["name"] + "\n" + m["prose_text"] + "\n" + "\n".join(b for b, _ in m["gates"])).lower())
               for p in rb.sources(root) for f in [rb.parse(p, p.relative_to(root).as_posix())] for m in f["methods"]]
    contracts_file = root / "context/contracts.md"
    contracts = [[c.strip() for c in l.strip("|").split("|")] for l in (contracts_file.read_text().splitlines() if contracts_file.is_file() else [])
                 if l.startswith("|") and not l.startswith(("| ---", "| Contract"))]
    low = {t.lower(): t for t in terms}
    out = []
    for key, r in rows.items():
        name, term = r["name"], terms.get(r["name"]) if r["kind"] == "term" else None
        related = []
        for bold in re.findall(r"\*\*([^*]+)\*\*", term["definition"] if term else ""):
            hit = low.get(bold.lower()) or low.get(bold.lower().rstrip("s")) or low.get(re.sub(r"ies$", "y", bold.lower()))
            if hit and hit != name and "term:" + hit not in related:
                related.append("term:" + hit)
        word = re.compile(rf"\b{re.escape(name.lower())}s?\b") if r["kind"] == "term" else None
        out.append({"id": key, "name": name, "kind": r["kind"], "section": term["section"] if term else {"model": "Behavior model", "role": "Roles", "rule": "Rules", "fence": "Gate fences"}.get(r["kind"], "Other"),
                    "definition": re.sub(r"\*\*", "", term["definition"]) if term else "", "avoid": term["avoid"] if term else "",
                    "level": level(root, r.get("evidence") or "", hooks), "evidence": r.get("evidence") or "", "observable": r.get("observable") or "none",
                    "note": r.get("note") or "", "related": related,
                    "used_in": [k for k, text in methods if word and word.search(text)],
                    "contracts": [c[0] for c in contracts if word and word.search(" ".join(c[:2]).lower())]})
    return {"concepts": out, "hooks": sorted({m.group(1) for c in hooks for m in re.finditer(r"([\w-]+\.py)", c)})}
