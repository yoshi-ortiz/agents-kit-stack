"""receiptgate: refuse an owner brief or a delivery that claims a result without its receipt screenshot.

  brief     PreToolUse on `mcp__ccd_turn__wrap_up`: when the recap claims a live or delivered result and a receipt
            image from the last six hours exists, it needs a `SendUserFile` call since the previous brief.
  delivery  PreToolUse on `SendMessage` and `mcp__ccd_session_mgmt__send_message`: such a claim must name the
            receipt image path, so the receiving CEO can open it.
A refusal (exit 2) lists the images not yet attached. No claim, no new image, or every image already sent, passes.
"""
import json
import re
import sys
import time
from pathlib import Path

CLAIM = re.compile(r"\b(en vivo|live|recibo|receipt|entreg\w*|deliver\w*|funciona|works|quedó|landed|merged|mergeado)\b", re.I)
IMAGE = re.compile(r"\.(png|jpe?g|gif|webp)$", re.I)
WINDOW = 6 * 3600


def candidates(cwd, now):
    root = Path(cwd) / "receipts"
    if not root.is_dir():
        return []
    found = [p for p in root.rglob("*") if p.is_file() and IMAGE.search(p.name) and now - p.stat().st_mtime < WINDOW]
    return sorted(found, key=lambda p: -p.stat().st_mtime)[:3]


def sent_before(transcript):
    """Paths already attached with SendUserFile anywhere in this transcript, so a screenshot goes out once."""
    done = set()
    try:
        lines = Path(transcript).read_text(errors="ignore").splitlines()
    except OSError:
        return done
    for line in lines:
        try:
            row = json.loads(line)
        except ValueError:
            continue
        content = (row.get("message") or {}).get("content")
        for part in content if isinstance(content, list) else []:
            if part.get("type") == "tool_use" and part.get("name") == "SendUserFile":
                done.update(str(Path(f).resolve()) for f in (part.get("input") or {}).get("files", []))
    return done


def attached_since_last_brief(transcript):
    count = 0
    try:
        lines = Path(transcript).read_text(errors="ignore").splitlines()
    except OSError:
        return 0
    for line in lines:
        try:
            row = json.loads(line)
        except ValueError:
            continue
        content = (row.get("message") or {}).get("content")
        for part in content if isinstance(content, list) else []:
            if part.get("type") == "tool_use":
                if part.get("name") == "SendUserFile":
                    count += 1
                elif str(part.get("name", "")).endswith("wrap_up"):
                    count = 0
    return count


def text_of(tool_input):
    return " ".join(str(tool_input.get(k, "")) for k in ("recap", "ask", "message", "summary"))


def check(mode, payload, now=None, err=sys.stderr):
    now = now or time.time()
    text = text_of(payload.get("tool_input") or {})
    if not CLAIM.search(text):
        return 0
    sent = sent_before(payload.get("transcript_path", ""))
    images = [p for p in candidates(payload.get("cwd") or ".", now) if str(p.resolve()) not in sent]
    if not images:
        return 0
    names = ", ".join(str(p) for p in images)
    if mode == "brief" and not attached_since_last_brief(payload.get("transcript_path", "")):  # new images only
        print(f"receipt gate: this brief claims a result but attaches no screenshot. Open each receipt image with the "
              f"file reader, attach it with SendUserFile, then retry the brief: {names}", file=err)
        return 2
    if mode == "delivery" and not re.search(r"receipts/\S+\.(png|jpe?g|gif|webp)", text, re.I):
        print(f"receipt gate: this delivery claims a result but names no receipt image path. Add the path so the CEO "
              f"can open it: {names}", file=err)
        return 2
    return 0


def main(argv, stdin=sys.stdin):
    try:
        payload = json.load(stdin)
    except ValueError:
        return 0
    return check(argv[0], payload) if argv and argv[0] in ("brief", "delivery") else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
