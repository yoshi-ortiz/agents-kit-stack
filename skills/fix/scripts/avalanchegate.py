"""avalanchegate: audit only. With a spec in the project, a final reply over 120 words that names no artifact is logged as `avalanche`.

  python3 avalanchegate.py < stop-event.json   Stop hook: appends {session, verdict, words, ts} to .harness/gates/avalanchegate/audit.jsonl
A project has a spec when `spec/` or `GOAL.md` exists in its folder. An artifact is a path, a commit hash, a test result or a row id
(`CTX-1`, `model:Lap gate`). `prosegate.py` judges form (a long paragraph); this judges content (text without delivery). Never blocks.
"""
import json
import re
import sys
import time
from pathlib import Path

MAX = 120
ARTIFACT = re.compile(
    r"\b[\w.-]+/[\w./-]*\w\.\w+"                                  # a path with a directory and an extension
    r"|\b[\w-]+\.(?:md|py|toml|csv|json|jsonl|sh|tsx?|html)\b"    # a bare file name
    r"|\b(?=[0-9a-f]*\d)[0-9a-f]{7,40}\b"                         # a commit hash (7 to 40 hex, with a digit)
    r"|\b\d+ of \d+\b|\bRan \d+ tests?\b|\b\d+ (?:tests? )?pass(?:ed|es)?\b|\bFAILED\b"   # a test result
    r"|\b[A-Z]{2,6}-\d+\b|\b(?:model|rule|term|role|fence):[^\s,;.]+")                    # a row id
CODE = re.compile(r"```.*?```", re.S)


def has_spec(root):
    root = Path(root)
    return (root / "spec").is_dir() or (root / "GOAL.md").is_file()


def verdict(root, reply):
    """("avalanche" | "pass", word count)."""
    words = len(CODE.sub(" ", reply).split())
    if has_spec(root) and words > MAX and not ARTIFACT.search(reply):
        return "avalanche", words
    return "pass", words


def main(stdin=sys.stdin, out=sys.stdout):
    try:
        ev = json.load(stdin)
        root = ev.get("cwd") or "."
        v, n = verdict(root, ev.get("last_assistant_message", ""))
        log = Path(root) / ".harness/gates/avalanchegate/audit.jsonl"
        log.parent.mkdir(parents=True, exist_ok=True)
        with log.open("a") as f:
            f.write(json.dumps({"session": ev.get("session_id", ""), "verdict": v, "words": n, "ts": int(time.time())}) + "\n")
    except Exception:
        pass
    return 0  # audit: never blocks


if __name__ == "__main__":
    sys.exit(main())
