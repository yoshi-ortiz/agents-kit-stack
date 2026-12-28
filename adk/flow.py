"""flow: kit > project > implement > ship > check > fix, and the one Goliath of a campus with the check that proves it.

  python3 adk/flow.py                          step: goliath: check
  python3 adk/flow.py register                 this folder is a campus of his: only then is its record read or a check run
  python3 adk/flow.py name "GOLIATH" "CHECK" "HIS WORDS"   the root of it: what he typed this week that asks for this. CHECK is a shell command that must fail today
                         --by "2026-12-24 18:00"   its date, in his time, when HIS WORDS speak of one; with none, the reset of the tank
  python3 adk/flow.py root "HIS WORDS"         the same words, for a Goliath that was named without them
  python3 adk/flow.py check                    run it and add the result to rail/shifts.csv
  python3 adk/flow.py drop "HIS WORDS"         only he gives up a Goliath
  python3 adk/flow.py grade WORD               his grade: aight, ok, win, epic win, eureka, eureka level
His words and his grade count only when he typed them in a chat since then. Exit 2 when refused."""
import contextlib
import csv
import fcntl
import hashlib
import json
import math
import os
import re
import signal
import subprocess
import sys
import time
from collections import namedtuple
from datetime import datetime, timedelta, timezone
from pathlib import Path

CAMPUSES = Path.home() / ".claude/campuses.json"  # the folders he registered: a cloned repo cannot steer or run anything
CHATS = Path.home() / ".claude/projects"
INSIDE = re.compile(r"\bgol+iath?s?\b|\bgigantes?\b|\bgiants?\b|\bgoldfish\b|\bbabysitters?\b|\bcampus\b", re.I)  # "those cards are not using neutral project management vocabulary, so golliath promotion makes no sense for the final users" (65bde27b, 2026-12-28)
READ = " Only what he types or presses in Claude Code is read: in Antigravity an agent can send a message that is filed as his (3c94743d, 2026-12-27). If he said it there, tell him so and ask for one press in Claude Code."
ROOTS = Path.home() / ".claude/adk/roots.json"  # {campus: [goliath, his words]}; private, so not in the campus
CHECKS = Path.home() / ".claude/adk/checks"  # the last answer of each check, for the hooks
WEEK = 7 * 86400
LONG = 300  # seconds for a check to end. A hook waits 15 and reads the answer later: the real one of loklik takes 65 to 90
COLUMNS = ["ts", "shift", "pct", "golliath", "walk", "result"]  # golliath and walk as the old records spell them
WON = ("ok", "win", "epic win", "eureka", "eureka level")
DATES = ("due", "half", "late")  # rows about the date, with the date in `walk`: they never say where the Goliath stands
OPEN = ("hunting", "derailed", "reopened")  # reopened: he corrected it after its check passed
CHECK = re.compile(r"\b(?:pytest|unittest|vitest|jest|playwright|tsc|ruff|eslint|xcodebuild)\b|\b(?:npm|pnpm|yarn|bun)(?: run)? (?:test|lint|build|check|typecheck)|\b(?:cargo|go|swift) (?:test|build|check|vet)\b|node --test|(?:check|replay|\w+_test|test_\w+)\.py\b")
RUNNER = re.compile(r"(?:(?:\w+=\S*|time|env|command|exec|timeout \S+|uv run|poetry run|npx|bunx|pnpm exec|(?:\S*/)?python[\d.]*(?: -(?!c\b)\w+)*)\s+)*(?:[\w.~/-]*/)?")  # what may stand before a check's own name
MONTHS = ("jan(?:uary)?|enero|ene", "feb(?:ruary|rero)?", "mar(?:ch|zo)?", "apr(?:il)?|abr(?:il)?", "mayo?", "june?|junio", "july?|julio", "aug(?:ust)?|ago(?:sto)?", "sept?(?:ember|iembre)?", "oct(?:ober|ubre)?", "nov(?:ember|iembre)?", "dec(?:ember)?|dic(?:iembre)?")
MONTH = "|".join(MONTHS)
NTH = r"(?:st|nd|rd|th)?"
TIMELY = r"\d{1,2}:\d\d|\d{4}-\d\d|\b(?:\d{1,2}|an?|one|two|three|four|five|six|una?|dos|tres|cuatro|cinco|seis) ?(?:am|pm|h|hrs?|hours?|minutes?|days?|weeks?|horas?|minutos?|d[ií]as?|semanas?)\b|" + rf"\b(?:{MONTH}) \d{{1,2}}{NTH}\b|\b\d{{1,2}}{NTH} (?:de |of )?(?:{MONTH})\b|\b(?:by|in|before|until|en|para|antes de) (?:{MONTH})\b" + r"|\beod\b|\bend of (?:the )?day\b|\b(?:more time|deadline|tomorrow|tonight|today|midnight|noon|(?:next|this|end of the) (?:week|month|day)|(?:mon|tues|wednes|thurs|fri|satur|sun)day|m[aá]s tiempo|fecha|plazo|ma[ñn]ana|hoy|medianoche|semana|lunes|martes|mi[eé]rcoles|jueves|viernes|s[aá]bado|domingo)\b"  # words that speak of a date
NO = r"do not|don.?t|dont|never|not|no|without|nunca|sin"
COMMON = set("this that with from into para esta este como todo genius goldfish elephant lead session start build work task ticket page screen pantalla".split())  # shared by any two orders
UNIT = r"(?:hours?|days?|weeks?|horas?|d[ií]as?|semanas?)"
ENDS = r"(?=\s*(?:$|[,.;:!)]|(?:then|now|please|instead|to finish|por favor|entonces)\b))"
MOVES = (rf"\b(?:give|need|want|take|dale|d[ae]me|damos|necesit\w+|quier\w+)\b(?: \w+){{0,2}} (?:more time|m[aá]s tiempo|(?:\w+ )?(?:more|m[aá]s) {UNIT}|\w+ {UNIT} (?:more|m[aá]s)){ENDS}"
         rf"|\b(?:move|change|push|extend|postpone|mueve|cambia|aplaza|pasa|extiende)\b(?: \w+){{0,2}} (?:date|deadline|fecha|plazo)(?: de entrega)?(?:{ENDS}| (?:to|al?|para|until|hasta)(?: el| la| las)? (?:{TIMELY}))"
         rf"|\b(?:make it|que sea|d[eé]jalo para|p[aá]salo al?|mu[eé]velo al?)(?: by| for| on| at| el| para| la| las)* (?:{TIMELY})")  # words that move the date itself
