"""tankgate: a user-level gate on the Pro plan tank, as two Claude Code hooks.

  record  PostToolUse on `mcp__ccd_session_mgmt__get_usage`: writes the plan reading to ~/.claude/tank.json.
  gate    PreToolUse on `mcp__ccd_session__start_session` and `Agent`: past the critical percent a new session or
          subagent is refused; careful only warns and degrades, never freezes (exit 2, the reason goes to the model). With no reading from the last hour it asks
          for one, once per 10 minutes, so a session that cannot read the plan is never frozen.
Running work is never blocked. Thresholds: TANK_LEVELS (default 79,89,95, read as 80, 90 and 95) percent of the 5-hour or weekly limit.

One careful line serves the alerts, the gate, the status and `jump.py`: `careful()`, which is `TANK_CAREFUL` when set, else
the second `TANK_LEVELS` number, else 89. Every reading `record` receives is appended to `tank-ledger.jsonl` beside
`tank.json` (repeats and holds too), and `status` prints the same one-line state at every level from that reading, so a
shot's next move never rests on the model's reading of a percent. A reading older than an hour reads `unread`, never `ok`.

Alerts are events, never polling: each reading that `record` stores is read against three levels, alert (85), careful (89),
and critical (95). A window that rises to a higher level appends one line to the alert log
(`~/.claude/tank-alerts.log`) and exits 2, so the model reads the alert in the turn that took the reading. A level is
reported once; the window re-arms when it falls below 85. `TANK_LEVELS=85,89,95` overrides the numbers.
"""
import json
import os
import re
import sys
import threading
import time
from pathlib import Path

FILE = Path(os.environ.get("TANK_FILE", Path.home() / ".claude/tank.json"))
ALERTS = Path(os.environ.get("TANK_ALERTS", Path.home() / ".claude/tank-alerts.log"))
DEFAULT_LEVELS = (79, 89, 95)
SHOWN = {79: 80, 89: 90}  # the line the owner reads: a warning "at 80%" fires at 79, "at 90%" at 89, so the read lands first
NAMES = ("alert", "careful", "critical")
ADVICE = {"alert": "brief the owner once and prefer finishing open tickets to opening new ones",
          "careful": "drive carefully, never freeze: new sessions and subagents stay allowed; prefer the mid and small models, finish the open ticket, save the handoff and brief the reset time. Do learnings, docs and roadmap updates inline.",
          "critical": "hard stop on all new dispatch; commit immediately, save handoff and brief reset time. Still do inline, before stopping: learnings, docs and roadmap updates, and the QA note on what landed."}
FRESH = 3600
ASK_EVERY = 600


def parse(text):
    found = {}
    for label, pct in re.findall(r'"label"\s*:\s*"([^"]+)"[^{}]*?"percentUsed"\s*:\s*(\d+)', text):
        found["five" if label.lower().startswith("5") else "week" if label.lower().startswith("weekly") else label] = int(pct)
    plan = re.search(r'"plan"\s*:\s*"([A-Za-z0-9 ]+)"\s*,\s*"windows"', text)
    return {"plan": plan.group(1) if plan else "?", **{k: found[k] for k in ("five", "week") if k in found}}


def levels():
    """(alert, careful, critical): TANK_LEVELS (defaults 85,89,95), with TANK_CAREFUL replacing the careful number."""
    try:
        found = tuple(int(n) for n in os.environ.get("TANK_LEVELS", "79,89,95").split(","))
    except ValueError:
        found = ()
    if len(found) == 3:
        alert, careful_pct, critical = found
    elif len(found) == 2:
        alert, careful_pct, critical = found[0], found[1], max(found[1] + 6, 95)
    else:
        alert, careful_pct, critical = DEFAULT_LEVELS
    own = os.environ.get("TANK_CAREFUL", "")
    return (alert, int(own), critical) if own.isdigit() else (alert, careful_pct, critical)


def shown(pct):
    """The number the owner reads for a real line: 79 reads 80, 89 reads 90, any other line reads as itself."""
    return SHOWN.get(pct, pct)


def careful():
    return levels()[1]


def critical():
    return levels()[2]


def ledger():
    return Path(os.environ["TANK_LEDGER"]) if os.environ.get("TANK_LEDGER") else FILE.with_name("tank-ledger.jsonl")


def level(pct):
    """0 under alert (85), 1 alert (85), 2 careful (89), 3 critical (95)."""
    return sum(pct >= line for line in levels())


def alerts(reading, previous, now):
    """[(window, pct, name)] for each window that rose to a higher level than the last one reported."""
    found = []
    for key, name in (("five", "5-hour"), ("week", "weekly")):
        now_level = level(reading[key])
        if now_level > previous.get(key, 0):
            found.append((name, reading[key], NAMES[now_level - 1]))
    return found


