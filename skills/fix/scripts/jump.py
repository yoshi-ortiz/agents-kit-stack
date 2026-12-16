"""jump: the quantum jump cure as one decision, so the LAB acts on an event instead of judging a stalled chain by eye.

`python3 jump.py --cwd CAMPUS --open N [--idle MINUTES] [--now ISO] [--tank FILE] [--log FILE] [--record]
< list_sessions.json` reads the app's session listing and prints exactly one line:
  none: <why>   the chain is working, or no ticket is open: nothing to do
  wait: <why>   a jump is due but blocked (the owner is asked, the plan reading is unread, or one jumped within the
                hour): do not start anything. The careful tank does not block it: one replacement CEO starts no extra work
  heal: repair the running session in place first (message it the broken step and its check); recorded with --record
  jump: only when the chain is still stalled after a heal, or on the owner's order: start_session initiation user_asked, context fresh, cwd CAMPUS, prompt `shot ROADMAP.md`, from the calling campus CTO (never the
                stalled CEO), never detached (the new CEO nests under its starter)   exit 1
  breach: <CEO> is top-level after a jump   printed first, for the campus's newest CEO when it was detached
  stranded: N live session(s) under the replaced CEO(s): …   the CTOs and goldfish to hand to the new CEO, by message
The chain is every live session in CAMPUS. It is stalled when none of them is working and the newest turn ended
`--idle` minutes ago (default 10). `--open` is the open-ticket count the LAB reads from `bigbang burndown`. The fresh
CEO gets that one prompt and nothing else; the earlier sessions are left alive, never archived. `--record` appends the
jump to the log (default ~/.claude/jumps.jsonl), which is also what enforces one jump per campus per hour and is the
one-use token `allow_start` checks. `--ordered` is the owner's own order: it skips the idle minutes and the owner-ask wait.
`--self ID` is the calling session's own id (the listing leaves it out): the campus CTO that runs the jump is working by
definition and never counts as the stall. `--lab ID` names a LAB for the `upstream` check.
`--handoff NEW_CEO_ID` prints the one message each stranded session gets, to report to the new CEO by id.
`--verify` reads the campus's own git and prints `kept`, `waiting` or `reverted` for its last jump: a commit on base within an
hour of it for legacy idle starts, or a newly live ticket for busy-chain starts.
`--ticket ID --self CTO --record` uses the campus flat budget; pass the complete session listing, including the caller.
`--pending-delivery` waits. `--confirm NEW_CEO_ID` with the same ticket and caller reconciles a reserved start.
`--agent NAME --transcript FILE` then prints the watch (watch.py): dementia, pushback, sabotage, frustration and
patronizing findings with the quoted line, after the verdict and never changing it.
"""
import fcntl
import json
import os
import sys
import time
from contextlib import contextmanager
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


def shot_prompt(rail):
    return "shot " + (rail.get("roadmap") or "ROADMAP.md")


def when(text):
    return datetime.fromisoformat(text.replace("Z", "+00:00"))


def working(session):
    return bool(session.get("isRunning")) or session.get("state") in ("working", "running")