BY = r"\b(?:by|until|before|para|antes|hasta)\b[^,.;!?]{0,12}?"  # what stands before a date that is one for the work
DROP = r"(?:drop|give up(?: on)?|abandon|cancel|scrap|discard|abandona(?:lo|la)?|cancela(?:lo|la)?|descarta(?:lo|la)?|suelta(?:lo|la)?|su[eé]lta(?:lo|la))"  # these need no name
LEAVE = r"(?:forget|leave|stop|olv[ií]da(?:te)?|deja)"  # these do: "leave it" and "stop" are said of anything
FILL = set("ok okay yes no please por favor just then now for the a an it this that one all about goal goliath today already so well pues ya ahora si sí bueno mejor entonces el la lo los las ese esa eso esto este esta de del con meta hoy me i want to let us we lets".split())
TESTS = (r"\W*(?:(?:ok|okay|yes|no|s[ií]|please|por favor|now|ahora|then|mejor|and|y|\d+|you should|i want (?:you )?to|i need you to|quiero que|necesito que) )*"
         r"(?:(?:change|replace|swap|update|rewrite|cambi[ae]\w*|reemplac?z?[ae]\w*|actuali[cz][ae]\w*)(?: [\w-]+){0,3}|(?:use|usa|pon|uses)(?: [\w-]+)? (?:another|new|other|different|otr[ao]|nuev[ao])(?: [\w-]+)?)"
         r" (?:checks?|tests?|proof|exam|prueba|examen|comprobaci[oó]n)\b")  # a part of his message that orders another check; "run the tests" orders none
DAYS = ("mon|lunes", "tues|martes", "wednes|mi[eé]rcoles", "thurs|jueves", "fri|viernes", "satur|s[aá]bado", "sun|domingo")
COUNT = {w: n for n, words in enumerate(("a an un una one", "two dos", "three tres", "four cuatro", "five cinco", "six seis"), 1) for w in words.split()}
RED = re.compile(r"Exit code [1-9]|\bFAILED\b|\b[1-9]\d* (?:failed|failing)\b")
MAIN = re.compile(r"\bgit push\b[^\n;&|]*\bmain\b|\bgh pr merge\b|\bgit (?:checkout|switch) main\b[^\n]*\bgit merge\b")
PICTURE = re.compile(r"\.(?:png|jpe?g|gif|webp|mp4)\b", re.I)
Goal = namedtuple("Goal", "state goliath check pct root at", defaults=("",))  # at: when its last row was added


def checked(step):
    """This call ran a check to its end: the check is the program of a part of the command, not a file it reads."""
    parts = re.split(r"[;&|\n]+", str(step.given.get("command", "")))
    return not re.search(r"running in background", step.result[:200]) and any(CHECK.match(part, RUNNER.match(part).end()) for part in map(str.strip, parts))


def happened(rows):
    """(when, what) of each thing that moved the work, oldest first: ask, wrong, edit, green, red, main, picture."""
    from door import CORRECTS  # here, not above: rules and turn import this file
    from rules import CODE, written
    from turn import steps, typed
    for s in steps([{**r, "isSidechain": False, "isMeta": r.get("isMeta") or r.get("isSidechain")} for r in rows]):  # a goldfish's work counts for its lead; its brief is not his voice
        command = str(s.given.get("command", ""))
        if s.who == "him":
            yield s.at, "wrong" if CORRECTS.search(typed(s.text)) else "ask"
        if s.tool in ("Edit", "Write") and re.fullmatch(CODE, Path(str(s.given.get("file_path"))).name) or command and written(command):
            yield s.at, "edit"
        if checked(s):
            yield s.at, "red" if s.error or RED.search(s.result) else "green"
        if MAIN.search(command) and not RED.search(s.result):
            yield s.at, "main"
        if s.tool == "SendUserFile" and PICTURE.search(str(s.given.get("files"))):
            yield s.at, "picture"


