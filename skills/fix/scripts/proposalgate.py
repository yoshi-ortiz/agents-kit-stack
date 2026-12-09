"""proposalgate: the board changes only through the After state. PreToolUse hook on Edit, Write and NotebookEdit.

A runbook, a behavior table or the map layout is the owner's board. An agent proposes a change with
`python3 skills/suite/determdinistic/proposal.py propose "<what>" '<steps>'`, the owner ticks it in the app's After view, and only
then do the files change. A direct edit is refused with that command. A Bash write is not seen here; the gate stops the habit, not a determined bypass.
"""
import json
import sys
from pathlib import Path

GUARDED = ("context/behaviors.csv", "context/blocks.csv", "context/team.csv", "context/domains.csv", "context/casts.csv", "rail/runbooks.layout.csv", "rail/styles.csv")
TOOLS = ("Edit", "Write", "NotebookEdit")


def verdict(event, root):
    """The refusal reason, or '' when the edit may proceed."""
    if event.get("tool_name") not in TOOLS:
        return ""
    path = (event.get("tool_input") or {}).get("file_path", "")
    try:
        rel = Path(path).resolve().relative_to(Path(root).resolve()).as_posix()
    except ValueError:
        return ""
    if rel in GUARDED or (rel.startswith("skills/suite/") and rel.endswith(".md") and rel.count("/") == 2):  # a runbook; the app's own folder is code
        return (f"{rel} is the owner's board: propose the change, do not apply it. Run "
                "`python3 skills/suite/determdinistic/proposal.py propose \"<what it does>\" '<steps json>'`; the owner accepts it in the After view.")
    return ""


def main():
    event = json.load(sys.stdin)
    why = verdict(event, event.get("cwd") or ".")
    if why:
        print(why, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
