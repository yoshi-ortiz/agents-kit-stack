"""facepalm: log each owner-named mistake in its own per-session file, count across sessions, and say when a rule is learned.

  python3 facepalm.py log SESSION "what happened" RULE   one line in .bigbang/facepalms/SESSION.jsonl (RULE is a learnings id, or none)
  python3 facepalm.py count                              merged on read: total, per rule, breaches (a rule broken twice), mistakes with no rule yet
A facepalm is learned when its rule exists in context/learnings.md. The same rule twice is a breach, not a second facepalm. Stdlib, no model.
"""
import csv
import io
import json
import re
import sys
import time
from pathlib import Path

MIN = 10  # events before a verdict can be anything but unproven, the cooking rule's floor


def rules(root):
    """The learnings ids, from the csv block of context/learnings.md."""
    text = Path(root, "context/learnings.md").read_text() if Path(root, "context/learnings.md").is_file() else ""
    block = re.search(r"```csv\n(.*?)```", text, re.S)
    return {r["id"] for r in csv.DictReader(io.StringIO(block.group(1)))} if block else set()


def log(root, session, what, rule="none"):
    folder = Path(root) / ".bigbang/facepalms"
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / f"{session}.jsonl").open("a") as f:  # one writer per file
        f.write(json.dumps({"what": what, "rule": rule, "ts": time.strftime("%Y-%m-%d"), "session": session}) + "\n")


def rows(root):
    out = []
    for f in sorted((Path(root) / ".bigbang/facepalms").glob("*.jsonl")):
        for line in f.read_text().splitlines():
            try:
                out.append(json.loads(line))
            except ValueError:
                continue
    return out


def count(root):
    known, data = rules(root), rows(root)
    by_rule = {}
    for r in data:
        if r.get("rule") in known:
            by_rule[r["rule"]] = by_rule.get(r["rule"], 0) + 1
    return {"total": len(data), "by_rule": by_rule, "breaches": sorted(k for k, n in by_rule.items() if n >= 2),
            "unruled": [r for r in data if r.get("rule") not in known]}


def verdict(c):
    """(unproven | learned | repeating, why): learned needs MIN facepalms, every one with a rule, and no rule broken twice."""
    if c["total"] < MIN:
        return "unproven", f"{c['total']} of the {MIN} facepalms a verdict needs"
    if c["unruled"]:
        return "unproven", f"{len(c['unruled'])} facepalms have no rule yet"
    if c["breaches"]:
        return "repeating", "rules broken more than once: " + ", ".join(c["breaches"])
    return "learned", f"{c['total']} facepalms, each with its own rule, none repeated"


def main(argv, root=Path(__file__).resolve().parents[3]):
    if argv[:1] == ["log"] and len(argv) >= 3:
        log(root, argv[1], argv[2], argv[3] if len(argv) > 3 else "none")
        return 0
    c = count(root)
    print(json.dumps({**c, "unruled": [r["what"] for r in c["unruled"]]}, indent=1))
    print("verdict:", *verdict(c))
    return 1 if c["breaches"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