def registered():
    """His campuses, or None when the file is there and is not a list of folders."""
    try:
        listed = json.loads(CAMPUSES.read_text())
        return {str(Path(folder).resolve()) for folder in listed} if isinstance(listed, list) else None
    except FileNotFoundError:
        return set()
    except (OSError, ValueError, TypeError):
        return None


def campus(cwd):
    """The nearest registered folder, or None. A goldfish worktree has no Goliath of its own."""
    here, known = Path(cwd).resolve(), registered() or set()
    for folder in (here, *here.parents):
        if str(folder) in known:
            return folder
        if (folder.parent.parent.name, folder.parent.name) == (".claude", "worktrees"):
            return None


def records(root):
    path = root / "rail/shifts.csv"
    return list(csv.DictReader(path.open(newline=""))) if path.exists() else []


def readings(rows):
    """The rows, with one for each red that two sessions read in the same 10 % of tank."""
    out = []
    for r in rows:
        same = out and r["result"] == out[-1]["result"] == "red" and r["walk"] == out[-1]["walk"] and r["pct"] and out[-1]["pct"]
        if not same or float(r["pct"]) // 10 != float(out[-1]["pct"]) // 10:
            out.append(r)
    return out


def goal(root):
    """Where the Goliath of this campus stands. The rows alone decide."""
    every = [r for r in records(root) if r["result"] not in DATES] if root else []
    last = every[-1] if every else {"result": "dropped"}
    pct = next((r["pct"] for r in reversed(every) if r["pct"]), "")
    if last["result"] in ("red", "aight", "unreadable"):
        reds = [(r["result"], r["walk"]) for r in readings(every)[-3:]] == [("red", last["walk"])] * 3  # named, then red twice
        state = "derailed" if reds else "hunting"
    else:
        state = {"pass": "built", "reopened": "reopened"}.get(last["result"], "won" if last["result"] in WON else "shadow")
    at = last.get("ts") or ""
    return Goal(state, "", "", pct, root, at) if state == "shadow" else Goal(state, last["golliath"], last["walk"], pct, root, at)


def due(goal):
    """(its date in UTC or '', the notes made about that date), from the last `due` row; None when it was named before dates."""
    if not goal.root or not goal.goliath:
        return None
    mine = [r for r in records(goal.root) if r["golliath"] == goal.goliath and r["result"] in DATES]
    last = max((i for i, r in enumerate(mine) if r["result"] == "due"), default=None)
    return None if last is None else (mine[last]["walk"], [r["result"] for r in mine[last:]])


def when(text):
    """His local time as UTC, or None when it is no date."""
    for shape in ("%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M", "%Y-%m-%d"):
        with contextlib.suppress(ValueError):
            day = datetime.strptime(text, shape)
            return (day if "%H" in shape else day.replace(hour=23, minute=59)).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return None


def late(goal):
    """Hours past its date while its check has not passed, or 0. The miss is written once for each date, whoever looks first."""
    known = due(goal) if goal.state in OPEN else None
    if not known or not known[0]:
        return 0
    from turn import minutes
    hours = minutes(known[0], datetime.now(timezone.utc).isoformat()) / 60
    if hours <= 0:
        return 0
    note(goal, "late")
    return hours


def note(goal, what):
    """Add this note about the date unless it is there; one session at a time. True when this call added it."""
    with (goal.root / "rail/shifts.csv").open("a") as held:
        fcntl.flock(held, fcntl.LOCK_EX)
        date, notes = due(goal)
        if what in notes:
            return False
        write(goal.root, goal.goliath, date, what, held=True)
        return True


def half(goal):
    """True once, when half of its time is gone and it is still open."""
    known = due(goal) if goal.state in OPEN else None
    if not known or not known[0] or known[1] != ["due"]:
        return False
    from turn import minutes
    born = next(r["ts"] for r in records(goal.root) if r["golliath"] == goal.goliath)
    if minutes(born, datetime.now(timezone.utc).isoformat()) < minutes(born, known[0]) / 2:
        return False
    return note(goal, "half")


def deliveries(rows):
    """(on time, all that had a date and were delivered or missed) of one campus."""
    ended = {}
    for r in rows:
        if r["result"] == "due" and r["walk"]:
            ended.setdefault(r["golliath"], "")
        elif r["golliath"] in ended and ended[r["golliath"]] != "late" and r["result"] in ("late", "pass"):
            ended[r["golliath"]] = r["result"]
    return sum(e == "pass" for e in ended.values()), sum(map(bool, ended.values()))


