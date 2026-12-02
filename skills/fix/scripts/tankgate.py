"""tankgate: a user-level gate on the Pro plan tank, as two Claude Code hooks.

  record  PostToolUse on `mcp__ccd_session_mgmt__get_usage`: writes the plan reading to ~/.claude/tank.json.
  gate    PreToolUse on `mcp__ccd_session__start_session` and `Agent`: past the careful percent a new session or
          subagent is refused (exit 2, the reason goes to the model). With no reading from the last hour it asks
          for one, once per 10 minutes, so a session that cannot read the plan is never frozen.
Running work is never blocked. Thresholds: TANK_CAREFUL (default 88) percent of the 5-hour or weekly limit.
"""
import json
import os
import re
import sys
import time
from pathlib import Path

FILE = Path(os.environ.get("TANK_FILE", Path.home() / ".claude/tank.json"))
FRESH = 3600
ASK_EVERY = 600


def parse(text):
    found = {}
    for label, pct in re.findall(r'"label"\s*:\s*"([^"]+)"[^{}]*?"percentUsed"\s*:\s*(\d+)', text):
        found["five" if label.lower().startswith("5") else "week" if label.lower().startswith("weekly") else label] = int(pct)
    plan = re.search(r'"plan"\s*:\s*"([A-Za-z0-9 ]+)"\s*,\s*"windows"', text)
    return {"plan": plan.group(1) if plan else "?", **{k: found[k] for k in ("five", "week") if k in found}}


def record(payload, now=None):
    text = json.dumps(payload.get("tool_response", payload))
    reading = parse(text.replace('\\"', '"'))
    if "five" not in reading or "week" not in reading:
        return 0
    FILE.write_text(json.dumps({**reading, "ts": now or time.time(), "asked": 0}))
    return 0


def gate(payload, now=None, err=sys.stderr):
    now = now or time.time()
    careful = int(os.environ.get("TANK_CAREFUL", "88"))
    try:
        data = json.loads(FILE.read_text())
    except (OSError, ValueError):
        data = {}
    age = now - data.get("ts", 0)
    if data.get("ts") and age <= FRESH:
        hot = [f"{name} {data[k]}%" for k, name in (("five", "5-hour"), ("week", "weekly")) if data.get(k, 0) >= careful]
        if hot:
            print(f"tank gate: the plan is past its careful line ({' and '.join(hot)}). Start no new session or subagent; "
                  "finish and commit the open work, save the handoff, and brief the reset time.", file=err)
            return 2
        return 0
    if now - data.get("asked", 0) < ASK_EVERY:
        return 0
    FILE.write_text(json.dumps({**data, "asked": now}))
    print("tank gate: no plan reading from the last hour. Call mcp__ccd_session_mgmt__get_usage once, then retry.", file=err)
    return 2


def main(argv, stdin=sys.stdin):
    try:
        payload = json.load(stdin)
    except ValueError:
        return 0
    if argv[:1] == ["record"]:
        return record(payload)
    if argv[:1] == ["gate"]:
        return gate(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