@contextmanager
def locked_log(path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.with_name(path.name + ".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield path


def campus_lock(cwd):
    return locked_log(Path(cwd) / ".harness/jump-dispatch")


def pending_jump(rows, cwd):
    """Latest unresolved busy-chain decision for a campus."""
    row = next((r for r in reversed(rows) if r.get("cwd") == cwd and r.get("phase")), {})
    return row if row.get("phase") in ("observed", "quiesce", "reserved") else None


def healed(jumps, cwd, now):
    """True when the running chain of this campus was already healed in place within the last day."""
    return any(j.get("cwd") == cwd and j.get("phase") == "healed" and 0 <= now.timestamp() - j.get("ts", 0) < 24 * HOUR for j in jumps)


def decide(sessions, cwd, open_tickets, tank, now, jumps, idle=IDLE, ordered=False, caller=None):
    """(verdict, why) with verdict none, wait or jump. `tank` is the tank.json dict or None, `jumps` the log rows.
    `ordered` is the owner's own order to jump: it skips the idle minutes and the owner-ask wait, never the hour or
    the unread plan. The careful tank never blocks a jump: a replacement CEO for a stalled chain starts no extra work."""
    if pending_jump(jumps, str(Path(cwd).resolve())):
        return "wait", "busy-chain recovery is already in progress"
    chain = [s for s in sessions if s.get("cwd") == cwd and not s.get("isArchived") and s.get("live", True)
             and s.get("sessionId") != caller]  # the CTO that runs the jump is working by definition: it is not the stall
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
    if any(j.get("cwd") == cwd and j.get("phase") not in ("observed", "quiesce", "cancelled", "healed")
           and now.timestamp() - j.get("ts", 0) < HOUR for j in jumps):
        return "wait", "this campus jumped within the hour: judge that CEO's first turns first"
    if not ordered and not healed(jumps, cwd, now):
        newest = max(chain, key=lambda s: s["lastActivityAt"])
        return "heal", (f"send_message {newest.get('sessionId')} the broken step and its deciding check, and repair its rail in place; "
                        f"a cold session is the fix only if it stays stalled after that")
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
    if not str(payload.get("tool_name", "")).endswith("start_session"):
        return False
    now = now or time.time()
    with locked_log(log or LOG) as log:
        rows = read_jsonl(log)
        cwd = call.get("cwd")
        pending = pending_jump(rows, str(Path(cwd).resolve())) if cwd else None
        if pending:
            if pending.get("phase") != "reserved" or pending["caller"] != payload.get("session_id"):
                return False
            candidates = [rows.index(pending)]
        else:
            candidates = [i for i in reversed(range(len(rows))) if not rows[i].get("phase")]
        for i in candidates:
            row = rows[i]
            if (row.get("cwd") == cwd and str(call.get("prompt", "")).strip() == row.get("prompt", PROMPT)
                    and not row.get("used") and 0 <= now - row.get("ts", 0) <= TOKEN):
                rows[i] = {**row, "used": True}
                tankgate.atomic_write(log, "".join(json.dumps(r) + "\n" for r in rows))
                return True
    return False


def nesting_breaches(sessions, cwd=None, jumps=()):
    """Lines naming the campus's newest CEO when it is top-level after a logged jump. A CEO the owner starts is top-level by
    design; one a jump started nests under its starter (the campus CTO that ran it), and detaching it cuts the starter's
    wake on its turns. With no jump logged for the campus nothing is read."""
    last = max((j["ts"] for j in jumps if j.get("cwd") == cwd and j.get("phase") != "healed"), default=None)
    if last is None:
        return []
    live = [s for s in sessions if s.get("sessionId") and s.get("live", True) and not s.get("isArchived")]
    ceos = [s for s in live if str(s.get("title", "")).upper().startswith("CEO") and s.get("cwd") == cwd
            and s.get("lastActivityAt") and when(s["lastActivityAt"]).timestamp() >= last]
    if not ceos:
        return []
    newest = max(ceos, key=lambda s: s["lastActivityAt"])
    if newest.get("nestedUnder"):
        return []
    return [f"breach: CEO {newest.get('name') or newest['sessionId']} started after the jump is top-level: a detached CEO no longer "
            "wakes the session that started it (reports go by id: --handoff, not by row); never detach a CEO"]


def role(session):
    """ceo, cto, lab or swe (a goldfish) from the title; None for anything else."""
    title = str(session.get("title", "")).upper()
    if title.startswith("BABYSITTER LAB"):
        return "lab"
    if title.startswith("ARCHITECT"):
        return "cto"
    for name in ("CEO", "CTO", "LAB"):
        if title.startswith(name):
            return name.lower()
    return "swe" if "GOLDFISH" in title or title.startswith("GENIUS") else None


def tree_breaches(sessions, cwd):
    """Misplacement in the campus's session tree, one line each: a CTO not under a CEO, a goldfish not under a CTO, anything under
    a goldfish, a CEO or CTO working outside the campus folder."""
    live = {s["sessionId"]: s for s in sessions if s.get("sessionId") and s.get("live", True) and not s.get("isArchived")}
    lines = []
    for s in live.values():
        r, parent = role(s), live.get(s.get("nestedUnder"))
        name = s.get("name") or s["sessionId"]
        pr = role(parent) if parent else None
        if r == "cto" and parent and pr != "ceo":
            lines.append(f"misplaced: CTO {name} is nested under a {pr or 'session'} ({parent.get('name') or parent['sessionId']}), not a CEO")
        if r == "swe" and parent and pr != "cto":
            lines.append(f"misplaced: goldfish {name} is nested under a {pr or 'session'} ({parent.get('name') or parent['sessionId']}), not a CTO")
        if parent and pr == "swe":
            lines.append(f"misplaced: {name} is nested under goldfish {parent.get('name') or parent['sessionId']}, which starts nothing")
        if r in ("ceo", "cto") and s.get("cwd") and "/.claude/worktrees/" in str(s.get("cwd")):
            lines.append(f"misplaced: {r.upper()} {name} works in a worktree ({s['cwd']}), not the campus folder {cwd}")
    return lines


def bubbling(from_id, sent, sessions):
    """Lines for each message `from_id` sent that skips a level or climbs to a LAB. Allowed: its parent and its children;
    a LAB only for a message that opens with `method:`. `sent` is [(n, target id, text)]."""
    live = {s["sessionId"]: s for s in sessions if s.get("sessionId") and s.get("live", True) and not s.get("isArchived")}
    me = live.get(from_id) or {}
    lines = []
    for n, target, text in sent:
        t = next((s for i, s in live.items() if len(target) >= 12 and (i == target or i.startswith(target) or target.startswith(i))), None)
        if not t:
            continue
        near = t.get("sessionId") == me.get("nestedUnder") or t.get("nestedUnder") == from_id
        if role(t) == "lab":
            if not text.lstrip().lower().startswith("method:"):
                lines.append(f"bubble: send {n} climbs to the LAB {t.get('name') or t['sessionId']}; deliveries go up one level and the LAB only gets `method:` asks")
        elif not near:
            lines.append(f"bubble: send {n} skips a level: {role(me) or 'session'} to {role(t) or 'session'} {t.get('name') or t['sessionId']}, not its parent or child")
    return lines


def record_tree(sessions, path):
    """The snapshot the session gate reads: id -> role, parent, cwd, name. Written on each jump.py event."""
    tree = {s["sessionId"]: {"role": role(s), "parent": s.get("nestedUnder"), "cwd": s.get("cwd"), "name": s.get("name")}
            for s in sessions if s.get("sessionId") and s.get("live", True) and not s.get("isArchived")}
    Path(path).write_text(json.dumps(tree))
    return tree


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


def read_jsonl(path, strict=False):
    try:
        rows = [json.loads(l) for l in Path(path).read_text().splitlines() if l.strip()]
        if any(not isinstance(row, dict) for row in rows):
            raise ValueError("jump log rows must be JSON objects")
        return rows
    except FileNotFoundError:
        return []
    except (OSError, ValueError):
        if strict:
            raise
        return []


def dispatch_hold(cwd):
    return pending_jump(read_jsonl(LOG, strict=True), str(Path(cwd).resolve()))


def report(sessions, cwd, open_tickets, tank, now, jumps, idle=IDLE, ordered=False, lab_id=None, record=None, caller=None):
    """(lines, verdict): the breach, the stranded roster and the verdict line, as the CLI prints them."""
    lines = nesting_breaches(sessions, cwd, jumps)
    lines += tree_breaches(sessions, cwd)
    roster = stranded(sessions, cwd)
    if roster:
        lines.append(roster)
    verdict, why = decide(sessions, cwd, open_tickets, tank, now, jumps, idle, ordered, caller)
    if verdict != "jump":
        lines.append(f"{verdict}: {why}")
        if verdict == "heal" and record:
            with open(record, "a") as log:
                log.write(json.dumps({"ts": now.timestamp(), "cwd": cwd, "why": why, "phase": "healed"}) + "\n")
    else:
        lines.append(f"jump: start_session initiation user_asked, context fresh, cwd {cwd}, prompt `{PROMPT}`, from this session (a campus CTO, never the stalled CEO), in the campus folder, never detached (the CEO nests under its starter) · {why}")
        if record:
            with open(record, "a") as log:
                log.write(json.dumps({"ts": now.timestamp(), "cwd": cwd, "why": why}) + "\n")
    return lines, verdict


def main(argv, stdin=sys.stdin, out=print):
    opts = {"--agent": "", "--transcript": "", "--history": os.environ.get("WATCH_HISTORY", ""), "--lab": "", "--self": "", "--tree": "", "--handoff": "", "--ticket": "", "--confirm": "", "--idle": str(IDLE), "--tank": str(TANK), "--log": str(LOG)}
    flags = {"--record": False, "--ordered": False, "--verify": False, "--pending-delivery": False}
    i = 0
    while i < len(argv):
        if argv[i] in flags:
            flags[argv[i]] = True
        elif argv[i] in ("--cwd", "--open", "--now", *opts):
            opts[argv[i]] = argv[i + 1] if i + 1 < len(argv) else ""
            i += 1
        i += 1
    if "--cwd" not in opts or not ("--open" in opts or flags["--verify"] or opts["--handoff"] or opts["--ticket"]):
        out("usage: jump.py --cwd CAMPUS --open N [--idle MIN] [--now ISO] [--tank FILE] [--log FILE] [--tree FILE] [--self CALLER_SESSION_ID] [--lab LAB_SESSION_ID] [--agent NAME --transcript FILE] [--ordered] [--record] < list_sessions.json\n       jump.py --cwd CAMPUS --verify [--now ISO] [--log FILE]\n       jump.py --cwd CAMPUS --handoff NEW_CEO_ID < list_sessions.json")
        out("       jump.py --cwd CAMPUS --ticket ID --self CTO_ID --record [--pending-delivery | --confirm NEW_CEO_ID] < list_sessions.json")
        return 2
    if opts["--confirm"] and not opts["--ticket"]:
        out("unproven: --confirm requires --ticket and --self")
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
        try:
            jumps = read_jsonl(opts["--log"], strict=True)
        except (OSError, ValueError) as error:
            out(f"unproven: {error}")
            return 2
        cwd = str(Path(opts["--cwd"]).resolve())
        latest = next((j for j in reversed(jumps) if j.get("cwd") == cwd and j.get("phase") not in ("cancelled", "healed")), {})
        if latest.get("phase"):
            import jump_progress
            try:
                verdict, why = jump_progress.verify(latest, now)
            except (OSError, ValueError, KeyError, TypeError) as error:
                verdict, why = "unproven", str(error)
            out(f"{verdict}: {why}")
            return 1 if verdict == "reverted" else 2 if verdict == "unproven" else 0
        jumps = [j for j in jumps if not j.get("phase")]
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
    try:
        sessions = json.loads(raw) if raw.strip() else []
        if not isinstance(sessions, list) or any(not isinstance(s, dict) for s in sessions):
            raise ValueError("expected a list of host sessions")
    except ValueError as error:
        out(f"unproven: {error}")
        return 2
    if opts["--ticket"]:
        import jump_progress
        try:
            verdict, why = jump_progress.event(opts["--cwd"], opts["--ticket"], opts["--self"], sessions, tank, now,
                                               opts["--log"], flags["--record"], opts["--confirm"], flags["--pending-delivery"])
        except (OSError, ValueError, KeyError, TypeError) as error:
            verdict, why = "unproven", str(error)
        out(f"{verdict}: {why}")
        return 1 if verdict == "jump" else 2 if verdict == "unproven" else 0
    def legacy(record=None):
        return report(sessions, opts["--cwd"], int(opts["--open"]), tank, now, read_jsonl(opts["--log"], strict=True),
                      int(opts["--idle"]), flags["--ordered"], opts["--lab"] or None, record, opts["--self"] or None)
    try:
        if flags["--record"]:
            with locked_log(opts["--log"]) as path:
                lines, verdict = legacy(path)
        else:
            lines, verdict = legacy()
    except (OSError, ValueError) as error:
        out(f"unproven: {error}")
        return 2
    for line in lines:
        out(line)
    if opts["--tree"]:
        record_tree(sessions, opts["--tree"])
    if opts["--agent"] and opts["--transcript"]:
        lab_ids = {x["sessionId"] for x in sessions if str(x.get("title", "")).upper().startswith("LAB") and x.get("sessionId")} | ({opts["--lab"]} if opts["--lab"] else set())
        for line in watch.report(opts["--agent"], opts["--transcript"], lab_ids, opts["--history"] or None):
            out(line)
    return 1 if verdict == "jump" else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