def run(check, root, limit=15, out=None):
    """found, none (it ran and failed) or unreadable (it could not tell). Only for a root that campus() returned, or a copy of it. What it prints goes to the file `out`."""
    try:
        with open(out or os.devnull, "w") as said:
            child = subprocess.Popen(check, shell=True, cwd=root, stdin=subprocess.DEVNULL, stdout=said, stderr=subprocess.STDOUT, start_new_session=True)
    except OSError:
        return "unreadable"
    try:
        code = child.wait(timeout=limit)
    except subprocess.TimeoutExpired:
        code = None
    with contextlib.suppress(ProcessLookupError):  # nothing of the group is left
        for _ in range(50):  # one signal can miss a child that is just being started
            with contextlib.suppress(PermissionError):  # macOS says this of a process that is still ending
                os.killpg(child.pid, signal.SIGKILL)  # the shell and all it started
            time.sleep(.01)
    # shortcut: a child that calls setsid leaves the group and survives this
    child.wait()
    return "found" if code == 0 else "unreadable" if code in (None, 126, 127) else "none"


def kept(check, root):
    """The file with the last answer of this check in this folder."""
    return CHECKS / f"{hashlib.sha256(f'{root}\n{check}'.encode()).hexdigest()[:16]}.json"


def code(root):
    """A name for the exact state of the code: its commit and each file that differs. '' when git cannot say. The record is not code."""
    git = lambda *words: subprocess.run(["git", *words], cwd=root, capture_output=True, text=True)
    try:
        seen = git("status", "--porcelain=v1", "-z", "-uall", "--", ".", ":(exclude)rail/shifts.csv")
    except OSError:
        return ""
    if seen.returncode:
        return ""
    files = []
    for name in seen.stdout.split("\0"):
        with contextlib.suppress(OSError):
            at = (root / name[3:]).stat()
            name += f" {at.st_mtime_ns} {at.st_size}"
        files.append(name)
    return hashlib.sha256("\n".join([git("rev-parse", "HEAD").stdout, *files]).encode()).hexdigest()


def settle(check, root):
    """Run it to its end and keep the answer with the code it saw."""
    path, saw = kept(check, root), code(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"code": saw, "pid": os.getpid(), "at": time.time()}))
    found = run(check, root, LONG)
    path.write_text(json.dumps({"code": saw, "found": found, "at": time.time()}))
    return found


def probe(check, root, limit=15):
    """What a hook asks: as `run`, or running. A check slower than `limit` goes on by itself, one at a time, and a later look reads its answer while the code is the same. An answer about other code is no answer."""
    root, ends, child = Path(root), time.monotonic() + limit, None

    def last():
        with contextlib.suppress(OSError, ValueError):
            return json.loads(kept(check, root).read_text())
        return {}

    if not root.is_dir():
        return "unreadable"
    while True:
        answer = last()
        if child and child.poll() is not None:
            return child.stdout.read().strip() or "unreadable"
        if not child and "found" in answer and answer["code"] and answer["code"] == code(root):
            return answer["found"]
        if not child and not going(answer):
            child = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "settle", check, str(root), str(CHECKS)], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, start_new_session=True)
        if time.monotonic() > ends:
            return "running"
        time.sleep(.05)


def going(answer):
    """That run has not ended."""
    if "pid" not in answer or time.time() - answer["at"] > LONG + 60:
        return False
    try:
        os.kill(answer["pid"], 0)
    except OSError:
        return False
    return True


def verdict(now, found):
    """The row an answer of the check adds. A check that did not see what he corrected cannot close it."""
    result = {"found": "pass", "none": "red", "unreadable": "unreadable"}[found]
    return "reopened" if now.state == "reopened" and result != "red" else result


def log(root, goliath, check, result, pct=""):
    """Add one row; never edit one. A result that comes after the date first leaves its miss."""
    with contextlib.suppress(Exception):  # a record nobody can read still takes the row
        late(goal(root))
    write(root, goliath, check, result, pct)


def write(root, goliath, check, result, pct="", held=False):
    """Add the row, one session at a time; `held` when the caller has the record locked."""
    path = root / "rail/shifts.csv"
    path.parent.mkdir(exist_ok=True)
    new = not path.exists() or not path.stat().st_size
    torn = not new and not path.read_bytes().endswith(b"\n")  # a row added to a cut-off one would be lost in it
    with path.open("a", newline="") as f:
        if not held:
            fcntl.flock(f, fcntl.LOCK_EX)
        if torn:
            f.write("\n")
        out = csv.writer(f, lineterminator="\n")
        if new:
            out.writerow(COLUMNS)
        now = time.gmtime()
        out.writerow([time.strftime("%Y-%m-%dT%H:%M:%SZ", now), time.strftime("%Y-%m-%d", now), pct, goliath, check, result])


