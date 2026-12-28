"""The one hook. Reads an event, asks the rules, speaks for the first that refuses.

  python3 adk/door.py < event.json     exit 2 and the reason when refused; a ticket, as JSON
  python3 adk/door.py settings         the settings a session loads: claude --settings "$(python3 adk/door.py settings)" """
import contextlib
import fcntl
import hashlib
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
import time
from datetime import timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))


# with the rules gone, whatever could move main or a remote waits, also what only looks like it
LANDS = (r"\bgit\b[\s\S]*\b(?:push|merge|pull|cherry-pick|rebase|revert|am|update-ref|reset|commit)\b|\bgit\b[\s\S]*\b(?:branch|checkout|switch|fetch)\b[\s\S]*\b(?:main|master)\b"
         r"|\bgh\b[\s\S]*(?:\bmerges?\b|refs/heads)")


MARKS = Path.home() / ".claude/adk/marks.jsonl"  # one row at each 10 % of tank; private, so not in the campus
GUIDE = Path(__file__).resolve().parents[1] / "spec/BABYSITTING.md"


def fault(why, raw):
    """The kit itself failed. What cannot be undone waits; everything else goes on, and he is told."""
    agy = False
    try:
        event = json.loads(raw)
        agy = any(k in event for k in ("hookEventName", "toolCall", "conversationId", "lastUserInput")) and "hook_event_name" not in event
        when = event.get("hook_event_name") or event.get("hookEventName")
        tc = event.get("toolCall") if isinstance(event.get("toolCall"), dict) else {}
        tname = event.get("tool_name") or tc.get("name")
        given = json.dumps(event.get("tool_input") or tc.get("args")) if tname in ("Bash", "run_command") else ""  # an edit may be the repair
    except (ValueError, AttributeError):
        when, given = "PreToolUse" if "PreToolUse" in raw else "", raw
    said = f"The kit failed and checked nothing here: {type(why).__name__}: {str(why)[:200]}"
    if when == "PreToolUse" and re.search(LANDS, given):
        msg = f"[kit] {said}. A push or a merge waits until it works: python3 {Path(__file__).resolve().with_name('install.py')} doctor"
        if agy:
            print(json.dumps({"decision": "deny", "reason": msg}, ensure_ascii=False))
            return 0
        print(msg, file=sys.stderr)
        return 2
    print("{}" if agy else json.dumps({"systemMessage": said}))
    return 0


try:
    import facepalm
    import flow
    import mail
    import pool
    import tank as fuel
    from rules import EXCEPTION, MOVE as MOVE_TICKET, REFUSES, RULES, SPAN, TEMPLATE, WORKTREE, goal, here, hint, items, language, poll, shelf, stale, stray, there, took, written
    from turn import CORRECTS, NOTE, ORDER, START, Turn, agy_call, asked, bare, day, five_hours, minutes, typed, week
except Exception as broken:  # one file of the kit does not load
    if __name__ != "__main__" or sys.argv[1:]:
        raise
    sys.exit(fault(broken, sys.stdin.read()))

ROOT = Path(__file__).resolve().parents[1]
FIRST = "His order first: do it, show it; rules yield when he insists."
OPEN = facepalm.LOG  # his words, kept out of git
SHOWN = {  # what he reads, in his language; one with no line here gets English
    "spanish": {"tank": "Presupuesto", "goal": "Meta", "shadow": "sin proyecto aprobado", "hunt": "ideas sin elegir", "unseen": "lo corregiste, falta arreglarlo", "found": "ya pasa", "none": "aún no pasa", "unreadable": "no se pudo revisar", "running": "revisando", "rootless": "sin palabras tuyas detrás", "late": "Atrasado", "waiting": "por responder"},
    "english": {"tank": "Budget", "goal": "Goal", "shadow": "no approved project", "hunt": "ideas not chosen yet", "unseen": "you corrected it, not fixed yet", "found": "passes now", "none": "does not pass yet", "unreadable": "could not be checked", "running": "being checked", "rootless": "no words of yours behind it", "late": "Late", "waiting": "waiting for your answer"}}
MOVE = {"project": "name a Goliath with a check that fails today", "fix": "repair what he corrected and get a green check",
        "implement": "change code until the check passes", "ship": "send him a picture of it working that he can open",
        "check": "run the check after the last change", "": "nothing is left to do on it"}


def commits_here(turn):
    """Each part of this command that commits to the kit, from whatever folder the session sits in."""
    command = SPAN.sub(lambda found: "" if found["doc"] else found[0], str(turn.given.get("command")))  # a text it writes to a file runs nothing
    parts = []
    for found in re.finditer(r"\bgit\b([^\n;&|]*)\bcommit\b[^\n;&|]*", command):
        moves = [m[1] for m in re.finditer(r"\bcd [\"']?([^\s;\"'&|)]+)", command[:found.start()])] + re.findall(r"(?:-C |--work-tree[ =]|--git-dir[ =])[\"']?([^\s\"']+)", found[1])
        folder = Path(turn.home)
        for move in moves:
            folder /= Path(move).expanduser()
        if folder.resolve().is_relative_to(ROOT):
            parts.append((command[found.start():], found[0]))
    return parts


def skips(rest, part):
    """This commit tells git to run no hook. Read as the shell does, up to where the command ends; a message is not a flag."""
    try:
        reader = shlex.shlex(rest, posix=True, punctuation_chars=";&|\n")
        reader.whitespace, reader.whitespace_split, reader.commenters, words = " \t\r", True, "", []
        for word in reader:
            if set(word) <= set(";&|\n"):
                break
            words.append(word)
    except ValueError:  # a quote with no end
        words = re.sub(r"\"[^\"]*\"|'[^']*'", " x ", part).split()
    return any(not re.fullmatch(r"-[a-zA-Z]*[mFCc]|--message|--file", before) and (word.startswith("--no-v") or re.match(r"-[a-ln-zA-BD-EG-Z]*n", word))
               for before, word in zip(words, words[1:]))


