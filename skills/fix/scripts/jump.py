"""jump: the quantum jump cure as one decision, so the LAB acts on an event instead of judging a stalled chain by eye.

`python3 jump.py --cwd CAMPUS --open N [--idle MINUTES] [--now ISO] [--tank FILE] [--log FILE] [--record]
< list_sessions.json` reads the app's session listing and prints exactly one line:
  none: <why>   the chain is working, or no ticket is open: nothing to do
  wait: <why>   a jump is due but blocked (the owner is asked, the plan reading is unread, or one jumped within the
                hour): do not start anything. The careful tank does not block it: one replacement CEO starts no extra work
  jump: start_session initiation user_asked, context fresh, cwd CAMPUS, prompt `shot ROADMAP.md`, from the LAB session, never
                detached (the new CEO nests under the LAB)   exit 1
  breach: <CEO> is top-level, not under the LAB   printed first, for the campus's newest CEO when it was detached
  stranded: N live session(s) under the replaced CEO(s): …   the CTOs and goldfish to hand to the new CEO, by message
The chain is every live session in CAMPUS. It is stalled when none of them is working and the newest turn ended
`--idle` minutes ago (default 10). `--open` is the open-ticket count the LAB reads from `bigbang burndown`. The fresh
CEO gets that one prompt and nothing else; the earlier sessions are left alive, never archived. `--record` appends the
jump to the log (default ~/.claude/jumps.jsonl), which is also what enforces one jump per campus per hour and is the
one-use token `allow_start` checks. `--ordered` is the owner's own order: it skips the idle minutes and the owner-ask wait.
`--agent NAME --transcript FILE` then prints the watch (watch.py): dementia, pushback, sabotage, frustration and
patronizing findings with the quoted line, after the verdict and never changing it.
"""
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tankgate  # noqa: E402
import watch  # noqa: E402

IDLE = 10  # minutes without a turn before a stalled chain is a stall
HOUR = 3600
FRESH = 3600
TOKEN = 600  # seconds a recorded jump may start its one session
LOG = Path(os.environ.get("JUMP_LOG", Path.home() / ".claude/jumps.jsonl"))
TANK = Path(os.environ.get("TANK_FILE", Path.home() / ".claude/tank.json"))
PROMPT = "shot ROADMAP.md"


def when(text):
    return datetime.fromisoformat(text.replace("Z", "+00:00"))


def working(session):
    return bool(session.get("isRunning")) or session.get("state") in ("working", "running")


def decide(sessions, cwd, open_tickets, tank, now, jumps, idle=IDLE, ordered=False):
    """(verdict, why) with verdict none, wait or jump. `tank` is the tank.json dict or None, `jumps` the log rows.
    `ordered` is the owner's own order to jump: it skips the idle minutes and the owner-ask wait, never the hour or
    the unread plan. The careful tank never blocks a jump: a replacement CEO for a stalled chain starts no extra work."""
    chain = [s for s in sessions if s.get("cwd") == cwd and not s.get("isArchived") and s.get("live", True)]
    if not chain:
        return "none", "no live session in the campus: start the CEO the usual way"
    if open_tickets <= 0:
        return "none", "no open ticket: the Goliath is done"
    if any(working(s) for s in chain):
        return "none", "the chain is working"
    last = max(when(s["lastActivityAt"]) for s in chain)
    quiet = (now - last).total_seconds() / 60
    if quiet < idle and not ordered:
        return "none", f"the chain went quiet {quiet:.0f} min ago, under {idle}"
    if any(s.get("state") == "needs_input" for s in chain) and not ordered:
        return "wait", "a session asks the owner: answer it first"
    if not tank or now.timestamp() - tank.get("ts", 0) > FRESH:
        return "wait", "no plan reading from the last hour: call get_usage once, then decide again"
    if any(j.get("cwd") == cwd and now.timestamp() - j.get("ts", 0) < HOUR for j in jumps):
        return "wait", "this campus jumped within the hour: judge that CEO's first turns first"
    careful = max(tank.get("five", 0), tank.get("week", 0)) >= tankgate.careful()
    note = (f" · careful: tank at {max(tank.get('five', 0), tank.get('week', 0))}%, so this one replacement CEO only: "
            "no new CTO or goldfish until the reset") if careful else ""
    return "jump", f"stalled {quiet:.0f} min with {open_tickets} ticket(s) open{note}"


def allow_start(payload, log=None, now=None):
    """True once for a `start_session` that is the jump's own: the prompt is `shot ROADMAP.md`, the cwd is a campus
    `jump.py --record` logged in the last ten minutes, and that row is unused. The tank gate asks this past the careful
    line, so the one session a quantum jump starts is never the one the tank refuses; anything else stays refused."""
    call = payload.get("tool_input") or {}
    if not str(payload.get("tool_name", "")).endswith("start_session") or str(call.get("prompt", "")).strip() != PROMPT:
        return False
    log, now = Path(log or LOG), now or time.time()
    rows = read_jsonl(log)
    for i in range(len(rows) - 1, -1, -1):
        row = rows[i]
        if row.get("cwd") == call.get("cwd") and not row.get("used") and 0 <= now - row.get("ts", 0) <= TOKEN:
            rows[i] = {**row, "used": True}
            log.write_text("".join(json.dumps(r) + "\n" for r in rows))
            return True
    return False


