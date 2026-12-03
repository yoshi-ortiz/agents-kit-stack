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
`--lab ID` is the LAB's own session id (the listing leaves it out), so a detached or misplaced newest CEO is exact.
`--handoff NEW_CEO_ID` prints the one message each stranded session gets, to report to the new CEO by id.
`--verify` reads the campus's own git and prints `kept`, `waiting` or `reverted` for its last jump: a commit on base within an
hour of it. `--agent NAME --transcript FILE` then prints the watch (watch.py): dementia, pushback, sabotage, frustration and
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
WINDOW = 3600  # seconds in which the new CEO must commit to base for the jump to count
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


def verify(cwd, jumps, now, commits):
    """(verdict, why) for the campus's last jump: `kept` when a commit landed on base within WINDOW seconds of it,
    `waiting` while the window is open, `reverted` once it closed with none. `commits` are base commit times (epoch)."""
    rows = [j for j in jumps if j.get("cwd") == cwd]
    if not rows:
        return "none", "no jump logged for this campus"
    start = max(j["ts"] for j in rows)
    elapsed = now.timestamp() - start
    first = min((c for c in commits if c >= start), default=None)
    if first is not None and first - start <= WINDOW:
        return "kept", f"the first commit on base landed {(first - start) / 60:.0f} min after the jump"
    if elapsed < WINDOW:
        return "waiting", f"{(WINDOW - elapsed) / 60:.0f} min of {WINDOW // 60} left and no commit on base yet"
    return "reverted", f"{WINDOW // 60} min passed with no commit on base: the jump did not cure"


def base_commits(cwd, since):
    """Commit times (epoch) on the campus's base branch after `since`, from its own git; None when git cannot say."""
    import subprocess
    import tomllib
    try:
        base = tomllib.loads((Path(cwd) / "guardrail.toml").read_text()).get("base", "main")
    except (OSError, ValueError):
        base = "main"
    run = subprocess.run(["git", "-C", cwd, "log", str(base), f"--since=@{int(since)}", "--format=%ct"], capture_output=True, text=True)
    return [int(x) for x in run.stdout.split()] if run.returncode == 0 else None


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


def nesting_breaches(sessions, cwd=None, lab_id=None):
    """Lines naming the campus's newest CEO when it is top-level while a LAB session lives. The hierarchy is LAB, CEO,
    CTO, goldfish: `start_session` nests the new CEO under the LAB that starts it, and detaching it breaks the LAB's
    wake on the CEO's turns. Older CEOs are the earlier chain and stay as they are."""
    live = [s for s in sessions if s.get("sessionId") and s.get("live", True) and not s.get("isArchived")]
    ceos = [s for s in live if str(s.get("title", "")).upper().startswith("CEO") and (cwd is None or s.get("cwd") == cwd)]
    if not ceos:
        return []
    newest = max(ceos, key=lambda s: s.get("startedAt") or s.get("createdAt") or s.get("lastActivityAt") or "")
    if lab_id:  # the listing leaves out the session that asks for it, so the LAB names itself: the right parent is exact
        right, lab = newest.get("nestedUnder") == lab_id, lab_id
    else:
        labs = [s for s in live if str(s.get("title", "")).upper().startswith("LAB")]
        if not labs:
            return []
        lab = (max(labs, key=lambda s: s.get("lastActivityAt") or "").get("name") or "a LAB")
        right = bool(newest.get("nestedUnder"))
    if right:
        return []
    return [f"breach: CEO {newest.get('name') or newest['sessionId']} is not nested under the LAB {lab}: "
            "a detached CEO no longer wakes the LAB when its turns end (reports go by id: --handoff, not by row); never detach a CEO"]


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
            "to report to the new CEO's session id, never to the LAB: run `jump.py --cwd <campus> --handoff <new CEO id>` and send each line once")


def handoff(sessions, cwd, new_id):
    """[(session id, name, message)]: the one message each live session under the replaced CEOs gets, so its reports go to
    the new CEO by id. Reporting is a session id in a message, never a sidebar row, so no drag can move it."""
    live = {s["sessionId"]: s for s in sessions if s.get("sessionId") and s.get("live", True) and not s.get("isArchived")}
    mine, frontier = {new_id}, [new_id]
    while frontier:  # the new CEO's own children are already its own
        frontier = [i for i, c in live.items() if c.get("nestedUnder") in frontier and i not in mine]
        mine.update(frontier)
    roots = [i for i, s in live.items() if i not in mine and s.get("cwd") == cwd and str(s.get("title", "")).upper().startswith("CEO")]
    found, frontier = [], roots
    while frontier:
        frontier = [i for i, c in live.items() if c.get("nestedUnder") in frontier and i not in found and i not in mine]
        found += frontier
    new = live.get(new_id, {}).get("name") or new_id
    text = (f"Report to {new_id} ({new}), the new CEO, from now on: send every delivery (sha, tool number, receipt path) to that "
            "session id, not to the CEO that started you and not to the LAB. Your task is unchanged. This message does not lift an "
            "owner's stop or interrupt: if one is open, wait for the owner.")
    return [(i, live[i].get("name") or i, text) for i in found]


