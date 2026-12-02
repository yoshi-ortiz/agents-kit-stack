"""tankgate: a user-level gate on the Pro plan tank, as two Claude Code hooks.

  record  PostToolUse on `mcp__ccd_session_mgmt__get_usage`: writes the plan reading to ~/.claude/tank.json.
  gate    PreToolUse on `mcp__ccd_session__start_session` and `Agent`: past the careful percent a new session or
          subagent is refused (exit 2, the reason goes to the model). With no reading from the last hour it asks
          for one, once per 10 minutes, so a session that cannot read the plan is never frozen.
Running work is never blocked. Thresholds: TANK_CAREFUL (default 88) percent of the 5-hour or weekly limit.

Alerts are events, never polling: each reading that `record` stores is read against two levels, alert (80) and
careful (88). A window that rises to a higher level appends one line to the alert log
(`~/.claude/tank-alerts.log`) and exits 2, so the model reads the alert in the turn that took the reading. A level is
reported once; the window re-arms when it falls below 80. `TANK_LEVELS=80,88` overrides the numbers.
"""
import json
import os
import re
import sys
import time
from pathlib import Path

FILE = Path(os.environ.get("TANK_FILE", Path.home() / ".claude/tank.json"))
ALERTS = Path(os.environ.get("TANK_ALERTS", Path.home() / ".claude/tank-alerts.log"))
NAMES = ("alert", "careful")
ADVICE = {"alert": "brief the owner once and prefer finishing open tickets to opening new ones",
          "careful": "new sessions and subagents are refused; finish the open ticket, save the handoff and brief the reset time"}
FRESH = 3600
ASK_EVERY = 600


def parse(text):
    found = {}
    for label, pct in re.findall(r'"label"\s*:\s*"([^"]+)"[^{}]*?"percentUsed"\s*:\s*(\d+)', text):
        found["five" if label.lower().startswith("5") else "week" if label.lower().startswith("weekly") else label] = int(pct)
    plan = re.search(r'"plan"\s*:\s*"([A-Za-z0-9 ]+)"\s*,\s*"windows"', text)
    return {"plan": plan.group(1) if plan else "?", **{k: found[k] for k in ("five", "week") if k in found}}


def levels():
    try:
        found = tuple(int(n) for n in os.environ.get("TANK_LEVELS", "80,88").split(","))
    except ValueError:
        found = ()
    return found if len(found) == 2 else (80, 88)


def level(pct):
    """0 under the alert line, else 1 alert, 2 careful."""
    return sum(pct >= line for line in levels())


def alerts(reading, previous, now):
    """[(window, pct, name)] for each window that rose to a higher level than the last one reported."""
    found = []
    for key, name in (("five", "5-hour"), ("week", "weekly")):
        now_level = level(reading[key])
        if now_level > previous.get(key, 0):
            found.append((name, reading[key], NAMES[now_level - 1]))
    return found


def record(payload, now=None, err=sys.stderr):
    text = json.dumps(payload.get("tool_response", payload))
    reading = parse(text.replace('\\"', '"'))
    if "five" not in reading or "week" not in reading:
        return 0
    now = now or time.time()
    try:
        previous = json.loads(FILE.read_text()).get("alerted", {})
    except (OSError, ValueError):
        previous = {}
    raised = alerts(reading, previous, now)
    FILE.write_text(json.dumps({**reading, "ts": now, "asked": 0,
                                "alerted": {k: level(reading[k]) for k in ("five", "week")}}))
    for window, pct, name in raised:
        line = f"tank {name}: {window} {pct}% of the {reading['plan']} plan; {ADVICE[name]}."
        with ALERTS.open("a") as log:
            log.write(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(now))} {line}\n")
        print(line, file=err)
    return 2 if raised else 0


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
