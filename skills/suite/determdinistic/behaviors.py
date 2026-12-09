"""Behaviors: each core outcome as one rule, `outcome :- when, then`, with what the machine can show for it.

context/behaviors.csv holds only the rules and where to look. Level and last sighting are derived on every read.
A sighting means the log was written, not that the behavior succeeded.
"""
import csv
import re
import subprocess
import sys
import time
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import context_map  # noqa: E402
import runbooks as rb  # noqa: E402


def git_hooks(root):
    """Command lines of the checkout's git hooks."""
    run = subprocess.run(["git", "-C", str(root), "rev-parse", "--git-path", "hooks"], capture_output=True, text=True)
    folder = root / (run.stdout.strip() if run.returncode == 0 else ".git/hooks")
    return [line for f in sorted(folder.glob("*")) if f.is_file() and not f.suffix
            for line in f.read_text(errors="ignore").splitlines() if not line.lstrip().startswith("#")]


def sighting(root, home, pattern):
    """{rows, at} for the files matching a repo-relative or ~/ pattern, or None when nothing was ever written."""
    if not pattern:
        return None
    base, rel = (home, pattern[2:]) if pattern.startswith("~/") else (root, pattern)
    files = [f for f in base.glob(rel) if f.is_file() and f.stat().st_size]
    if not files:
        return None
    rows = sum(len(f.read_text(errors="ignore").splitlines()) for f in files) if all(f.suffix in (".jsonl", ".log", ".csv") for f in files) else len(files)
    return {"rows": rows, "at": time.strftime("%Y-%m-%d %H:%M", time.localtime(max(f.stat().st_mtime for f in files)))}


def read(path):
    return list(csv.DictReader(path.read_text().splitlines())) if path.is_file() else []


KIT_GROUPS = ("Shipped skills", "Batteries included", "Vendor specs")


def kit_facts(root):
    """What the kit ships, what its catalog offers and which vendor models fill each tier: read from the kit, never retyped."""
    out = []

    def row(group, ident, outcome, when, then, sensor=""):
        out.append({"id": ident, "group": group, "outcome": outcome, "when": when, "then": then, "sensor": sensor, "log": "", "note": ""})

    for path in sorted(root.glob("skills/*/SKILL.md")):
        weight = len(path.read_text()) / 4000  # about four characters per token
        row("Shipped skills", "skill:" + path.parent.name, f"{path.parent.name} · ~{weight:.1f}k tok", "invoked", "load", path.relative_to(root).as_posix())
    pack = root / "skills/kit/PACK.md"
    text = pack.read_text() if pack.is_file() else ""
    table = text.split("# Batteries included\n")[-1].split("\n# ")[0] if "# Batteries included" in text else ""
    for name, tags in re.findall(r"^\|[^|\n]*?\[([^\]]+)\]\([^)]+\)\s*\|[^|\n]*\|([^|\n]*)\|", table, re.M):
        row("Batteries included", "source:" + name, name, f"tags({tags.strip()})", "install_on_demand")
        first = tags.split(",")[0].strip()
        out[-1]["head"] = first if first and first != "-" else "other"
    vendors = root / "skills/kit/bigbang/vendors.toml"
    spec = tomllib.loads(vendors.read_text()) if vendors.is_file() else {}
    for name, v in spec.items():
        if isinstance(v, dict) and v.get("names"):
            row("Vendor specs", "vendor:" + name, f"{name}: " + " / ".join(v["names"].get(t, ["-"])[0] for t in ("top", "mid", "small")),
                "agents(" + ", ".join(v.get("agents", [])) + ")", "tiers(top, mid, small)", "skills/kit/bigbang/vendors.toml")
    for role, r in spec.get("roles", {}).items():
        row("Vendor specs", "tier:" + role, f"{role} runs {r.get('tier')}", f"role({role})", "tier(" + str(r.get("tier")) + ")", "skills/kit/bigbang/vendors.toml")
    return out


def build(root, home=None):
    root, home = Path(root), Path(home) if home else Path.home()
    table = root / "context/behaviors.csv"
    rules = read(table)
    # domains: economic sector -> craft -> the files that mark a repo of that craft; stack manifests sit underneath
    repos = [p for p in sorted(root.parent.iterdir()) if p.is_dir()]
    for d in read(root / "context/domains.csv"):
        names = d["manifests"].split()
        checked = [n for n in names if (path := root / f"skills/kit/domains/{n}.toml").is_file() and "check" in tomllib.loads(path.read_text()).get("scaffold", {})]
        rules.append({"id": "domain:" + d["craft"], "group": d["sector"], "convention": d["convention"], "manifests": d["manifests"], "outcome": d["craft"], "when": "repo_has(" + ", ".join(d["convention"].split()) + ")",
                      "then": "scaffold(" + ", ".join(names) + ")" if names else "no_manifest", "log": "", "note": "",
                      "sensor": "skills/kit/bigbang/scaffold.py::manifest_fails" if checked else "",
                      "repos": [p.name for p in repos if any(next(p.glob(g), None) for g in d["convention"].split())]})
    levels = {r["name"]: r for r in read(root / "context/coverage.csv") if r["kind"] == "role"}
    for t in read(root / "context/team.csv"):
        r = levels.get(t["role"], {})
        rules.append({"id": "role:" + t["role"], "role": t["role"], "group": "Team", "outcome": t.get("label") or t["role"], "when": "role_acts", "then": "audited" if r.get("evidence") else "no_check",
                      "sensor": r.get("evidence", ""), "log": "", "note": r.get("note", ""), "under": t["under"], "place": t["place"], "rules": t["rules"].split()})
    rules += kit_facts(root)
    hooks = context_map.hook_commands(root, home) + git_hooks(root)
    homes = {r["group"]: r["home"] for r in read(root / "context/architecture.csv")}
    ruled = {i for r in rules for i in r.get("rules", [])}  # a rule that babysits a role lives with that role
    order = list(homes)  # the architecture file also sets the reading order
    rules.sort(key=lambda r: order.index(r["group"]) if r["group"] in order else len(order))
    revs = {f"context/{n}.csv": rb.rev(p) for n in ("behaviors", "domains", "team", "blocks") if (p := root / f"context/{n}.csv").is_file()}
    casts = read(root / "context/casts.csv")
    return {"casts": list(casts[0])[1:] if casts else [], "revs": revs, "blocks": read(root / "context/blocks.csv"), "behaviors": [{**r, "home": homes.get("Team" if r["id"] in ruled else r["group"], ""), "level": context_map.level(root, r["sensor"], hooks), "seen": sighting(root, home, r["log"])} for r in rules]}