def atomic_write(path, text):
    """Write via a per-thread temp file + os.replace so concurrent readers never see a truncated tank.json."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.tmp.{os.getpid()}.{threading.get_ident()}")
    tmp.write_text(text)
    os.replace(tmp, path)


def atomic_append(path, line):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(str(path), os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o644)
    try:
        os.write(fd, line.encode("utf-8"))
    finally:
        os.close(fd)


def subscription():
    """Desktop and CLI are separate subscriptions with separate 5-hour limits; the entrypoint says which one this session runs on."""
    return {"claude-desktop": "Desktop", "cli": "CLI"}.get(os.environ.get("CLAUDE_CODE_ENTRYPOINT", ""), "unknown")


def tank_log(payload):
    """`.harness/tanks.jsonl` of the session's folder (TANK_LOG overrides); None when neither is known."""
    if os.environ.get("TANK_LOG"):
        return Path(os.environ["TANK_LOG"])
    return Path(payload["cwd"]) / ".harness/tanks.jsonl" if payload.get("cwd") else None


def log_reading(payload, text, reading, now):
    """One line per reading: subscription, plan label, percents, reset time, session. Audit only; any failure is silent."""
    try:
        path = tank_log(payload)
        if path:
            resets = re.search(r'"resets[A-Za-z]*"\s*:\s*"([^"]+)"', text)
            path.parent.mkdir(parents=True, exist_ok=True)
            atomic_append(path, json.dumps({"ts": now, "subscription": subscription(), "label": reading["plan"], "five": reading["five"],
                                            "week": reading["week"], "resets": resets.group(1) if resets else "", "session": payload.get("session_id", "")}) + "\n")
    except Exception:
        pass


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
    log_reading(payload, text.replace('\\"', '"'), reading, now)
    top = max(level(reading["five"]), level(reading["week"]))
    atomic_append(ledger(), json.dumps({"ts": now, "five": reading["five"], "week": reading["week"], "plan": reading["plan"],
                                        "level": ("ok", *NAMES)[top], "careful": careful()}) + "\n")
    atomic_write(FILE, json.dumps({**reading, "ts": now, "asked": 0,
                                   "alerted": {k: level(reading[k]) for k in ("five", "week")}}))
    for window, pct, name in raised:
        line = f"tank {name} (line {shown(levels()[NAMES.index(name)])}%): {window} {pct}% of the {reading['plan']} plan; {ADVICE[name]}."
        atomic_append(ALERTS, f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(now))} {line}\n")
        print(line, file=err)
    return 2 if raised else 0


def gate(payload, now=None, err=sys.stderr):
    now = now or time.time()
    line = critical()  # careful warns and degrades, never freezes; only critical refuses new dispatch
    try:
        data = json.loads(FILE.read_text())
    except (OSError, ValueError):
        data = {}
    age = now - data.get("ts", 0)
    if data.get("ts") and age <= FRESH:
        hot = [f"{name} {data[k]}%" for k, name in (("five", "5-hour"), ("week", "weekly")) if data.get(k, 0) >= line]
        if hot and str(payload.get("tool_name", "")).endswith("start_session"):
            try:  # the quantum jump's own start: one replacement CEO, once (jump.allow_start); any error stays a refusal
                import jump
                if jump.allow_start(payload):
                    return 0
            except Exception:
                pass
        if hot:
            print(f"tank gate: the plan is past its critical line ({' and '.join(hot)}). Start no new session or subagent; "
                  "finish and commit the open work, save the handoff, and brief the reset time.", file=err)
            return 2
        return 0
    if now - data.get("asked", 0) < ASK_EVERY:
        return 0
    atomic_write(FILE, json.dumps({**data, "asked": now}))
    print("tank gate: no plan reading from the last hour. Call mcp__ccd_session_mgmt__get_usage once, then retry.", file=err)
    return 2


def status(now=None):
    """One line, from the last stored reading alone: ok, alert, careful or unread. Read-only."""
    now = now or time.time()
    try:
        data = json.loads(FILE.read_text())
    except (OSError, ValueError):
        data = {}
    if not data.get("ts") or now - data["ts"] > FRESH or "five" not in data or "week" not in data:
        return "tank unread: no plan reading from the last hour; call mcp__ccd_session_mgmt__get_usage once"
    reading = f"5-hour {data['five']}% · weekly {data['week']}%"
    top = max(level(data["five"]), level(data["week"]))
    if top == 3:
        return f"tank critical: {reading} (critical at {shown(critical())}): hard stop on new dispatch; commit, hand off and brief reset time"
    if top == 2:
        return f"tank careful: {reading} (careful at {shown(careful())}): drive carefully, never freeze; prefer cheaper models and save the handoff"
    return f"tank {('ok', 'alert')[top]}: {reading} (careful at {shown(careful())})" + ("; prefer finishing open tickets" if top else "")


def main(argv, stdin=sys.stdin):
    if argv[:1] == ["status"]:
        print(status())
        return 0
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
    if sys.argv[1:2] != ["gate"]:
        raise SystemExit(main(sys.argv[1:]))
    import io, firing
    raw = sys.stdin.read()
    code = main(sys.argv[1:], stdin=io.StringIO(raw))
    if code == 0:  # the one hook already registered on both start_session and Agent also holds the nesting depth
        try:
            import railgate
            code = railgate.nesting(json.loads(raw))
        except Exception:  # noqa: BLE001 - a broken nesting read never freezes a session
            code = 0
    try:
        session = json.loads(raw).get("session_id")
    except (ValueError, AttributeError):
        session = None
    if session:
        firing.log("tankgate", code, session)
    raise SystemExit(code)
