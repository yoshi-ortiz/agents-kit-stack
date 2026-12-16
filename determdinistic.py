#!/usr/bin/env python3
"""determdinistic: the project-root CLI that tests the structured and indexed context. Exit 1 when a gate is broken.

    python3 determdinistic.py [index] [hygiene] [prompts] [--root DIR] [--json]

Four gates, all by default, over what `guardrail.toml` indexes:

    index    the index tree from AGENTS.md (links, depth, leading words, line caps: skill context.py) and the roadmap's
             tickets: unique ids, `entry:` and `visible:` on each, every linked id indexed; the owner's words
             (`requirements.md`) only grow, every grounded-instinct entry cites an existing `R` and evidence path,
             and with `[context] trace = true` every ticket cites an `R`; every `vendors/<vendor>.md` keeps the
             declared header and ISO `verified` dates (rows without one print as notes: declared, not evidence)
    hygiene  Markdown fields in the `[context] hygiene` globs (default: the roadmap) read cleanly: determdinistic audit
    prompts  every ```python fence parses, and a prompt-technique file (`[context] prompts` globs, default recipys.md)
             holds no JSON fence: structure is CSV
"""
import argparse
import ast
import csv
import io
import importlib.util
import json
import re
import subprocess
import sys
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
GATES = ("index", "hygiene", "prompts")
IDS = r"[A-Z][A-Z0-9]*-[0-9]+"
REQUIRED = ("entry", "visible")
ENTRY = re.compile(r"^- (I\d+) · from: ([^·]*) · evidence: ([^·]*) · reading: ")
VENDOR_HEADER = ["model", "version", "doc", "endpoint", "coaching", "verified"]
FENCE = re.compile(r"^```(\w*)\s*\n(.*?)^```", re.M | re.S)


