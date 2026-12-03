"""jump: the quantum jump cure as one decision, so the LAB acts on an event instead of judging a stalled chain by eye.

`python3 jump.py --cwd CAMPUS --open N [--idle MINUTES] [--now ISO] [--tank FILE] [--log FILE] [--record]
< list_sessions.json` reads the app's session listing and prints exactly one line:
  none: <why>   the chain is working, or no ticket is open: nothing to do
  wait: <why>   a jump is due but blocked (the owner is asked, the tank is at the careful level or unread, or one
                jumped within the hour): do not start anything
  jump: start_session initiation user_asked, context fresh, cwd CAMPUS, prompt `shot ROADMAP.md`, then detach_session
                the new id and file it in its campus section   exit 1
  breach: <CEO> sits under <session>, not its campus   printed first, once per CEO nested under a session of another folder
The chain is every live session in CAMPUS. It is stalled when none of them is working and the newest turn ended
`--idle` minutes ago (default 10). `--open` is the open-ticket count the LAB reads from `bigbang burndown`. The fresh
CEO gets that one prompt and nothing else; the earlier sessions are left alive, never archived. `--record` appends the
jump to the log (default ~/.claude/jumps.jsonl), which is also what enforces one jump per campus per hour.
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
import watch  # noqa: E402

IDLE = 10  # minutes without a turn before a stalled chain is a stall
HOUR = 3600
CAREFUL = int(os.environ.get("TANK_CAREFUL", "88"))  # percent of the 5-hour or weekly plan: the tank gate's own knob, one name for both
FRESH = 3600
LOG = Path(os.environ.get("JUMP_LOG", Path.home() / ".claude/jumps.jsonl"))
TANK = Path(os.environ.get("TANK_FILE", Path.home() / ".claude/tank.json"))
PROMPT = "shot ROADMAP.md"


def when(text):
    return datetime.fromisoformat(text.replace("Z", "+00:00"))


def working(session):
    return bool(session.get("isRunning")) or session.get("state") in ("working", "running")


def decide(sessions, cwd, open_tickets, tank, now, jumps, idle=IDLE):
    """(verdict, why) with verdict none, wait or jump. `tank` is the tank.json dict or None, `jumps` the log rows."""
    chain = [s for s in sessions if s.get("cwd") == cwd and not s.get("isArchived") and s.get("live", True)]
    if not chain:
        return "none", "no live session in the campus: start the CEO the usual way"
    if open_tickets <= 0:
        return "none", "no open ticket: the Goliath is done"
    if any(working(s) for s in chain):
        return "none", "the chain is working"
    last = max(when(s["lastActivityAt"]) for s in chain)
    quiet = (now - last).total_seconds() / 60
    if quiet < idle:
        return "none", f"the chain went quiet {quiet:.0f} min ago, under {idle}"
    if any(s.get("state") == "needs_input" for s in chain):
        return "wait", "a session asks the owner: answer it first"
    if not tank or now.timestamp() - tank.get("ts", 0) > FRESH:
        return "wait", "no plan reading from the last hour: call get_usage once, then decide again"
    if max(tank.get("five", 0), tank.get("week", 0)) >= CAREFUL:
        return "wait", f"the tank is at the careful level ({CAREFUL}%, the gate's TANK_CAREFUL): finish by hand, do not start a session"
    if any(j.get("cwd") == cwd and now.timestamp() - j.get("ts", 0) < HOUR for j in jumps):
        return "wait", "this campus jumped within the hour: judge that CEO's first turns first"
    return "jump", f"stalled {quiet:.0f} min with {open_tickets} ticket(s) open"


def nesting_breaches(sessions):
    """Lines naming each CEO session nested under a session of another folder. `start_session` makes the new session a
    child of its starter, so a CEO the LAB starts sits under the LAB until it is detached and filed in its campus."""
    by_id = {s.get("sessionId"): s for s in sessions if s.get("sessionId")}
    lines = []
    for s in sessions:
        parent = by_id.get(s.get("nestedUnder"))
        if parent and str(s.get("title", "")).upper().startswith("CEO") and parent.get("cwd") != s.get("cwd"):
            lines.append(f"breach: CEO {s.get('name') or s['sessionId']} sits under {parent.get('name') or parent['sessionId']} "
                         f"({parent.get('cwd')}), not its campus: detach_session {s['sessionId']}, then move it to the "
                         f"{Path(s.get('cwd', '')).name} section")
    return lines


def read_jsonl(path):
    try:
        return [json.loads(l) for l in Path(path).read_text().splitlines() if l.strip()]
    except (OSError, ValueError):
        return []


def main(argv, stdin=sys.stdin, out=print):
    opts = {"--agent": "", "--transcript": "", "--idle": str(IDLE), "--tank": str(TANK), "--log": str(LOG)}
    flags = {"--record": False}
    i = 0
    while i < len(argv):
        if argv[i] in flags:
            flags[argv[i]] = True
        elif argv[i] in ("--cwd", "--open", "--now", *opts):
            opts[argv[i]] = argv[i + 1] if i + 1 < len(argv) else ""
            i += 1
        i += 1
    if "--cwd" not in opts or "--open" not in opts:
        out("usage: jump.py --cwd CAMPUS --open N [--idle MIN] [--now ISO] [--tank FILE] [--log FILE] [--agent NAME --transcript FILE] [--record] < list_sessions.json")
        return 2
    now = when(opts["--now"]) if opts.get("--now") else datetime.now(timezone.utc)
    tank = None
    try:
        tank = json.loads(Path(opts["--tank"]).read_text())
    except (OSError, ValueError):
        pass
    raw = stdin.read()
    sessions = json.loads(raw) if raw.strip() else []
    for line in nesting_breaches(sessions):
        out(line)
    verdict, why = decide(sessions, opts["--cwd"], int(opts["--open"]), tank, now,
                          read_jsonl(opts["--log"]), int(opts["--idle"]))
    if verdict != "jump":
        out(f"{verdict}: {why}")
    else:
        out(f"jump: start_session initiation user_asked, context fresh, cwd {opts['--cwd']}, prompt `{PROMPT}`, then detach_session on the new id and file it in its campus section · {why}")
        if flags["--record"]:
            with open(opts["--log"], "a") as log:
                log.write(json.dumps({"ts": now.timestamp(), "cwd": opts["--cwd"], "why": why}) + "\n")
    if opts["--agent"] and opts["--transcript"]:
        for line in watch.report(opts["--agent"], opts["--transcript"]):
            out(line)
    return 1 if verdict == "jump" else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
