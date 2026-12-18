"""pickup: for each frozen session, print its last handed-off Goliath and next step from .harness/handoff.md, or `missing`. Reads only.

  python3 pickup.py [PROJECTS_DIR]     default ~/.claude/projects (as frozen.py)
A shift's end writes one line in the handoff: `Shift <id8>: Goliath: <text> | Next: <text> | Check: <text>`.
A frozen session with no such line prints `missing`: its pick-up starts from the handoff's one Goliath line and a transcript read."""
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import frozen  # noqa: E402

HANDOFF = Path(__file__).resolve().parents[3] / ".harness/handoff.md"
LINE = re.compile(r"(?m)^Shift (\w{8})\w*: Goliath: (.+?) \| Next: (.+?)(?: \| Check: .+)?$")


def check(projects, handoff=HANDOFF):
    text = Path(handoff).read_text() if Path(handoff).is_file() else ""
    held = {m[1]: (m[2].strip(), m[3].strip()) for m in LINE.finditer(text)}
    return [(r["session"][:8], *held.get(r["session"][:8], ("missing", "missing"))) for r in frozen.scan(projects)]


if __name__ == "__main__":
    for sid, goal, nxt in check(sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/.claude/projects")):
        print(f"{sid}  goal: {goal}  next: {nxt}")