def read_jsonl(path):
    try:
        return [json.loads(l) for l in Path(path).read_text().splitlines() if l.strip()]
    except (OSError, ValueError):
        return []


def report(sessions, cwd, open_tickets, tank, now, jumps, idle=IDLE, ordered=False, lab_id=None, record=None):
    """(lines, verdict): the breach, the stranded roster and the verdict line, as the CLI prints them."""
    lines = nesting_breaches(sessions, cwd, lab_id)
    roster = stranded(sessions, cwd)
    if roster:
        lines.append(roster)
    verdict, why = decide(sessions, cwd, open_tickets, tank, now, jumps, idle, ordered)
    if verdict != "jump":
        lines.append(f"{verdict}: {why}")
    else:
        lines.append(f"jump: start_session initiation user_asked, context fresh, cwd {cwd}, prompt `{PROMPT}`, from this LAB session, in the campus folder, never detached (the CEO nests under the LAB) · {why}")
        if record:
            with open(record, "a") as log:
                log.write(json.dumps({"ts": now.timestamp(), "cwd": cwd, "why": why}) + "\n")
    return lines, verdict


def main(argv, stdin=sys.stdin, out=print):
    opts = {"--agent": "", "--transcript": "", "--lab": "", "--handoff": "", "--idle": str(IDLE), "--tank": str(TANK), "--log": str(LOG)}
    flags = {"--record": False, "--ordered": False, "--verify": False}
    i = 0
    while i < len(argv):
        if argv[i] in flags:
            flags[argv[i]] = True
        elif argv[i] in ("--cwd", "--open", "--now", *opts):
            opts[argv[i]] = argv[i + 1] if i + 1 < len(argv) else ""
            i += 1
        i += 1
    if "--cwd" not in opts or ("--open" not in opts and not flags["--verify"] and not opts["--handoff"]):
        out("usage: jump.py --cwd CAMPUS --open N [--idle MIN] [--now ISO] [--tank FILE] [--log FILE] [--lab LAB_SESSION_ID] [--agent NAME --transcript FILE] [--ordered] [--record] < list_sessions.json\n       jump.py --cwd CAMPUS --verify [--now ISO] [--log FILE]\n       jump.py --cwd CAMPUS --handoff NEW_CEO_ID < list_sessions.json")
        return 2
    now = when(opts["--now"]) if opts.get("--now") else datetime.now(timezone.utc)
    if opts["--handoff"]:
        raw = stdin.read()
        sent = handoff(json.loads(raw) if raw.strip() else [], opts["--cwd"], opts["--handoff"])
        for sid, name, text in sent:
            out(f"handoff: send_message {sid} ({name}): {text}")
        if not sent:
            out("handoff: nothing stranded under a replaced CEO")
        return 0
    if flags["--verify"]:
        jumps = read_jsonl(opts["--log"])
        mine = [j["ts"] for j in jumps if j.get("cwd") == opts["--cwd"]]
        commits = base_commits(opts["--cwd"], max(mine)) if mine else []
        verdict, why = verify(opts["--cwd"], jumps, now, commits) if commits is not None else ("waiting", "git cannot read the campus base")
        out(f"{verdict}: {why}")
        return 1 if verdict == "reverted" else 0
    tank = None
    try:
        tank = json.loads(Path(opts["--tank"]).read_text())
    except (OSError, ValueError):
        pass
    raw = stdin.read()
    sessions = json.loads(raw) if raw.strip() else []
    lines, verdict = report(sessions, opts["--cwd"], int(opts["--open"]), tank, now, read_jsonl(opts["--log"]),
                            int(opts["--idle"]), flags["--ordered"], opts["--lab"] or None,
                            opts["--log"] if flags["--record"] else None)
    for line in lines:
        out(line)
    if opts["--agent"] and opts["--transcript"]:
        lab_ids = {x["sessionId"] for x in sessions if str(x.get("title", "")).upper().startswith("LAB") and x.get("sessionId")} | ({opts["--lab"]} if opts["--lab"] else set())
        for line in watch.report(opts["--agent"], opts["--transcript"], lab_ids):
            out(line)
    return 1 if verdict == "jump" else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
