"""goldfishgate: a starter runs at most one goldfish above Haiku at a time (owner, 2026-12-11: the Pro plan is shared by every campus).

PreToolUse hook on `mcp__ccd_session__start_session`. A goldfish is a start at effort low, or one titled Genius, Goldfish, SWE or SME.
Exit 2 refuses it when it names no model (an inherited model is mid or higher), when a Haiku one is below effort high (owner), or when it is above Haiku and an earlier one is still open.
Open is read from the starter's own transcript, so no state is shared between sessions. It closes when its report arrives, when the
starter stops or archives it or moves it to Haiku, or after STALE seconds. Any read error allows the call. Stdlib.
"""
import json
import re
import sys
import time
from datetime import datetime

SMALL = ("haiku", "luna", "flash")
TITLE = re.compile(r"^\W*(genius|goldfish|swe|sme)\b", re.I)
REPORT = ("side-sessions-event", "cross-session-message", "task-notification")
CHILD = re.compile(r"session_id: (local_[0-9a-f-]+)")
STALE = 45 * 60


def goldfish(call):
    return str(call.get("effort", "")).lower() == "low" or bool(TITLE.search(str(call.get("title", ""))))


def small(model):
    return any(n in str(model or "").lower() for n in SMALL)


def stamp(record):
    try:
        return datetime.fromisoformat(str(record.get("timestamp", "")).replace("Z", "+00:00")).timestamp()
    except ValueError:
        return None


def open_goldfish(lines, current=None, now=None):
    """Titles of the goldfish above Haiku this transcript started and has not seen end."""
    now = now or time.time()
    found, child = {}, {}  # tool_use id -> (title, started); session id -> tool_use id
    for line in lines:
        try:
            record = json.loads(line)
        except ValueError:
            continue
        content = (record.get("message") or {}).get("content")
        blocks = [b for b in content if isinstance(b, dict)] if isinstance(content, list) else []
        results = [b for b in blocks if b.get("type") == "tool_result"]
        for b in blocks:
            if b.get("type") != "tool_use":
                continue
            name, call = str(b.get("name", "")), b.get("input") or {}
            if name.endswith("start_session") and b.get("id") != current and goldfish(call) and not small(call.get("model")):
                found[b["id"]] = (call.get("title") or "?", stamp(record) or now)
            elif name.endswith(("stop_session", "archive_session")) or (name.endswith("set_session_model") and small(call.get("model"))):
                found.pop(child.get(call.get("session_id")), None)
        for b in results:
            use = b.get("tool_use_id")
            if use in found:
                started = CHILD.search(json.dumps(b.get("content")))
                if b.get("is_error") or not started:
                    found.pop(use)  # refused or never started
                else:
                    child[started.group(1)] = use
        if record.get("type") != "assistant" and not results and any(mark in line for mark in REPORT):
            for session, use in child.items():
                if session in line:
                    found.pop(use, None)
    return [title for title, started in found.values() if now - started < STALE]


def gate(payload, err=sys.stderr, now=None):
    call = payload.get("tool_input") or {}
    if not str(payload.get("tool_name", "")).endswith("start_session") or not goldfish(call):
        return 0
    if "haiku" in str(call.get("model", "")).lower() and call.get("effort") != "high":
        print("goldfish gate: a Haiku goldfish runs at effort high on this vendor.", file=err)
        return 2
    if small(call.get("model")):
        return 0
    if not call.get("model"):
        print("goldfish gate: name the model. An inherited model is mid or higher; use claude-haiku-5-5 unless this is your one Sonnet goldfish.", file=err)
        return 2
    try:
        with open(payload["transcript_path"], errors="ignore") as f:
            busy = open_goldfish(f, payload.get("tool_use_id"), now)
    except (KeyError, OSError):
        return 0
    if busy:
        print(f'goldfish gate: "{busy[0]}" is still open above Haiku. One at a time: start this one with model claude-haiku-5-5, or wait for its report.', file=err)
        return 2
    return 0


if __name__ == "__main__":
    try:
        sys.exit(gate(json.load(sys.stdin)))
    except Exception:  # noqa: BLE001 - a broken read never freezes a session
        sys.exit(0)