def step(root, goal, did):
    """The step this session is in, from what happened in it; '' when nothing is left."""
    if not root:
        return "kit"
    if goal.state == "shadow":
        return "project"
    if "wrong" in did and "green" not in did[len(did) - did[::-1].index("wrong"):]:
        return "fix"
    if "edit" not in did and goal.state in OPEN:
        return "implement"
    if goal.state != "won" and "picture" not in did[len(did) - did[::-1].index("edit") if "edit" in did else 0:]:
        return "ship"
    return "check" if goal.state in OPEN else ""


def pressed(steps):
    """(his words, the question whose button they are, or '') for each message of his: a press arrives as the label of the button."""
    return ((said, ask) for said, ask, _ in answers(steps))


def answers(steps):
    """`pressed`, with the time of each."""
    from turn import asked, typed
    flat = lambda given, key, name: [" ".join(str(a.get(name)).lower().split()) for a in given.get(key) or [] if isinstance(a, dict) and a.get(name)]
    ask, labels, lines = "", (), ()
    for s in steps:
        if s.tool == "wrap_up":  # a press on the steps of a plan sends their lines
            ask, labels, lines = asked(s.given), flat(s.given, "actions", "label"), flat(s.given, "steps", "text")
        elif s.picks:  # a card he answered
            yield from ((re.sub(r"^\(recommended\) ", "", said), question, s.at) for said, question in s.picks)
            ask, labels, lines = "", (), ()
        elif s.who == "him":
            said = " ".join(typed(s.text).lower().split())
            yield said, ask if said in labels or any(line in said for line in lines) else "", s.at
            ask, labels, lines = "", (), ()


def chats(since):
    """The rows he may have written since then, one list for each chat; not what a script or another session sent."""
    from turn import day, steps
    start, first = day(since).timestamp() if since else 0, since[:19]  # times are filed in UTC, all in one form: compared as text
    for path in CHATS.glob("*/*.jsonl"):
        if path.stat().st_mtime < start:
            continue
        kept, before = [], None  # before: the question that was waiting for him when this began
        for line in path.read_text(errors="ignore").split("\n"):
            if line.endswith("}") and ('"toolUseResult"' not in line or '"answers"' in line and '"questions"' in line) and ('"user"' in line or "queued_command" in line or "User (voice)" in line or 'wrap_up"' in line):
                try:
                    row = json.loads(line)
                except ValueError:  # a broken line is nobody's word
                    continue
                if "toolUseResult" in row and not cards(row):
                    continue
                if not row.get("timestamp") or str(row.get("entrypoint")).startswith("sdk"):
                    continue
                if row["timestamp"][:19] >= first:
                    kept.append(row)
                else:
                    seen = steps([row])  # a notice of the app is not his answer
                    before = row if any(s.tool == "wrap_up" for s in seen) else None if any(s.who == "him" for s in seen) or cards(row) else before
        yield [before, *kept] if before and kept else kept


def cards(row):
    """[(his answer, the question it chose a button of, or '')] of a card he answered (AskUserQuestion), as the app files it."""
    kept = row.get("toolUseResult")
    if row.get("type") != "user" or row.get("isSidechain") or not isinstance(kept, dict) or not isinstance(kept.get("answers"), dict) or not isinstance(kept.get("questions"), list):
        return []
    found = []
    for q in kept["questions"]:
        if isinstance(q, dict) and (said := kept["answers"].get(q.get("question"))):
            labels = {str(o.get("label")) for o in q.get("options") or [] if isinstance(o, dict)}
            chosen = str(said) in labels or all(part in labels for part in str(said).split(", "))  # what he chose was written by the session; the rest he typed
            found.append((" ".join(str(said).lower().split()), q["question"] if chosen else ""))
    return found


def his(since):
    """`pressed` for what he typed in any chat since that time, in lower case, and what he wrote or chose on a card."""
    from turn import steps
    for rows in chats(since):
        yield from pressed(steps([row for row in rows if "toolUseResult" not in row]))
        for row in rows:
            yield from cards(row)


def days(since):
    """The days on which he wrote, since then."""
    from turn import steps, typed
    return {s.at[:10] for rows in chats(since) for s in steps(rows) if s.who == "him" and typed(s.text)}


def refusing(words):
    """Every part of it says no: "not now", "do not start it"; "no, build the page" orders something."""
    parts = [p for p in re.split(r"[,.;:!?\n]+", words) if re.search(r"\w", p)]
    return bool(parts) and all(re.match(rf"\W*(?:please |por favor )?(?:{NO}|nope|stop|wait|later|cancel|espera|luego|ahora no|todav[ií]a no)\b", p, re.I) for p in parts)


def orders(words, order):
    """A part of these words opens with this order, and is no question."""
    return any(re.match(order, part.strip(), re.I) for part in re.findall(r"[^,.;:!?()\n]+(?![^,.;:!()\n]*\?)", words))


def denied(before):
    """What stands before some words of his turns them round: "do not, under any circumstance, start the job" and "why did you start the job" do not order "start the job"; "no, start the job" does."""
    return bool(re.search(r"\b(?:do not|don.?t|dont|never|not|\w+n['\u2019]t|(?:is|was|are|do|does|did|ca|wo|would|could|should)nt|without|nunca|tampoco|hardly|far from|why|por qu[eé])\b[^.;:!?]*$|\b(?:no|sin)\b[^,.;:!?]*$", before))


