#!/usr/bin/env python3
"""Deterministic many-to-many slang -> term -> runbook -> gate lookup (DEL-4)."""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_CSV = ROOT / ".harness/links.csv"


def load(path=DEFAULT_CSV):
    with Path(path).open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def lookup(query, path=DEFAULT_CSV):
    q = query.strip().lower()
    return [r for r in load(path) if q in r["slang"].lower() or q in r["term"].lower()]


def check(root=ROOT, path=DEFAULT_CSV):
    root = Path(root)
    missing = []
    for i, r in enumerate(load(path), start=2):
        for col in ("runbook", "gate"):
            p = r[col].strip()
            if p and not (root / p).exists():
                missing.append(f"line {i}: missing {col} `{p}`")
    return missing


def main(argv):
    if argv[:1] == ["check"]:
        bad = check()
        for line in bad:
            print("FAIL:", line)
        print(f"links: ok ({len(load())} rows)" if not bad else f"links: {len(bad)} missing")
        return 1 if bad else 0
    if not argv:
        print("usage: slang_links.py check | <slang or term>")
        return 2
    rows = lookup(" ".join(argv))
    for r in rows:
        print(f"{r['slang']} -> {r['term']} | runbook: {r['runbook']} | gate: {r['gate']}")
    return 0 if rows else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