def nesting_breaches(sessions, cwd=None):
    """Lines naming the campus's newest CEO when it is top-level while a LAB session lives. The hierarchy is LAB, CEO,
    CTO, goldfish: `start_session` nests the new CEO under the LAB that starts it, and detaching it breaks the reports
    that follow the nesting. Older CEOs are the earlier chain and stay as they are."""
    live = [s for s in sessions if s.get("sessionId") and s.get("live", True) and not s.get("isArchived")]
    labs = [s for s in live if str(s.get("title", "")).upper().startswith("LAB")]
    ceos = [s for s in live if str(s.get("title", "")).upper().startswith("CEO") and (cwd is None or s.get("cwd") == cwd)]
    if not labs or not ceos:
        return []
    newest = max(ceos, key=lambda s: s.get("startedAt") or s.get("createdAt") or s.get("lastActivityAt") or "")
    lab = max(labs, key=lambda s: s.get("lastActivityAt") or "")
    if newest.get("nestedUnder"):
        return []
    return [f"breach: CEO {newest.get('name') or newest['sessionId']} is top-level, not under the LAB {lab.get('name') or lab['sessionId']}: "
            "nest it under the LAB (drag its row) and never detach a CEO; the reports follow the nesting"]


def stranded(sessions, cwd):
    """One line naming the live sessions nested under the campus's CEOs: they keep their work and their reports, and
    they report to the replaced CEO unless the jump hands them to the new one. Empty when none."""
    live = {s["sessionId"]: s for s in sessions if s.get("sessionId") and s.get("live", True) and not s.get("isArchived")}
    roots = [s["sessionId"] for s in live.values() if s.get("cwd") == cwd and str(s.get("title", "")).upper().startswith("CEO")]
    found, frontier = [], roots
    while frontier:
        frontier = [c["sessionId"] for c in live.values() if c.get("nestedUnder") in frontier and c["sessionId"] not in found]
        found += frontier
    if not found:
        return ""
    names = ", ".join(f"{live[i].get('name') or i} ({live[i].get('state', '?')})" for i in found)
    return (f"stranded: {len(found)} live session(s) under the replaced CEO(s): {names}. After the start, send each ONE message "
            "to report to the new CEO's session id, never to the LAB, and send the new CEO this roster")


def read_jsonl(path):
    try:
        return [json.loads(l) for l in Path(path).read_text().splitlines() if l.strip()]
    except (OSError, ValueError):
        return []


def main(argv, stdin=sys.stdin, out=print):
    opts = {"--agent": "", "--transcript": "", "--idle": str(IDLE), "--tank": str(TANK), "--log": str(LOG)}
    flags = {"--record": False, "--ordered": False}
    i = 0
    while i < len(argv):
        if argv[i] in flags:
            flags[argv[i]] = True
        elif argv[i] in ("--cwd", "--open", "--now", *opts):
            opts[argv[i]] = argv[i + 1] if i + 1 < len(argv) else ""
            i += 1
        i += 1
    if "--cwd" not in opts or "--open" not in opts:
        out("usage: jump.py --cwd CAMPUS --open N [--idle MIN] [--now ISO] [--tank FILE] [--log FILE] [--agent NAME --transcript FILE] [--ordered] [--record] < list_sessions.json")
        return 2
    now = when(opts["--now"]) if opts.get("--now") else datetime.now(timezone.utc)
    tank = None
    try:
        tank = json.loads(Path(opts["--tank"]).read_text())
    except (OSError, ValueError):
        pass
    raw = stdin.read()
    sessions = json.loads(raw) if raw.strip() else []
    for line in nesting_breaches(sessions, opts["--cwd"]):
        out(line)
    roster = stranded(sessions, opts["--cwd"])
    if roster:
        out(roster)
    verdict, why = decide(sessions, opts["--cwd"], int(opts["--open"]), tank, now,
                          read_jsonl(opts["--log"]), int(opts["--idle"]), flags["--ordered"])
    if verdict != "jump":
        out(f"{verdict}: {why}")
    else:
        out(f"jump: start_session initiation user_asked, context fresh, cwd {opts['--cwd']}, prompt `{PROMPT}`, from this LAB session, in the campus folder, never detached (the CEO nests under the LAB) · {why}")
        if flags["--record"]:
            with open(opts["--log"], "a") as log:
                log.write(json.dumps({"ts": now.timestamp(), "cwd": opts["--cwd"], "why": why}) + "\n")
    if opts["--agent"] and opts["--transcript"]:
        for line in watch.report(opts["--agent"], opts["--transcript"]):
            out(line)
    return 1 if verdict == "jump" else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
