"""firing: one line each time a gate decides, in a file only that gate and session write. Merged when read."""
import json
import re
import time
from pathlib import Path


def log(gate, code, session, base=None):
    """Never raises: a gate's verdict must not depend on its log."""
    try:
        folder = Path(base or Path.home() / ".claude/gates") / gate
        folder.mkdir(parents=True, exist_ok=True)
        with open(folder / (re.sub(r"[^\w-]", "-", str(session or "git"))[:80] + ".jsonl"), "a") as out:
            out.write(json.dumps({"ts": time.time(), "decision": "refuse" if code else "allow"}) + "\n")
    except OSError:
        pass
