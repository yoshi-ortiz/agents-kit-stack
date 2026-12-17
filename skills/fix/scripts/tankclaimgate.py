"""tankclaimgate: block a reply that states a tank percent the stored plan reading does not back, once.

  python3 tankclaimgate.py < stop-event.json   Stop hook: prints {"decision":"block","reason":...}
A tank claim is `tank` within 40 characters of a percent. It passes only when ~/.claude/tank.json is under an hour old and
its 5-hour or weekly percent is within 2 of the claim. A number printed by a test is not a reading. Stdlib, no model.
"""
import json
import re
import sys
import time
from pathlib import Path

TANK = Path.home() / ".claude" / "tank.json"
CLAIM = re.compile(r"\btank\b[^.\n%]{0,40}?(\d{1,3})\s*%", re.I)


def verdict(event, tank=TANK):
    if event.get("stop_hook_active"):
        return ""
    claims = [int(n) for n in CLAIM.findall(event.get("last_assistant_message", ""))]
    if not claims:
        return ""
    try:
        r = json.loads(Path(tank).read_text())
        fresh = time.time() - r.get("ts", 0) < 3600
    except (OSError, ValueError):
        r, fresh = {}, False
    if fresh and all(any(abs(c - r.get(k, -99)) <= 2 for k in ("five", "week")) for c in claims):
        return ""
    return "tank percent claimed without a fresh plan reading: run `python3 skills/fix/scripts/tankgate.py status` and quote it, or drop the claim."


if __name__ == "__main__":
    why = verdict(json.load(sys.stdin))
    if why:
        print(json.dumps({"decision": "block", "reason": why}))
