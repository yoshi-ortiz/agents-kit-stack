"""babysitgate: a coaching message to a peer asks for an echo, or it is refused (owner facepalm, 2026-12-15).

PreToolUse hook on SendMessage and send_message. A message of 200+ characters must ask for the first step and its deciding check AND
order that step run in the same turn: asked for the echo alone, a peer replies with a plan and stops (owner, 2026-12-18: "cooking
babysitting is failing"). A note that says it asks no action and no reply passes. Refused with exit 2.
Short messages, other tools and unreadable input pass. The idle subscription stays advice (`coachmsg.py`): the app cannot always set it.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coachmsg  # noqa: E402

MIN = 200
RUN_NOW = __import__("re").compile(r"\brun it (?:in this turn|now)\b", __import__("re").I)
NO_ACTION = __import__("re").compile(r"\bno action and no reply\b", __import__("re").I)
CARD = __import__("re").compile(r"\b(?:propose|offer)\b[^.\n]{0,60}\b(?:card|genius|goldfish)\b|\bgenius card\b", __import__("re").I)
NEST = __import__("re").compile(r"\bnest\w*\b[^.\n]{0,40}\bgoldfish|\bgoldfish\b[^.\n]{0,40}\bnested\b", __import__("re").I)


def verdict(event):
    if event.get("tool_name") not in coachmsg.TOOLS:
        return ""
    text = str((event.get("tool_input") or {}).get("message", ""))
    if CARD.search(text):
        return ("Do not order a card: a goldfish a CTO starts on a turn you opened needs the owner's click. Leave the CTO be, "
                "or have the owner type the order in its chat once")
    if NEST.search(text):
        return "Do not order nesting: goldfishgate already enforces how the CTO starts goldfish, and nested goldfish show on the sidebar, not in ListAgents."
    if len(text) < MIN or NO_ACTION.search(text) or (coachmsg.ECHO.search(text) and RUN_NOW.search(text)):
        return ""
    return ("Babysit this peer: end with 'Reply with the first step you will run and its deciding check, then run it in this turn; "
            "stop only when the check has run.' An echo alone makes it answer with a plan and stop. An FYI says 'No action and no reply.'")


def main():
    try:
        why = verdict(json.load(sys.stdin))
    except Exception:
        return 0
    if why:
        print(why, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