def shares(words, about):
    """The first five letters of a word of four or more in both, but for those any two orders share."""
    stems = lambda text: {w[:5] for w in re.findall(r"\w{4,}", text.lower())} - {w[:5] for w in COMMON}
    return bool(stems(words) & stems(about))


def gives_up(words, since, goliath):
    """He drops this Goliath: a press that says yes to `Drop GOLIATH?`, or a message that says so and nothing else."""
    words, plain = " ".join(words.lower().split()), " ".join(goliath.lower().split())
    named = {w[:5] for w in re.findall(r"\w{4,}", plain)}

    def only(said):
        if "?" in said or refusing(said):
            return False
        rest = re.sub(rf"\b(?:{DROP}|{LEAVE})\b", " ", said, count=1)
        left = [w for w in re.findall(r"\w+", rest) if w not in FILL]
        return rest != said and all(len(w) > 3 and w[:5] in named for w in left) and bool(left or re.search(rf"\b{DROP}\b", said))
    for said, ask in his(since):
        if ask:
            if words == said and re.fullmatch(rf"¿?(?:(?:do|shall|should) i )?(?:drop|suelto|abandono) {re.escape(plain)}\?", ask.strip(), re.I) and not refusing(said) and (re.match(AFFIRMS, said) or re.match(rf"\W*{DROP}\b", said)):
                return True
        elif only(said) and (words == said or len(words.split()) > 2 and words in said):
            return True
    return False


def latest(words, at):
    """The last moment his words allow, in UTC, read from when he typed them: a date with its month before a day of the week, and the nearest of several. Words that name no day, like "more time", allow a week."""
    said, words, dates, days = datetime.fromisoformat(at[:19] + "+00:00").astimezone(), words.lower(), [], []
    end = lambda day: day.replace(hour=23, minute=59, second=59)
    for y, m, d in re.findall(r"\b(\d{4})-(\d\d)-(\d\d)\b", words):
        with contextlib.suppress(ValueError, OverflowError):
            dates.append(end(datetime(int(y), int(m), int(d)).astimezone()))
    for n, name in enumerate(MONTHS, 1):
        for a, b in re.findall(rf"\b(?:{name}) (\d{{1,2}}){NTH}\b|\b(\d{{1,2}}){NTH} (?:de |of )?(?:{name})\b", words):
            with contextlib.suppress(ValueError):
                day = end(datetime(said.year, n, int(a or b)).astimezone())
                dates.append(day if day >= said else end(datetime(said.year + 1, n, int(a or b)).astimezone()))
    for n, name in enumerate(DAYS):
        if re.search(rf"\b(?:{name})(?:day)?\b", words):
            days.append(end(said + timedelta(days=(n - said.weekday()) % 7 or 7)))
    number = "|".join((r"\d{1,2}", *COUNT))
    for past, n, unit in re.findall(rf"(\b(?:for|since|hace|desde)(?: hace)? )?\b({number}) ?(?:more |m[aá]s )?(h|hrs?|hours?|minutes?|days?|weeks?|horas?|minutos?|d[ií]as?|semanas?)\b", words):
        if not past:  # "broken for 6 weeks" gives no time
            size = {"h": 3600, "m": 60, "d": 86400, "w": WEEK, "s": WEEK}[unit[0]]
            days.append(said + timedelta(seconds=math.ceil(1.1 * size * (COUNT.get(n) or int(n)))))  # "in two hours" is not to the minute
    if re.search(r"\b(?:tomorrow|ma[ñn]ana)\b", words):
        days.append(end(said + timedelta(days=1)))
    if re.search(r"\b(?:next week|(?:pr[oó]xima|otra) semana|semana que viene)\b", words):
        days.append(end(said + timedelta(days=14)))
    if re.search(r"\bend of (?:the |this )?week\b|\bweekend\b|\bfin(?:al)? de (?:la )?semana\b|\bthis week\b|\besta semana\b", words):
        days.append(end(said + timedelta(days=6 - said.weekday())))
    if re.search(r"\b(?:today|tonight|hoy|eod|end of (?:the )?day|this day)\b", words):
        days.append(end(said) + timedelta(hours=1))  # tonight runs a little past midnight
    if not days and re.search(r"\b(?:midnight|medianoche|noon)\b|\d{1,2}:\d\d|\b\d{1,2} ?(?:am|pm)\b", words):
        days.append(said + timedelta(days=1))
    return min(dates or days or [said + timedelta(seconds=WEEK)]).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def spoke_of(words, since, goliath, by, moving):
    """He gave this date: a press that says yes to that very date, or typed words that reach it. To move one, they move the date itself, or name this Goliath and say by when."""
    local = datetime.fromisoformat(by[:19] + "+00:00").astimezone().strftime("%Y-%m-%d %H:%M")
    if allowed(words, since, r"(?!)", rf"¿?(?:is the date|la fecha es) {local}\?"):
        return True
    if refusing(words) or not re.search(TIMELY, words, re.I) and not re.search(MOVES, words, re.I) or moving and not (re.search(MOVES, words, re.I) or shares(words, goliath) and re.search(BY + f"(?:{TIMELY})", words, re.I)):
        return False
    from turn import steps
    return any(by <= latest(words, at) and ordered(words, since, goliath, [(said, ask)]) for rows in chats(since) for said, ask, at in answers(steps(rows)))