def skill_script(name):
    """A script of the determdinistic skill, wherever the checkout keeps it (skills/ or skills/suite/)."""
    path = next((p for p in (HERE / "skills/suite/determdinistic" / name, HERE / "skills/determdinistic" / name) if p.is_file()),
                HERE / "skills/suite/determdinistic" / name)
    spec = importlib.util.spec_from_file_location(f"determdinistic_{path.stem}", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def project(root):
    """(root, guardrail.toml, its [context] table)."""
    path = root / "guardrail.toml"
    rail = tomllib.loads(path.read_text()) if path.is_file() else {}
    return rail, rail.get("context") or {}


def globbed(root, globs):
    return sorted(p for g in globs for p in root.glob(g) if p.is_file())


def index_gate(root, rail, cfg):
    context = skill_script("context.py")
    fails = [(where, what) for where, what in context.check(root)[0]]
    roadmap = rail.get("roadmap") if isinstance(rail.get("roadmap"), str) else "ROADMAP.md"
    page = root / roadmap
    if not page.is_file():
        return fails + [(roadmap, "the roadmap is missing")]
    pattern = re.compile((rail.get("ids") or {}).get("pattern", IDS))
    extra = [re.compile(r"R[0-9]+(?:\.[0-9]+)?"), re.compile(r"D[0-9]+")]
    report = skill_script("determdinistic.py").tickets(page.read_text(), [pattern, *extra], roadmap)
    known = {t["id"] for t in report["tickets"]}
    for d in report["diagnostics"]:
        fails.append((f"{roadmap}:{d['line']}", f"{d['code'].replace('_', ' ')} {d.get('key', '')}".rstrip()))
    for t in report["tickets"]:
        if t["kind"] == "item" and not t.get("parent") and pattern.fullmatch(t["id"]):
            missing = [k for k in REQUIRED if not t["fields"].get(k)]
            if missing:
                fails.append((f"{roadmap}:{t['line']}", f"{t['id']} lacks {', '.join(missing)}"))
    for link in report["links"]:
        if link["to"] not in known and pattern.fullmatch(link["to"]):
            fails.append((f"{roadmap}:{link['line']}", f"{link['from']} {link['field']} names {link['to']}, which is not indexed"))
    return fails + instinct_gate(root, rail, cfg, report) + vendors_gate(root)[0]


def instinct_gate(root, rail, cfg, roadmap_report):
    """The trace between verbatim words (`R`), grounded instinct (`I`) and tickets (`req:`)."""
    spec = rail.get("spec") if isinstance(rail.get("spec"), str) else "docs/specs"
    words, reading = root / spec / "requirements.md", root / spec / "instinct.md"
    if not words.is_file():
        return []
    fails, known = [], set(re.findall(r"^## (R\d+) ·", words.read_text(), re.M))
    before = run_git(root, "show", f"HEAD:{words.relative_to(root)}")
    if before is not None and not words.read_text().startswith(before.rstrip("\n")):
        fails.append((str(words.relative_to(root)), "verbatim words changed; the page is append-only (bigbang goals)"))
    if reading.is_file():
        for n, line in enumerate(reading.read_text().splitlines(), 1):
            m = ENTRY.match(line)
            if not m:
                continue
            cited = re.findall(r"R\d+", m.group(2))
            where = f"{reading.relative_to(root)}:{n}"
            if not cited or any(r not in known for r in cited):
                fails.append((where, f"{m.group(1)} cites no existing R id"))
            if not (root / m.group(3).strip()).exists():
                fails.append((where, f"{m.group(1)} names evidence {m.group(3).strip()}, which does not exist"))
    if cfg.get("trace") is True:
        for t in roadmap_report["tickets"]:
            if t["kind"] == "item" and not t.get("parent") and not t["fields"].get("req"):
                fails.append((f"{t['file']}:{t['line']}", f"{t['id']} cites no R id (`req:`)"))
    return fails


def vendors_gate(root):
    """(fails, notes) for each vendors/<vendor>.md: the declared CSV header, ISO `verified` dates, unverified rows noted."""
    fails, notes = [], []
    for path in sorted((root / "vendors").glob("*.md")) if (root / "vendors").is_dir() else []:
        if path.name == "README.md":
            continue
        rel = path.relative_to(root)
        blocks = [m.group(2) for m in FENCE.finditer(path.read_text()) if m.group(1) == "csv"]
        if not blocks:
            fails.append((str(rel), "no csv block of models and docs"))
            continue
        rows = list(csv.reader(io.StringIO(blocks[0])))
        if rows[0] != VENDOR_HEADER:
            fails.append((str(rel), f"csv header is {','.join(rows[0])}, not {','.join(VENDOR_HEADER)}"))
            continue
        unverified = 0
        for row in rows[1:]:
            if len(row) != len(VENDOR_HEADER):
                fails.append((str(rel), f"row {row[0] if row else '?'} has {len(row)} cells, header has {len(VENDOR_HEADER)}"))
            elif row[5] and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", row[5]):
                fails.append((str(rel), f"row {row[0]} has verified {row[5]!r}, not a date"))
            elif not row[3] or not row[5]:
                unverified += 1
        if unverified:
            notes.append(f"{rel}: {unverified} row(s) declared, not verified")
    return fails, notes


def run_git(root, *args):
    """git's stdout, or None when this is not a repository or the path is untracked."""
    try:
        done = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
    except OSError:
        return None
    return done.stdout if done.returncode == 0 else None


def hygiene_gate(root, rail, cfg):
    audit = skill_script("determdinistic.py").audit
    roadmap = rail.get("roadmap") if isinstance(rail.get("roadmap"), str) else "ROADMAP.md"
    fails = []
    for path in globbed(root, cfg.get("hygiene", [roadmap])):
        report, _ = audit(path.read_text())
        fails += [(f"{path.relative_to(root)}:{d['line']}", f"{d['code'].replace('_', ' ')} {d.get('key', '')}".rstrip())
                  for d in report["diagnostics"]]
    return fails


def prompts_gate(root, cfg):
    fails = []
    for path in sorted(p for p in root.rglob("*.md") if not any(part.startswith(".") for part in p.relative_to(root).parts)):
        text = path.read_text()
        for m in FENCE.finditer(text):
            if m.group(1) == "python":
                try:
                    ast.parse(m.group(2))
                except SyntaxError as error:
                    line = text[: m.start()].count("\n") + 1 + (error.lineno or 1)
                    fails.append((f"{path.relative_to(root)}:{line}", f"python fence does not parse: {error.msg}"))
    for path in globbed(root, cfg.get("prompts", ["**/recipys.md"])):
        for m in FENCE.finditer(path.read_text()):
            if m.group(1) == "json":
                line = path.read_text()[: m.start()].count("\n") + 1
                fails.append((f"{path.relative_to(root)}:{line}", "a prompt-technique file holds a JSON fence; write the structure as CSV"))
    return fails


def spec_gate(root, rail):
    """Each numbered row of the spec table needs a ticket line citing `spec: <stem> row N` and a `command:`. Off without [spec_rows]."""
    cfg = rail.get("spec_rows")
    if not cfg:
        return []
    spec = root / cfg["file"]
    stem = spec.stem
    rows = [int(m.group(1)) for m in re.finditer(r"^\| (\d+) \|", spec.read_text(), re.M)]
    lines = [l for l in (root / cfg["tickets"]).read_text().splitlines() if l.startswith("- ")]
    fails = []
    for n in rows:
        cite = [l for l in lines if re.search(rf"spec: {re.escape(stem)} row {n}\b", l)]
        if not cite:
            fails.append((f"{spec.name} row {n}", "no ticket cites this spec row (spec: <file> row N): the spec has a target nothing can burn down"))
        elif not any("command:" in l for l in cite):
            fails.append((f"{spec.name} row {n}", "its ticket names no measuring command (command: ...)"))
    return fails


APPROVED = re.compile(r"(?m)^Approved: president, \d{4}-\d{2}-\d{2}$")


def releases_gate(root):
    """releases/v*/ holds president-approved, end-user deliveries only; `## Delivered` in releases/README.md lists them all."""
    index = root / "releases/README.md"
    if not index.is_file():
        return []
    listed = re.search(r"(?ms)^## Delivered\n(.*?)(?=^## |\Z)", index.read_text())
    listed = {(index.parent / t.split("#")[0]).resolve() for t in re.findall(r"\]\(([^)\s]+)\)", listed.group(1) if listed else "")}
    pages = {p.resolve() for p in root.glob("releases/v*/**/*.md")}
    name = lambda p: str(p.relative_to(root)) if p.is_relative_to(root) else str(p)
    fails = [(name(p), "lists " + p.name + " as delivered, but it is not an approved release page") for p in sorted(listed - pages)]
    for page in sorted(pages):
        text = page.read_text()
        if not APPROVED.search(text):
            fails.append((name(page), "no `Approved: president, YYYY-MM-DD` line: work in progress is not a delivery"))
        if "## What you can do" not in text:
            fails.append((name(page), "no `## What you can do` section for the end user"))
        if page not in listed:
            fails.append((name(page), "approved deliveries are listed under `## Delivered` in releases/README.md"))
    return fails


def check(root, gates=GATES):
    """{gate: [(where, what)]} for each gate asked."""
    root = Path(root).resolve()
    rail, cfg = project(root)
    runs = {"index": lambda: index_gate(root, rail, cfg) + releases_gate(root), "hygiene": lambda: hygiene_gate(root, rail, cfg),
            "prompts": lambda: prompts_gate(root, cfg), "spec": lambda: spec_gate(root, rail)}
    return {gate: runs[gate]() for gate in gates}


def main(argv=None):
    parser = argparse.ArgumentParser(description="Test the project's structured and indexed context; exit 1 when a gate is broken.")
    parser.add_argument("gates", nargs="*", choices=GATES + ("spec",), help="gates to run (default: all; spec runs when guardrail.toml has [spec_rows])")
    parser.add_argument("--root", default=str(HERE), help="the project root (default: this file's directory)")
    parser.add_argument("--json", action="store_true", help="print the verdict as JSON")
    args = parser.parse_args(argv)
    rail_spec = project(Path(args.root).resolve())[0].get("spec_rows")
    results = check(args.root, tuple(args.gates) or (GATES + ("spec",) if rail_spec else GATES))
    broken = any(results.values())
    if args.json:
        print(json.dumps({"ok": not broken, "gates": {g: [{"where": w, "what": m} for w, m in f] for g, f in results.items()}}, indent=2))
    else:
        for gate, fails in results.items():
            for where, what in fails:
                print(f"FAIL: {gate}: {where}: {what}")
            print(f"{'broken' if fails else 'ok'}: {gate}" + (f" · {len(fails)} problem(s)" if fails else ""))
            if gate == "index":
                for note in vendors_gate(Path(args.root).resolve())[1]:
                    print(f"note: {note}")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