def unproved(turn):
    """A commit to the kit is proved by git's own hook, which has no time limit: here only that nobody goes around it."""
    if not (parts := commits_here(turn)):
        return ""
    if any(skips(*part) for part in parts) or re.search(r"hooksPath|GIT_CONFIG", str(turn.given.get("command")), re.I):
        return "This commit goes around the kit's own checks. Commit without that; if they fail, repair what they name."
    wired = subprocess.run(["git", "config", "core.hooksPath"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    return "" if wired == "adk/hooks" and os.access(ROOT / "adk/hooks/pre-commit", os.X_OK) else f"Nothing checks a commit to the kit yet. Turn it on, then commit: git -C {shlex.quote(str(ROOT))} config core.hooksPath adk/hooks && chmod +x {shlex.quote(str(ROOT))}/adk/hooks/pre-commit"


def refusals(turn, faults=None):
    """(rule name, reason) of each rule that refuses this moment. With a list for `faults`, a rule that breaks is noted there and the rest still speak."""
    ending = turn.event.get("hook_event_name") == "Stop"
    for tools, ends, check in RULES:
        if not ending and (check.__name__, turn.tool) in turn.insisted:  # the kit speaks once; then his order stands
            continue
        try:
            if (ends if ending else tools.fullmatch(turn.tool)) and (why := check(turn)):
                yield check.__name__, why
        except Exception as broken:
            if faults is None:
                raise
            faults.append(f"{check.__name__}: {type(broken).__name__}: {str(broken)[:120]}")


def first(turn, faults):
    """What refuses this call: the first rule that does, or for a start every one at once. Told one at a time, a start took three turns (404070eb, 2026-12-27)."""
    found = list(refusals(turn, faults)) if turn.tool in (*START, "Agent") else [*filter(None, [next(refusals(turn, faults), None)])]
    if len(found) < 2:
        return found[0] if found else None
    last = "ticket" if "ticket" in dict(found) else ""  # it says what a ticket holds: nobody else repeats it
    return "] [".join(name for name, _ in found), "\n".join(f"[{name}] {why if name == last else why.split(TEMPLATE)[0] if last else why}" for name, why in found)


def did(turn):
    """What happened in this session, for `flow.step`; an unreadable chat is an empty one."""
    try:
        return [what for _, what in flow.happened(turn.rows)]
    except Exception:
        return []


def seat(event):
    """The file that says what this chat's seat does and when each step is done."""
    cwd = event.get("cwd") or ""
    root = flow.campus(cwd) if cwd else None
    name = "goldfish" if WORKTREE in cwd else "adk-cooker" if root == ROOT else "campus-lead" if root else ""
    return f"Seat, read first: {ROOT}/spec/seats/{name}.md" + ("" if name == "goldfish" else " (Babysitter: golden-lab.md)") if name else ""


def briefing(event):
    """Step 0 check, then campus state routing for a session that starts."""
    if not event.get("cwd"):  # check.py counts the bare start text without one
        return ""
    turn = Turn(event)
    now, left = here(turn), ""
    with contextlib.suppress(Exception):
        if now.root:
            pool.sweep(now.root)
            left = pool.brief(now.root)
    step0 = "(kit|fix) + check"
    if now.root and now.state in ("shadow", "won"):
        onboard = f"{step0} -> sketch (projection, giant shadow): onboard first (methods.py start onboard); build nothing."
        return f"{onboard}\n{left}" if left else onboard
    if now.state == "built" and took(turn, now):
        win = f"{step0} -> ship (built Goliath): show him the picture (SendUserFile) and log his grade (flow.py grade)."
        return f"{win}\n{left}" if left else win
    if now.state not in flow.OPEN or not took(turn, now):
        return left
    late = flow.late(now)
    return (f"LATE by {late:.0f} h: show him the smallest piece that runs. " if late else "") + f"{step0} -> build. Open Goliath, step {flow.step(now.root, now, did(turn))}: {now.goliath}. Its check: `{now.check}` in {now.root}. Do not ask him what the goal is." + (f"\n{left}" if left else "")


def judged(event, words, corrected):
    """His words over a Goliath that works: a correction reopens it, a bare grade is logged."""
    grade = " ".join(re.sub(r"^[\W_]+|[\W_]+$", "", words).lower().split())
    result = "reopened" if corrected else grade if grade in flow.WON else ""
    if not result:
        return
    turn = Turn(event)
    now = there(turn)  # a LAB sends its work to a campus: his word is about that
    if not now.root:
        now = here(turn)
    past = turn.past[:-1] if turn.past and turn.past[-1].who == "him" and turn.past[-1].text.strip() == words.strip() else turn.past  # the chat may hold this message already
    past = past[max((i for i, s in enumerate(past) if s.who == "him"), default=0):]
    asks = [asked(s.given) for s in past if s.tool in ("wrap_up", "AskUserQuestion") and asked(s.given)]
    saw = any(s.tool == "SendUserFile" for s in past) and not asks or asks and re.search(r"\bgrade|calific", asks[-1], re.I)
    if grade == "ok" and not corrected and not saw:  # it answers whatever was asked last; it grades only what he was just shown
        return
    if now.state == "built" or corrected and now.state == "won":
        flow.log(now.root, now.goliath, now.check, result)


PAGE = r"(?:brief|value proposition|infographic|infograf[ií]a|propuesta de valor|ficha t[eé]cnica|one.pager)\b"
ASKS = r"\b(?:give|make|write|draw|create|send|show|prepare|want|need|request(?:ing)?(?: for)?|start|run|use|follow|do|dame|haz(?:me)?|quiero|necesito|escribe(?:me)?|prepara(?:me)?|manda(?:me)?|crea(?:me)?|dibuja(?:me)?|arranca|corre|usa|sigue)\b"


def small(words):
    """He orders one page: the size of the work is said with his message, before anybody plans a build. Twice on 2026-12-25 it became one. A page he only speaks of ("the infographic is slop") orders nothing."""
    def orders(thing):
        return any(not re.search(REFUSES, line, re.I) and re.search(rf"{ASKS}(?: [\w'-]+){{0,4}}? {thing}|^\W*{thing}\s*:(?!\s*[/~@])|\b{thing} (?:must|has to|debe|tiene que)\b|^\W*(?:an?|one|una?) (?:[\w'-]+ ){{0,2}}{thing}(?:,| (?:of|for|about|de|del|sobre|para)\b).*\b(?:please|por favor)\b", line, re.I)
                   and not re.search(rf"\b(?:send|manda) (?:the|el|la) {thing} (?:to|al?) (?!me\b|m[ií]\b)", line, re.I) for line in re.split(r"(?<=[.!?;\n])", words))
    kit = shlex.quote(str(Path(flow.__file__).resolve().with_name("methods.py")))
    if orders(r"bigbang\b"):
        return f"The bigbang runbook, from an idea to the first piece he opens: python3 {kit} start bigbang \"GOLIATH\", then `next`."
    brief_me = any(not re.search(REFUSES, line, re.I) and re.search(r"\bbrief me\b", line, re.I) for line in re.split(r"(?<=[.!?;\n])", words))
    lang = (language() or "his language").capitalize()
    return (f"He asks for a brief/projection, not a build: keep (a) Project Brief (quality domain architecture -> spacious, legible HTML artifact + briefUri -> brief.json) separate from (b) Shift Planning (antitrust productivity -> Shift Proposal Card with failing check & cold judge -> shift.json). Read at most 4 top-level spec files, THEN call ystack-wizard open_wizard(campus, briefUri, proposal) and reply in 3 plain lines in {lang} + TLDR (python3 {kit} start brief \"GOLIATH\"). "
            f"Unless he named other contents: how it works, the components to buy, the total cost. If he names the stack, it is judged as a projection. Before drawing, its bar and what he already said of such pages: python3 {kit.replace('methods.py', 'run.py')} bar projection. "
            "From the kit's own chat a campus page is ordered, not made: its babysitter orders the elephant, whose specialists prove it.") if (orders(PAGE) or brief_me) else ""


def skilled(words):
    """The skills of the pack for the work he speaks of, ranked, with his message. "context skills from pack.md are not being ranked or considered at all" (83c1c65b, 2026-12-26): only a ticket was asked for one, so a chat that does the work itself never heard of the pack."""
    import tools
    if len(words.split()) < 4 or not (best := tools.rank(words)):
        return ""
    return (f"Skills for this, best first: {'; '.join(f'{skill}, when {when}' for _, skill, when in best)}. "
            f"If you do that work, read the first that fits before you start: python3 {shlex.quote(str(Path(tools.__file__).resolve()))} read PUBLISHER:SKILL. A ticket names it.")


def answered(event):
    """What the rules say of the last answer he read, told with his next message. Sent back at the ending, it made the agent write to him twice: "YOU'VE BEEN DROWNING ME ON TEXT" (03f681ed, 2026-12-26)."""
    rows = Turn(event).rows
    rows = rows[:max((i for i, r in enumerate(rows) if r.get("type") == "assistant"), default=-1) + 1]
    turn = Turn({**event, "hook_event_name": "Stop"}, rows)
    if not turn.past or turn.past[-1].who != "say":
        return ""
    turn.event["last_assistant_message"], turn.at = turn.past[-1].text, turn.past[-1].at
    why = next((why for _, why in refusals(turn, [])), "")
    return why and f"Your last answer broke a rule. Do what he says now; do not repair or mention it, only do not repeat it: {why}"


def corrected_now(event, words):
    """Log his correction with its price; what the session is told of how bad the day is. A chat that cannot be read still leaves its row."""
    session, sent = event.get("session_id", ""), time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    rows, more = [], {}
    with contextlib.suppress(Exception):
        turn = Turn(event)
        now = here(turn) if event.get("cwd") else flow.goal(None)
        rows, more = [r for r in turn.rows if r.get("timestamp")], {"campus": now.root.name if now.root else "", "goliath": now.goliath, "tank": turn.tank}
    row = facepalm.record(session, sent, words, rows, **more)
    with contextlib.suppress(Exception):
        return facepalm.told(row)
    return ""


def shown():
    """The lines he reads, in the native language set once in his own rules: `OWNER_LANGUAGE: Spanish (Mexico)`."""
    return SHOWN.get(language(), SHOWN["english"])


def mark(tank):
    return 10 if tank >= 95 else int(tank // 10)  # 95 is a step of its own: the handoff


def audit(turn, now, tank, since):
    """What this 10 % cost, whether he confirmed what it was spent on, and his corrections ranked; one row in MARKS. "due dilligence detail each 10% expense performance eval, and facepalm pareto rank logging" (39a63839, 2026-12-27)"""
    tokens, usd = facepalm.spent([r for r in turn.rows if str(r.get("timestamp") or "") >= since])
    words = flow.rooted(now) if now.goliath else ""
    book, heals = facepalm.book()
    ranks = [(name, times, burnt) for name, times, burnt, *_ in facepalm.pareto(book.values(), heals)[:3]]
    MARKS.parent.mkdir(parents=True, exist_ok=True)
    with MARKS.open("a") as out:
        fcntl.flock(out, fcntl.LOCK_EX)
        out.write(json.dumps({"ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "campus": str(now.root), "goliath": now.goliath, "state": now.state, "pct": tank, "since": since, "tokens": tokens, "usd": usd, "confirmed": bool(words), "late_hours": round(flow.late(now), 2), "pareto": ranks}) + "\n")
    said = f" Due diligence of this mark: this chat spent {tokens:,} tokens{'' if usd is None else f' (${usd:.2f})'} since {since or 'its start'}; for the other seats: python3 {Path(__file__).resolve().parent / 'score.py'} shift {since}. Show him that shift card, in his language: each seat, its share, and what he can open for it. "
    if words:
        said += f'His words ask for this Goliath: "{" ".join(words.split())[:160]}". Name what he can open now for that spend; with nothing, the next order is smaller.'
    else:
        said += f"Nothing here is confirmed by him: build nothing. Go on with the shift onboarding in {GUIDE}, section 3, until he promotes a giant shadow to Goliath."
    if ranks:
        said += " Facepalm Pareto: " + "; ".join(f"{i}. {name}, {times} times, {burnt:,} tokens" for i, (name, times, burnt) in enumerate(ranks, 1)) + "."
    return said


KIT, CAP = Path(flow.__file__).resolve().parent.parent, 50  # "50% is ok for the ADK" (65bde27b, 2026-12-28)
PASSES = re.compile(r"\s*(?:cd \S+ *(?:&&|;)\s*)?(?:git (?:add|commit|status|diff|log)\b|python3 \S*(?:adk/(?:summon|pool|flow|methods|score|grades|facepalm)|check|replay)\.py\b)")  # what the card and the commit of the open work need


def halved(turn):
    """Half the tank: a start with no Goliath and the kit's own work stop on every host, until he is given one card or writes again. "CONCLUSIVE PRE-SHIFT BEFORE 50% TANK DRAIN" (65bde27b, 2026-12-28)"""
    root = flow.campus(turn.home.split(WORKTREE)[0])
    if turn.goldfish or turn.tool not in ("Bash", "Agent", "Edit", "Write") or not root or turn.tool == "Bash" and PASSES.match(str(turn.given.get("command"))):
        return ""
    if root != KIT and here(turn).state not in ("shadow", "won") or (percent := fuel.read(fuel.host(turn), turn.at)) < CAP:
        return ""
    chat, holds = turn.event.get("session_id") or "x", {k: at for k, at in fuel.kept("held").items() if minutes(at, turn.at) < 300}
    if chat in holds and any(s.at[:19] > holds[chat][:19] and (s.who == "him" or s.tool in ("AskUserQuestion", "wrap_up") and s.result and not s.error) for s in turn.past):
        return ""
    if chat not in holds:
        fuel.keep("held", {**holds, chat: turn.at})
    return (f"{percent:.0f} % of the tank is gone and " + ("this is the kit's own work" if root == KIT else "he promoted no Goliath") + ": start nothing more. Commit what is open, then give him one card "
            f"(python3 {shlex.quote(str(KIT / 'adk/summon.py'))}): the one you would promote, what he can open of it and its price, or stop here. His answer opens the work again.")


STAY = r"\b(?:stop|pause|wait|hold on|pausa|espera|detente|det[eé]n(?:lo|te)?|hasta aqu[ií])\b"  # he says when it rests
PROMOTES = r"\b(?:appro\w+|promot\w+|aprueb\w+|aprob\w+|promuev\w+|promov\w+)"


def onward(turn):
    """His yes keeps the work going, and his no starts the pre-shift again: "reinicia el pre-shift si no fue promovido (presidential button promotion). trabaja mejorando calidad sin que lo empuje" (3336be3a, 2026-12-28).
    Of 129 real endings this holds 3, and the next message after each was his ("FACEPALM, it's all frozen", 1743b251); one that waits for another session, or for who ordered it, rests."""
    now, stretch = here(turn), turn.past[turn.began:]
    if not now.root or turn.goldfish or WORKTREE in turn.home or not stretch or turn.ordered_here or turn.running or any(map(turn.wakes, stretch)):
        return ""
    if fuel.read(fuel.host(turn), turn.at) >= (95 if now.state in flow.OPEN and now.root != KIT else CAP):  # `halved` lets nothing start there
        return ""
    his = typed(next((s.text for s in reversed(turn.past) if s.who == "him"), ""))
    if re.search(STAY, his, re.I) and not CORRECTS.search(his):
        return ""
    held = max((r["timestamp"] for r in turn.rows if r.get("isMeta") and str((r.get("message") or {}).get("content")).startswith("Stop hook feedback:\n[goal]")), default="")
    if held and not any(s.at > held and (s.who == "him" or not s.error and (s.tool in ("Edit", "Write", "NotebookEdit", "Agent", *START, *ORDER) or s.tool == "Bash" and written(str(s.given.get("command"))))) for s in turn.past):
        return ""  # nothing was made since: he would read the same reply twice (7aca9eb4, 2026-12-23)
    if now.state in flow.OPEN:
        why = goal(turn)
        return why and f"{why} He approved this and does not push it: go on, and write him nothing until it passes. What only he can decide goes in AskUserQuestion."
    import methods
    page = methods.shown(now.root, "onboard")
    asked_him = [s for s in stretch if s.tool == "AskUserQuestion" and not s.error and re.search(r"have been answered|The user answered", s.result[:80]) and re.search(PROMOTES, asked(s.given), re.I)]
    if now.state not in ("shadow", "won") or not asked_him or not page.is_file() or re.search(r"^Attempt: *3/3", page.read_text(errors="ignore"), re.M):
        return ""
    if any(re.search(r"\bmethods\.py\W+(?:retry|start) onboard\b", str(s.given.get("command"))) and not s.error for s in stretch[stretch.index(asked_him[-1]):]):
        return ""
    kit = shlex.quote(str(KIT / "adk"))
    return (f"He answered your card and nothing is promoted. If he pressed the button that promotes, name it now: python3 {kit}/flow.py name \"GOLIATH\" \"CHECK\" \"HIS WORDS\". "
            f"If he did not, the pre-shift starts again without his push: python3 {kit}/methods.py retry onboard \"WHAT HIS ANSWER CHANGES\", in {now.root}, and end it with one card.")


EVERY, UNREAD = 20, "The tank was not read in"  # minutes: 91 % went in 178 minutes, 10 % in 20 (2026-12-28)


def unread(turn):
    """The 10 % look hangs on get_usage, and one chat made 480 calls and read it once, at 94 % (cd0b61b7, 2026-12-27): the next piece of work waits for a reading. Only the desktop app has that tool, and a chat without it is held once in that time."""
    if turn.goldfish or turn.tool not in ("Bash", "Agent", "Edit", "Write") or not flow.campus(turn.home.split(WORKTREE)[0]) or next((r["entrypoint"] for r in reversed(turn.rows) if r.get("entrypoint")), "") != "claude-desktop":
        return ""
    window = (day(turn.at) - timedelta(hours=5)).strftime("%Y-%m-%dT%H:%M:%S")
    recent = [s for s in turn.past if s.at > window]
    since = next((s.at for s in reversed(recent) if s.tool == "get_usage" or UNREAD in s.result), recent[0].at if recent else turn.at)
    gone = minutes(since, turn.at)
    return f"{UNREAD} {gone:.0f} minutes of work. Call get_usage (ToolSearch loads it), do what its mark says, then repeat this call." if gone >= EVERY else ""


def look(event):
    """Every 10 % of the 5-hour tank: check the Goliath, add the row, show him one line. It never blocks."""
    turn = Turn(event)
    read = turn.tool == "get_usage" and five_hours(json.dumps(event.get("tool_response")))
    if not read:
        return
    tank, now = read[0], here(turn)
    fuel.save("desktop", *read)  # for his other chats, and for `halved`
    full = max(tank, week(json.dumps(event.get("tool_response")))) >= 95
    handoff = f" The tank is at 95 % or more: write the handoff in NEXT.md and move the open ticket now: {MOVE_TICKET}."
    if not now.root and not flow.campus(turn.home.split(WORKTREE)[0]):  # no campus; with one, its record cannot be read
        return
    his, since = shown(), ""
    line, context = his["unreadable"], "The kit could not read or check this campus's record, rail/shifts.csv: look at it."
    try:
        if now.root:
            last = float(now.pct or -1)
            if tank >= last and mark(tank) == mark(last):  # a lower percent is a new window
                if full and tank < 95:  # the week is full: told without a new row
                    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": handoff.strip()}}))
                return
            since = next((r["ts"] for r in reversed(flow.records(now.root)) if r["pct"]), "")
            fresh, late, mine = tank < last or last < 0, 0, took(turn, now)
            if now.state == "shadow":
                ideas = len(pool.waiting(now.root, "shadow"))
                line = his["shadow"] + (f" · {ideas} {his['hunt']}" if ideas else "")
                flow.log(now.root, "", "", "shadow", pct=f"{tank:g}")
            else:
                found = flow.probe(now.check, now.root)
                result = flow.verdict(now, found) if found != "running" else ""  # no answer yet is no row: the next reading looks again
                unseen = found == "found" and result == "reopened"
                if now.state == "won" and result not in ("red", ""):
                    result = flow.records(now.root)[-1]["result"]  # his grade stands
                if result:
                    flow.log(now.root, now.goliath, now.check, result, pct=f"{tank:g}")
                now = flow.goal(now.root)
                if read[1] and now.state in flow.OPEN and (flow.due(now) or ("x",))[0] == "":  # he gave none: the shift ends when the tank does
                    flow.write(now.root, now.goliath, day(read[1]).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "due")
                late = flow.late(now)
                line = (f"{his['late']} {late:.0f} h · " if late else "") + f"{his['goal']}: {' '.join(now.goliath.split())} · {his['unseen' if unseen else found]}"
            with contextlib.suppress(Exception):
                pool.sweep(now.root)
            open_ = len(pool.waiting(now.root, "ask"))
            step = flow.step(now.root, now, did(turn))
            context = f"Flow step: {step or 'none'}. Next: {MOVE[step]}."
            kit = shlex.quote(str(Path(flow.__file__).resolve()))
            if late and mine:
                context += f" It is late by {late:.0f} h. Show him next the smallest piece that runs; order nothing he cannot open."
            elif mine and flow.half(now):
                context += " Half of its time is gone and its check is red: order the smallest piece he can open now."
            bare = now.state in flow.OPEN and not flow.rooted(now)
            if open_:
                line += f" · {open_} {his['waiting']}"
                context += " " + pool.brief(now.root)
            if bare:
                line += f" · {his['rootless']}"
            if fresh and now.state != "won" or bare:
                context += (f" Plan this shift from its root: read what he typed last, and say which words ask for {'this Goliath' if now.goliath else 'the next Goliath'}. "
                            + (f'Then, in {now.root}: python3 {kit} root "HIS WORDS". If none do, it is a shadow: ask him once what he wants to open at the end.' if now.goliath
                               else f'Complete Shift Onboarding ({GUIDE}, section 3) and get his promotion first; only after his yes, in {now.root}: python3 {kit} name "GOLIATH" "CHECK" "HIS WORDS".'))
            if now.state == "reopened" and unseen:
                context += f' The check passes but does not see what he corrected: name one that fails on his words, from {now.root}: python3 {kit} name {shlex.quote(now.goliath)} "NEW CHECK"'
            if now.state == "derailed":
                context += ' It is derailed. Keep that check as it is; the next ticket is smaller: one thing the check names.'
    except Exception:
        pass  # the line says it could not look
    with contextlib.suppress(Exception):
        if now.root:
            context += audit(turn, now, tank, since)
    with contextlib.suppress(Exception):  # "facepalms must be healed every 10% to not derail the deadline" (d5282935, 2026-12-24)
        if heal := facepalm.next_heal():
            name, how, still = heal
            context += (f" Heal at this mark, before the next order: top recurring family is \"{name}\" ({len(still)} logged; {how}). "
                        "Find that fault in what you did since the last mark and put it right in one step, then go on with the Goliath: it never waits for this.")
    if full:
        context += handoff
    print(json.dumps({"systemMessage": f"{his['tank']} {tank:g} % · {line}",
                      "hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": f"Tank {tank:g} %. {context}"}}))


def is_antigravity(event):
    """True when the hook payload uses Antigravity Desktop's schema (hooks.md)."""
    return event.get("hookEventName") in ("SessionStart", "PreInvocation", "PreToolUse", "PostToolUse", "PostInvocation", "Stop") or (any(k in event for k in ("transcriptPath", "response", "conversationId", "lastUserInput", "toolCall")) and "transcript_path" not in event)


def last_planner_reply(event):
    """Reply text from the payload, or the current Antigravity turn's trailing PLANNER_RESPONSE."""
    if direct := str(event.get("last_assistant_message") or event.get("response") or event.get("draft_reply") or "").strip():
        return direct
    if not (tp := str(event.get("transcript_path") or event.get("transcriptPath") or event.get("rollout_path") or "")):
        return ""
    try:
        with open(tp, "rb") as chat:
            size, take = chat.seek(0, 2), 1 << 16
            while True:  # from the end, four times more each time: it stands in the last rows, and a chat may hold 159 MB
                chat.seek(max(0, size - take))
                for line in reversed(chat.read().split(b"\n")[take < size:]):
                    try:
                        row = json.loads(line.decode(errors="ignore"))
                    except ValueError:
                        continue
                    if row.get("type") == "PLANNER_RESPONSE":
                        return str(row.get("content") or "")
                    if row.get("type") in ("USER_INPUT", "GENERIC", "SYSTEM_MESSAGE", "user", "assistant"):  # the last two: a Claude chat holds no such reply
                        return ""
                if take >= size:
                    return ""
                take *= 4
    except OSError:
        return ""


def normalize(event):
    """Fill standard keys (`hook_event_name`, `transcript_path`, `session_id`, `prompt`, `tool_name`, `tool_input`, `last_assistant_message`) across hosts."""
    if not event.get("hook_event_name") and event.get("hookEventName"):
        event["hook_event_name"] = event["hookEventName"]
    if not event.get("transcript_path") and (tp := event.get("transcriptPath") or event.get("rollout_path")):
        event["transcript_path"] = tp
    if not event.get("session_id"):
        sid = event.get("conversation_id") or event.get("conversationId")
        event["session_id"] = str(sid) if sid else (Path(event["transcript_path"]).stem if event.get("transcript_path") else "x")
    if not event.get("prompt") and event.get("lastUserInput"):
        event["prompt"] = event["lastUserInput"]
    if not event.get("tool_name") and isinstance(tc := event.get("toolCall"), dict):
        event["tool_name"], event["tool_input"] = agy_call(tc.get("name"), tc.get("args"))
        if tc.get("id") and not event.get("tool_use_id"):
            event["tool_use_id"] = tc["id"]
    if not event.get("last_assistant_message") and (reply := last_planner_reply(event)):
        event["last_assistant_message"] = reply
    return event


def _turn_count(tp):
    if not tp:
        return -1
    try:
        lines = Path(tp).read_text(errors="ignore").splitlines()
    except OSError:
        return -1
    count = 0
    for line in lines:
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except ValueError:
            continue
        rtype = row.get("type")
        if (rtype == "USER_INPUT" and row.get("source") in (None, "USER_EXPLICIT")) or (rtype == "SYSTEM_MESSAGE" and row.get("source") == "SYSTEM"):
            count += 1
    return count


def _gate_file(event, gate, state_dir=None):
    folder = Path(state_dir) if state_dir is not None else Path(tempfile.gettempdir()) / "ystack-agy-hook-state"
    key = f"{event.get('session_id') or 'x'}:{gate}".encode("utf-8", "ignore")
    return folder / f"{hashlib.sha256(key).hexdigest()[:24]}.txt"


def already_fired(event, gate, state_dir=None):
    """True when this Stop/PostInvocation gate must not fire again for the current turn."""
    if event.get("stop_hook_active") or event.get("continuationActive"):
        return True
    if not is_antigravity(event) or (turn := _turn_count(event.get("transcript_path", ""))) < 0:
        return False
    try:
        return _gate_file(event, gate, state_dir).read_text().strip() == str(turn)
    except OSError:
        return False


def mark_fired(event, gate, state_dir=None):
    """Record that this Antigravity PostInvocation gate fired for the current USER_INPUT turn."""
    if not is_antigravity(event) or (turn := _turn_count(event.get("transcript_path", ""))) < 0:
        return
    path = _gate_file(event, gate, state_dir)
    with contextlib.suppress(OSError):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(str(turn))


def block_payload(event, reason):
    """Format a blocking Stop / PostInvocation hook response in the calling host's schema."""
    if is_antigravity(event) and event.get("hook_event_name") == "Stop":
        return {"decision": "continue", "reason": reason}  # its word for "do not end yet"
    if is_antigravity(event):
        return {"injectSteps": [{"systemMessage": {"systemMessage": reason}}], "terminationBehavior": "force_continue"}
    return {"decision": "block", "reason": reason}


_REPLY_CHECKS = (
    ("Plan de turno heading", r"(?mi)^#\s.*plan de turno"),
    ("module table (Se cumple cuando)", r"(?mi)^\|.*se cumple cuando.*\|"),
    ("Por implementar heading", r"(?mi)^#\s.*por implementar"),
    ("Por implementar is analysis, not a past report", r"(?is)^(?!.*por implementar\s*\n+[^\n]*\b(cambi[eé]|constru[ií]|agregu[eé]|hice|conect[eé]|corregí|arregl[eé])\b)"),
    ("Nivel table (Nivel | Solución)", r"(?mi)^\|\s*nivel\s*\|.*soluci[oó]n"),
    ("Scope row", r"(?mi)^\|.*\bscope\b.*\|"),
    ("Stretch row", r"(?mi)^\|.*\bstretch\b.*\|"),
    ("Opcional row with `Overkill:` and `no es solución`", r"(?mi)^\|.*\bopcional\b.*overkill:.*no es soluci[oó]n.*\|"),
    ("# Jornada heading", r"(?mi)^#\s.*jornada\s*$"),
    ("`**Tanque:**` line with a measured %", r"(?m)^\*\*Tanque:\*\*\s*5 h\s*\d+\s*%"),
    ("TLDR heading", r"(?mi)^#\s.*tldr:"),
)


def reply_gaps(text):
    """Names of missing sections or markup faults in a plain-text reply."""
    plan = [re.search(rx, text) for _, rx in _REPLY_CHECKS[:2]]
    found = [name for i, (name, rx) in enumerate(_REPLY_CHECKS) if not re.search(rx, text) and not (i < 2 and not any(plan))]
    if len(re.findall(r"(?m)^[^|#\n]*¿[^\n]*\?\s*$", text)) > 1:
        found.append("only one question")
    if re.search(r"(?m)^#+[ \t]*$", text):
        found.append("empty heading")
    found += [f"bold the label and key subject: {m.group(0)[:40]}" for m in re.finditer(r"(?mi)^\|\s*[^\w|\n]*\**\s*(scope|stretch|opcional|optional)\b.*$", text) if m.group(0).count("**") < 4]
    if any("❓" in line and not re.search(r"¿[^\n]*\?", line) for line in text.splitlines()):
        found.append("❓ on a line that is not a question")
    return found


def main(event):
    agy = is_antigravity(event)
    when = normalize(event).get("hook_event_name")
    if agy and event.get("cwd") and not flow.campus(event["cwd"]):
        print("{}")
        return 0  # Antigravity hooks stay strictly scoped to /kit-registered campuses
    if when == "SessionStart":
        lines = [*(f"- {line}" for line in (FIRST, *(check.__doc__ for *_, check in RULES)))]
        lines += filter(None, (seat(event), briefing(event)))
        text = "\n".join(lines)
        print(json.dumps({"injectSteps": [{"systemMessage": {"systemMessage": text}}]}, ensure_ascii=False) if agy else text)
    elif when in ("UserPromptSubmit", "PreInvocation"):
        if agy and int(event.get("invocationNum") or 0) != 0:
            print("{}")
            return 0  # Antigravity PreInvocation fires before every model call; inject only at turn start
        words = bare(event.get("prompt") or "")
        with contextlib.suppress(Exception):
            if NOTE.match(words) and (his := mail.heard(words, event.get("session_id", ""))):
                print(json.dumps({"injectSteps": [{"systemMessage": {"systemMessage": his}}]} if agy else {"hookSpecificOutput": {"hookEventName": when, "additionalContext": his}}, ensure_ascii=False))
                return 0
        with contextlib.suppress(Exception):
            if items(event.get("prompt") or "") and NOTE.match(words):
                before = Turn(event).past
                if before and (before[-1].text == event["prompt"] or before[-1].who == "note" and items(before[-1].text) == items(event["prompt"])):
                    before = before[:-1]
                if stale(event["prompt"], before):
                    msg = f"{EXCEPTION}. Unless you find something broken, finished or his to decide, write him nothing: no text, no recap, no TLDR. Keep what will wake you, and end."
                    print(json.dumps({"injectSteps": [{"systemMessage": {"systemMessage": msg}}]} if agy else {"hookSpecificOutput": {"hookEventName": when, "additionalContext": msg}}, ensure_ascii=False))
                    return 0
        if not NOTE.match(words):
            said = [corrected_now(event, typed(words))] if (corrected := CORRECTS.search(typed(words))) else []
            with contextlib.suppress(Exception):
                if root := here(Turn(event)).root:
                    said.append(pool.heard(root, typed(words), event.get("session_id", "")))
            with contextlib.suppress(Exception):
                said.append(small(typed(words)))
            with contextlib.suppress(Exception):
                said.append(skilled(typed(words)))
            with contextlib.suppress(Exception):
                said.append(answered(event))
            if said := "\n".join(filter(None, said)):
                print(json.dumps({"injectSteps": [{"systemMessage": {"systemMessage": said}}]} if agy else {"hookSpecificOutput": {"hookEventName": when, "additionalContext": said}}, ensure_ascii=False))
            elif agy:
                print("{}")
            with contextlib.suppress(OSError):  # a record that cannot be written never holds his message
                judged(event, words, bool(corrected))
        elif agy:
            print("{}")
    elif when == "PostToolUse":
        if agy:
            print("{}")
        else:
            look(event)
    else:
        turn, news, words, faults = Turn(event), "", "", []
        with contextlib.suppress(Exception):  # a letter that cannot be kept or read never stops the work
            mail.post(turn)
            if when == "PreToolUse":
                mail.keep(turn)
                news = mail.take(turn)
                words = "" if news or turn.goldfish else mail.heard("\n".join(s.text for s in turn.now if s.who == "note"), event.get("session_id", ""))
        ending = when in ("Stop", "PostInvocation")
        if when == "Stop" and not already_fired(event, "summon"):  # it holds an ending: without buttons he has nothing to press (404070eb, 2026-12-28)
            with contextlib.suppress(Exception):
                if poll(turn) and (why := next((why for name, why in refusals(turn, []) if name == "summon"), "")):
                    mark_fired(event, "summon")
                    print(json.dumps(block_payload(event, f"[summon] {why}"), ensure_ascii=False))
                    return 0
        if when == "Stop" and not (agy and already_fired(event, "goal")):
            with contextlib.suppress(Exception):
                if why := onward(turn):
                    mark_fired(event, "goal")
                    print(json.dumps(block_payload(event, f"[goal] {why}"), ensure_ascii=False))
                    return 0
        found = None if ending else ("mail", news) if news else ("main", held) if when == "PreToolUse" and (held := shelf(turn)) else ("stray", held) if when == "PreToolUse" and (held := stray(turn)) else ("tank", held) if when == "PreToolUse" and (held := halved(turn) or unread(turn)) else ("check", held) if when == "PreToolUse" and turn.tool == "Bash" and (held := unproved(turn)) else first(turn, faults)
        if ending and turn.torn:
            faults.append(f"{turn.torn} line{'s' * (turn.torn > 1)} of this chat cannot be read, and {'were' if turn.torn > 1 else 'was'} skipped")
        if not found:
            with contextlib.suppress(Exception):  # what this turn leaves open stays after it
                if ending and not turn.goldfish and (root := here(turn).root):
                    pool.harvest(turn, root)
            if agy:
                print(json.dumps({"decision": "allow"} if when in ("PreToolUse", "Stop") else {}))
                return 0
            said = "\n".join(filter(None, (hint(turn), words))) if when == "PreToolUse" else ""
            out = {**({"systemMessage": "The kit: " + "; ".join(faults)} if faults else {}), **({"hookSpecificOutput": {"hookEventName": when, "additionalContext": said}} if said else {})}
            if out:
                print(json.dumps(out))
            return 0
        if words:  # they were handed over already: a refusal carries them, or they are lost
            found = found[0], f"{found[1]}\n{words}"
        if agy:
            print(json.dumps({"decision": "deny", "reason": f"[{found[0]}] {found[1]}"}, ensure_ascii=False))
            return 0
        if "ticket" in found[0] or "] [" in found[0]:  # when two kits refuse one start only the first is shown; the context of both arrives, so once is enough
            print(json.dumps({"hookSpecificOutput": {"hookEventName": when, "permissionDecision": "deny", "permissionDecisionReason": f"[{found[0]}] Refused; the whole of it is in this hook's context.",
                                                     "additionalContext": found[1] if "] [" in found[0] else f"[{found[0]}] {found[1]}"}}))
            return 0
        print(f"[{found[0]}] {found[1]}", file=sys.stderr)
        return 2
    return 0


def settings():
    door = shlex.quote(str(Path(__file__).resolve()))  # python exits 2 on a missing file, and 2 refuses every tool: gone, it is told
    gone = shlex.quote(json.dumps({"systemMessage": f"The kit is gone from {Path(__file__).resolve().parent}: nothing is checked here"}))
    hook = [{"hooks": [{"type": "command", "command": f"if [ -f {door} ]; then python3 {door}; else echo {gone}; fi", "timeout": 20}]}]
    hooks = {when: hook for when in ("SessionStart", "UserPromptSubmit", "Stop")}
    hooks["PreToolUse"] = [{"matcher": "^Bash$", "hooks": [{**hook[0]["hooks"][0], "onFailure": "block"}]}, {"matcher": "^(?!Bash$)", **hook[0]}]  # out of time, it holds the shell and nothing else
    hooks["PostToolUse"] = [{"matcher": "mcp__.*get_usage", **hook[0]}]  # no other tool pays for a hook
    return json.dumps({"hooks": hooks})


if __name__ == "__main__":
    if sys.argv[1:] == ["settings"]:
        print(settings())
    else:
        raw = sys.stdin.read()
        if sys.argv[1:] == ["plugin"]:  # the plugin is on in every folder of his; the kit holds only the ones he registered
            with contextlib.suppress(ValueError, AttributeError):
                if not flow.campus(json.loads(raw).get("cwd") or "."):
                    sys.exit(0)
        try:
            code = main(json.loads(raw))
        except Exception as broken:
            code = fault(broken, raw)
        sys.exit(code)