def ordered(words, since, about, heard=None):
    """He typed these words since then: a whole message, or three words or more of one, and not what he forbids there. A press counts only when it says yes to a question that names what this is about."""
    words, about = " ".join(words.lower().split()), " ".join(re.findall(r"\w+", about.lower()))
    named = set(re.findall(r"\w{4,}", about)) - COMMON

    def his_own(said):
        if words == said:
            return True
        found = re.search(rf"(?<!\w){re.escape(words)}(?!\w)", said) if len(words.split()) > 2 else None
        return bool(found) and not denied(said[:found.start()])

    def concerns(ask):  # half of the words of the shorter one, so that one word in common is no approval, and a title may say more than its question
        text = " ".join(re.findall(r"\w+", ask.lower()))
        asked = set(re.findall(r"\w{4,}", text)) - COMMON
        return bool(about) and re.search(rf"\b{re.escape(about)}\b", text) or bool(named and asked) and 2 * len(named & asked) >= min(len(named), len(asked))
    return any(his_own(said) and (not ask or not refusing(said) and concerns(ask)) for said, ask in (his(since) if heard is None else heard))


AFFIRMS = r"\W*(?:yes|yeah|sure|ok|okay|go|s[ií]|claro|dale|adelante|appro\w+|aprueb\w+|aprob\w+|install|add|get|fetch|download|instal\w+|agr[eé]g\w+|a[ñn]ad\w+|baj\w+|descarg\w+)\b"  # a button that opens otherwise, like "Change something", approves nothing


def allowed(words, since, order, question):
    """His plain yes to one thing: a message that is that order and nothing more, or a press that says yes to that very question.
    Anything else is read by nobody: ask him with a button."""
    words = " ".join(words.lower().split())
    return any(words == said and (re.fullmatch(question, ask.strip(), re.I) and re.match(AFFIRMS, said) and not refusing(said) if ask else re.fullmatch(order, said, re.I)) for said, ask in his(since)) if words else False


def graded(word, since):
    """He gave this grade since then. A bare `ok` opens many messages, so it must be the whole of one."""
    plain = lambda said: re.sub(r"^[\W_]+|[\W_]+$", "", said)
    after = r"(?=\s*$| (?:now|for|but|and|too|then|at|with|finally|this time|already|y|pero|ya|por|para|con|ahora)\b)"  # "the win animation" is no grade
    given = lambda said: any(not denied(part[:m.start()]) and not re.search(r"\b(?:if|would|could|until|almost|si|ser[ií]a|hasta|casi)\b", part[:m.start()]) and not re.search(r" (?:if|si|when|once|cuando)\b", part[m.end():])
                             for part in re.split(r"[,.;:!()\n]+| - ", said) for m in re.finditer(rf"\b{word}\b{after}", part))
    return any(plain(said) == word or word != "ok" and "?" not in said and given(said) for said, ask in his(since) if not ask or re.search(r"\bgrade|calific", ask, re.I))


def rooted(goal):
    """What he typed that asks for this Goliath, or '': without it, it may be a shadow."""
    try:
        name, words = json.loads(ROOTS.read_text())[str(goal.root)]
    except (OSError, ValueError, KeyError, TypeError):
        return ""
    return words if name == goal.goliath else ""


def root_it(root, goliath, words):
    ROOTS.parent.mkdir(parents=True, exist_ok=True)
    with ROOTS.open("a+") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        fh.seek(0)
        try:
            kept = json.loads(fh.read() or "{}")
        except ValueError:
            kept = {}
        fh.seek(0)
        fh.truncate()
        fh.write(json.dumps({**kept, str(root): [goliath, words]}, ensure_ascii=False, indent=1) + "\n")
        fh.flush()


