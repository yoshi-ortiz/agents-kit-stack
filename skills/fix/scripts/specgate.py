"""specgate: design findings given only in chat are lost. Stop hook, blocks once.

A session that ran a design command (architect, spec) and now replies with a table, in a turn that wrote no file, is held.
Stdlib, no model. A design told in plain prose passes.
"""
import json
import re
import sys
from pathlib import Path

DESIGN = re.compile(r"<command-name>/[\w:-]*(architect|spec)[\w:-]*</command-name>")
TABLE = re.compile(r"^\|(\s*:?-{3,}:?\s*\|)+\s*$", re.M)
WRITES = ("Write", "Edit", "NotebookEdit")


def why(event):
    """The reason to block this Stop, or ''."""
    if event.get("stop_hook_active") or not TABLE.search(event.get("last_assistant_message") or ""):
        return ""
    designed = wrote = False
    for line in Path(event.get("transcript_path") or "").read_text(errors="ignore").splitlines():
        try:
            row = json.loads(line)
        except ValueError:
            continue
        content = (row.get("message") or {}).get("content")
        blocks = [b for b in content if isinstance(b, dict)] if isinstance(content, list) else []
        if row.get("type") == "user" and not row.get("isMeta"):
            text = content if isinstance(content, str) else " ".join(b.get("text", "") for b in blocks if b.get("type") == "text")
            if text.strip():  # a new prompt starts a new turn; tool results do not
                wrote = False
                designed = designed or bool(DESIGN.search(text))
        elif any(b.get("type") == "tool_use" and b.get("name") in WRITES for b in blocks):
            wrote = True
    if designed and not wrote:
        return "These design findings are only in chat. Write them to a spec file (mark it draft), then reply with its path."
    return ""


if __name__ == "__main__":
    try:
        reason = why(json.load(sys.stdin))
    except Exception:
        reason = ""  # a read error never holds a reply
    if reason:
        print(json.dumps({"decision": "block", "reason": reason}))
