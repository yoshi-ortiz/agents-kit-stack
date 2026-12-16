"""receiptgate: refuse an owner brief or a delivery that claims a result without its receipt screenshot.

  brief     PreToolUse on `mcp__ccd_turn__wrap_up`: when the recap claims a live or delivered result and a receipt
            image from the last six hours exists, it needs a `SendUserFile` call since the previous brief.
  delivery  PreToolUse on `SendMessage` and `mcp__ccd_session_mgmt__send_message`: such a claim must name the
            receipt image path, so the receiving CEO can open it.
  attach    PreToolUse on `SendUserFile`: refuses a file already attached earlier in this transcript, so no screenshot
            is ever sent twice.
Receipt images are looked up only under `<cwd>/receipts/`; a campus whose `[receipts] dir` is elsewhere (this repo: `.harness/evals/receipts`)
is never gated. A refusal (exit 2) lists the images not yet attached. No claim, no new image, or every image already sent, passes.
"""
import json
import re
import sys
import time
from pathlib import Path

CLAIM = re.compile(r"\b(en vivo|live|recibo|receipt|entreg\w*|deliver\w*|funciona|works|quedó|landed|merged|mergeado)\b", re.I)
IMAGE = re.compile(r"\.(png|jpe?g|gif|webp)$", re.I)
# A delivery between sessions is gated only when it claims a finished result for a named ticket or commit: coaching
# and briefs that merely say "deliver" or "receipt" were refused four times in one CEO turn on 2026-12-02.
RESULT = re.compile(r"\b(en vivo|live|quedó|landed|merged|mergeado)\b", re.I)
SUBJECT = re.compile(r"\b[A-Z][A-Z0-9]*-\d+\b|\b[0-9a-f]{7,40}\b")
QUOTE = re.compile(r"[«\"“][^»\"”]{8,}[»\"”]")
WINDOW = 6 * 3600


def candidates(cwd, now):
    root = Path(cwd) / "receipts"
    if not root.is_dir():
        return []
    found = [p for p in root.rglob("*") if p.is_file() and IMAGE.search(p.name) and now - p.stat().st_mtime < WINDOW]
    return sorted(found, key=lambda p: -p.stat().st_mtime)[:3]


def sent_before(transcript, current=None):
    """Paths already attached with SendUserFile in this transcript, so a screenshot goes out once. `current` is the
    tool_use id being checked, which the transcript may already hold."""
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
            if part.get("type") == "tool_use" and part.get("name") == "SendUserFile" and (current is None or part.get("id") != current):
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
    if mode == "delivery" and not (RESULT.search(text) and SUBJECT.search(text)):
        return 0
    sent = sent_before(payload.get("transcript_path", ""))
    every = candidates(payload.get("cwd") or ".", now)
    images = [p for p in every if str(p.resolve()) not in sent]
    if not every:
        return 0
    names = ", ".join(str(p) for p in images)
    if mode == "brief" and images:  # only images never sent before are listed; a denied retry cannot loop
        print(f"receipt gate: this brief claims a result but attaches no screenshot. Open each receipt image with the "
              f"file reader, attach it with SendUserFile, then retry the brief: {names}", file=err)
        return 2
    if mode == "delivery" and images and not re.search(r"receipts/\S+\.(png|jpe?g|gif|webp)", text, re.I):
        print(f"receipt gate: this delivery claims a result but names no receipt image path. Add the path so the CEO "
              f"can open it: {names}", file=err)
        return 2
    if not QUOTE.search(text):  # the images are in order; now the words: what does the screenshot say?
        print("receipt gate: quote what the screenshot shows in «…» and say whether it meets the ticket's `visible:` "
              "line. A refusal, a non-answer, an empty state or a truncated prompt is slop: flag it and keep the "
              f"ticket open. Images: {', '.join(str(p) for p in images) or 'already attached'}", file=err)
        return 2
    return 0


def attach(payload, err=sys.stderr):
    files = [str(Path(f).resolve()) for f in (payload.get("tool_input") or {}).get("files", [])]
    done = sent_before(payload.get("transcript_path", ""), payload.get("tool_use_id"))
    again = [f for f in files if f in done]
    if again:
        print(f"receipt gate: already attached earlier in this session, do not send again: {', '.join(again)}", file=err)
        return 2
    return 0


def main(argv, stdin=sys.stdin):
    try:
        payload = json.load(stdin)
    except ValueError:
        return 0
    if argv and argv[0] == "attach":
        return attach(payload)
    return check(argv[0], payload) if argv and argv[0] in ("brief", "delivery") else 0


if __name__ == "__main__":
    import io, json, firing
    raw = sys.stdin.read()
    code = main(sys.argv[1:], stdin=io.StringIO(raw))
    try:
        session = json.loads(raw).get("session_id")
    except (ValueError, AttributeError):
        session = None
    if session and (sys.argv[1:2] in (["brief"], ["delivery"], ["attach"])):
        firing.log("receiptgate", code, session)
    raise SystemExit(code)