def main(argv, cwd="."):
    """The command line. 0, or 2 when refused."""
    def refuse(why):
        print("refused: " + why)
        return 2

    verb, args = argv[0] if argv else "", [a.strip() for a in argv[1:]]
    if verb == "settle" and len(argv) == 4:  # what `probe` starts
        global CHECKS
        CHECKS = Path(argv[3])
        print(settle(argv[1], Path(argv[2])))
        return 0
    root = campus(cwd)
    if verb == "register" and not args:
        known = registered()
        if known is None:
            return refuse(f"{CAMPUSES} is not a list of folders; he has to repair it")
        CAMPUSES.parent.mkdir(parents=True, exist_ok=True)
        CAMPUSES.write_text(json.dumps(sorted({*known, str(Path(cwd).resolve())}), indent=1) + "\n")
        print(f"registered {Path(cwd).resolve()}")
        return 0
    now = goal(root)
    if not verb:
        print(f"{step(root, now, ['edit', 'picture'])}: {now.goliath}: {now.check}")  # no session here: only the state speaks
        return 0
    if verb not in ("name", "root", "check", "drop", "grade"):
        print(__doc__)
        return 2
    if not root:
        return refuse("this folder is not registered. If it is his campus: python3 adk/flow.py register")
    if verb == "name":
        by = None
        if "--by" in args:
            at = args.index("--by")
            by, args = when(" ".join(args[at + 1:at + 2])), args[:at] + args[at + 2:]
            if not by or by <= time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()):
                return refuse('--by "2026-12-24 18:00": a date to come, in his time')
        if len(args) not in (2, 3) or not all(args):
            return refuse('name "GOLIATH" "CHECK", neither one empty')
        goliath, check = args[:2]
        if now.state in OPEN and goliath != now.goliath:
            return refuse(f"`{now.goliath}` is still open; win it before naming another")
        born = next((r["ts"] for r in records(root) if r["golliath"] == now.goliath), "")
        if now.state in ("hunting", "derailed") and check != now.check and not (args[2:] and (orders(args[2], TESTS) and any(ordered(args[2], "", goliath, [(said, ask)]) and orders(said, TESTS) for said, ask in his(born)) or allowed(args[2], born, r"(?!)", rf"¿?(?:is the check|la prueba es) `?{re.escape(' '.join(check.split()))}`?\?"))):
            return refuse(f"`{now.check}` is still red, and a new check would be your own exam. Keep it, or add the words he typed that change the check. If he typed none, ask him with a button: `Is the check {check}?`")
        fresh, lately = goliath != now.goliath or now.state not in OPEN, time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - WEEK))
        if fresh and not (args[2:] and ordered(args[2], lately, goliath)):
            return refuse("this may be a shadow: add the words he typed this week that ask for it, three or more, as he typed them. If you find none, ask him what he wants to open at the end of the shift." + READ)
        known = None if fresh else due(now)
        dated = next((r["ts"] for r in reversed(records(root)) if r["result"] == "due" and r["golliath"] == goliath), lately) if known and known[0] else lately
        if by and (not known or by != known[0]) and not (args[2:] and spoke_of(args[2], dated, goliath, by, bool(known and known[0]))):
            return refuse("its date is his: add the words he typed that speak of it, newer than the date it has, and no later than they say. "
                          f"If he spoke of none, leave --by out: the reset of the tank is its date. For another, once it is named, ask him with a button: `Is the date {datetime.fromisoformat(by[:19] + '+00:00').astimezone():%Y-%m-%d %H:%M}?`")
        if (found := run(check, root, LONG)) != "none":
            return refuse("this check already passes, so it cannot prove a win" if found == "found" else "this check is unreadable: it timed out or could not start")
        if now.state == "built" and goliath != now.goliath:
            print(f"he has not graded `{now.goliath}` yet")
        log(root, goliath, check, "red")
        if fresh or by:
            write(root, goliath, by or "", "due")
        if args[2:] and fresh:
            root_it(root, goliath, args[2])
        print(f"hunting: {goliath}: {check}")
        return 0
    if now.state == "shadow":
        return refuse("no Goliath is named")
    if verb == "root":
        if len(args) != 1 or not ordered(args[0], time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - WEEK)), now.goliath):
            return refuse("he typed no such words this week." + READ)
        root_it(root, now.goliath, args[0])
        print(f"{now.goliath}: his words: {args[0]}")
        return 0
    if verb == "check":
        result = verdict(now, found := settle(now.check, root))
        log(root, now.goliath, now.check, result)
        print(f"{result}: {now.goliath}: {now.check}")
        if found == "found" and result == "reopened":
            print("it passes, but this check does not see what he corrected")
    elif verb == "drop":
        if len(args) != 1 or not args[0]:
            return refuse('drop "HIS WORDS"')
        if not gives_up(args[0], next((r["ts"] for r in records(root) if r["golliath"] == now.goliath), ""), now.goliath):
            return refuse(f"he typed no words since this Goliath was named that give it up; only he does. Ask him with a button: `Drop {now.goliath}?`" + READ)
        log(root, now.goliath, args[0], "dropped")  # his words take the check's place, as in the old rows
        print(f"dropped: {now.goliath}")
    else:
        word = " ".join(args).lower()
        if word not in (*WON, "aight"):
            return refuse(f"his grades are aight, {', '.join(WON)}")
        if now.state not in ("built", "won"):
            return refuse(f"`{now.goliath}` does not work yet, so there is nothing to grade")
        if not graded(word, next((r["ts"] for r in reversed(records(root)) if r["result"] == "pass"), "")):
            return refuse(f"he typed no `{word}` since it passed as a plain grade; the grade is his. Ask him with a button whose question says `grade`." + READ)
        log(root, now.goliath, now.check, word)
        print(f"{word}: {now.goliath}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
