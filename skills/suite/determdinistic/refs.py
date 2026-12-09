#!/usr/bin/env python3
"""Every place that points at something by its key, and a check that none points at nothing.

  refs.py            lists dangling pointers in this repo
"""
import csv
import io
import sys
from pathlib import Path

import runbooks as rb


def rows(root, rel):
    p = Path(root) / rel
    return list(csv.DictReader(io.StringIO(p.read_text()))) if p.is_file() else []


def dangling(root):
    root = Path(root)
    files = [rb.parse(p, p.relative_to(root).as_posix()) for p in rb.sources(root)]
    books = {f["slug"] for f in files}
    methods = {f"{f['slug']}--{m['slug']}" for f in files for m in f["methods"]}
    behaviors, blocks = rows(root, "context/behaviors.csv"), rows(root, "context/blocks.csv")
    domains, team, arch = rows(root, "context/domains.csv"), rows(root, "context/team.csv"), rows(root, "context/architecture.csv")
    layout = rows(root, "rail/runbooks.layout.csv")
    import behaviors as facts
    ids = {r["id"] for r in blocks}
    cards = {r["group"] for r in behaviors} | {r["sector"] for r in domains} | {"role:" + r["role"] for r in team} | {"block:" + i for i in ids} | set(facts.KIT_GROUPS)
    shapes = {"shape:" + r["key"] for r in layout if r["kind"] in ("section", "note", "ink")}
    out = [f"behavior {r['id']} -> method {r['method']}" for r in behaviors if r.get("method") and r["method"] not in methods]
    out += [f"block {r['id']} -> {t}" for r in blocks for t in r["to"].split() if t not in (methods if "--" in t else ids)]
    out += [f"position of {r['key']}" for r in layout if r["kind"] == "card" and r["key"] not in cards]
    painted = shapes | {"r:" + b for b in books} | {"card:" + c for c in cards} | {"block:" + i for i in ids}
    out += [f"color of {r['key']}" for r in layout if r["kind"] == "color" and r["key"] not in painted]
    out += [f"role {r['role']} -> under {r['under']}" for r in team if r["under"] and r["under"] not in {t["role"] for t in team}]
    out += [f"home line of missing group {r['group']}" for r in arch if r["group"] != "Team" and r["group"] not in cards]
    return out


if __name__ == "__main__":
    found = dangling(Path(__file__).resolve().parents[3])
    print("\n".join(found) or "ok: nothing dangles")
    sys.exit(1 if found else 0)
