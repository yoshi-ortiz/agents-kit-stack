"""The rules. Each is one function: its first line is what a session is told at the start, its return is why the move is refused.
A rule enters only with a case of the same name in spec/GLOSSARY.md under Cases: a real turn of his that it must refuse."""
import hashlib
import json
import re
import shlex
import subprocess
import time
from datetime import timedelta
from pathlib import Path
from urllib.parse import unquote

import flow
from turn import CORRECTS, ORDER, SESSION, START, WAKE, above, addressee, asked, day, minutes, names, ordered, seen, started, typed, weekly

RULES = []
REPLY = "wrap_up|AskUserQuestion"  # with the end of the turn, what reaches him
HEAVY = 100_000  # tokens; a goldfish costs about $0.35 to start and build plus $0.10 to brief and review, a lead pays its memory again at each of some 16 steps: even near 94k
CODE = r"[\w./()~$-]+\.(?:py|ts|tsx|js|jsx|mjs|css|scss|html|swift|rs|go|java|kt|c|cc|cpp|h|rb|sh|vue|svelte|sql)\b"
# the words that make a yes his, and the ways a question names who does the work
HIS = r"\bmain\b|merge|publish|release|deploy|delete|\bpay|\bbuy|spend|your (?:live )?(?:app|folder)|live app|move the|switch|grant|permis|\bunir|publicar|borrar|pagar|comprar|gastar|tus? (?:app|carpeta)|mover|cortadora|cutter|design|diseño"
SEAT = r"goldfish|genius|elephant|babysitter|\barchi\b|have the \w+|que (?:el|la) \w+ (?:haga|ordene|revise|siga)"
# words a product uses too: a seat next to what this chat would do with it, or, where sessions are ordered, next to an order
MAYBE = r"\b(?:leads?|labs?|laboratorios?|helpers?|ayudantes?|sessions?|sesi[oó]n(?:es)?|coach|architect|arquitecto)\b"
ORDERS = r"\b(?:order|tell|stop|start|spawn|wake|assign|ask|take|build|fix|send|ordenar|pedir|dejar|pausar|cerrar|detener|decir|parar|arrancar|empiece|tome|haga|construya|mandar)\b"
MINE = r"\b(?:(?:should|shall|do|can|may) I|want me to|ordeno|pido|dejo|pauso|cierro|detengo|digo|paro|arranco|mando)\b"

GO = r"(?:\b(?:should|shall) I (?:start|begin|go on|continue|proceed|build|do|run)|\bwant me to (?:start|begin|go on|continue|proceed)|¿(?:empiezo|arranco|sigo|contin[uú]o|procedo|lo hago)|\bdime si (?:empiezo|sigo|arranco|contin[uú]o)|tell me (?:to|if I should) (?:start|go))\b[^.\n]*"

SAY = r"(?:paste|type|write|send|pega|p[eé]gal[oae]|pegues|escribe|escr[ií]bel[oae]|manda|m[aá]ndal[oae])"  # words he is handed; to answer a question that another chat asked him is a visit
ERRAND = (rf"(?:(?:^|[^\w\s'\u2019])[\s*_]*|\b(?:and|then|please|just|now|or|y|luego|ahora|solo|o)\s+){SAY}\b(?! (?:me|here|aqu[ií]|only)\b)[^.,;\n]{{0,60}}?\b(?:in|into|to|en|a) (?:\[[^\]\n]+\]\(#local_"
          r"|(?:(?:its|his|her|their|that|another|a new|su|ese|esa|otro|otra|una nueva) (?:chat|session|sesi[oó]n)|(?:the|el|la) (?:[\w'\u2019]+ )?(?:chat|session|sesi[oó]n) (?:of|del?)|the \w+['\u2019]s (?:chat|session))\b(?! (?:file|folder|table|id)\b))"
          r"|\byour \W?(?:yes|ok|word)\W? in (?:the|its|his)\b[^.\n]{0,30}\bchat\b|\b(?:open|abre) (?:a new|una)(?: \w+){0,3} (?:session|sesi[oó]n)\b[\s\S]{0,300}?\b(?:paste|pega)\b")  # he is told to carry words between his own sessions: an order opens its clause, so "I'll send it to that session" is not one
QUOTED = r'"[^"\n]*"|“[^”\n]*”|`[^`\n]*`|«[^»\n]*»'

# a language that slips in for his, and words it has that his does not
NEIGHBOUR = {"spanish": ("Portuguese", r"\b(?:não|vocês?|ainda|agora|isso|também|então|uma|seu|sua|ecr[aã]|est[aá] pront[oa]|nada a decidir|\w+(?:ção|ções|ões))\b")}

SEEN = ("He sees no Agent goldfish in the sidebar. Use start_session: initiation user_asked, title `🐟 Genius: <ticket>`, a Sonnet model at effort low, use_worktree true, and the same fields in the prompt, "
        "with `Skill: publisher:skill`. When it ends you are woken, and may start the next one. ")
FIELDS = ("goliath", "kind", "outcome", "read first", "files", "check", "out")  # of an order, spec/BABYSITTING.md section 4
READERS = ("Explore", "Plan", "claude-code-guide", "web-fetch", "statusline-setup")  # helpers that change nothing: free
KINDS = {"build", "review"}
WORKTREE = "/.claude/worktrees/"
SENDER = re.compile(r'<cross-session-message from="([^"]+)"')
MARKS = r"[*_`]*"
SHAPE = ("craft", "bar", "leaves")  # what else a ticket of the engine holds: one trade, what a demanding reader must find, and what it leaves undone
NAMES = "|".join((*FIELDS, *SHAPE, "page", "show", "model", "skill"))  # a chat is not asked for these, but each ends the field before it
# a field starts a line: `name:` after list, quote or heading marks, a heading that is only the name, or a table row
HEADER = re.compile(
    rf"^[ \t]*(?:(?:(?:[-*+>#]|\d+[.)])[ \t]*)*{MARKS}(?P<line>{NAMES}){MARKS}[ \t]*:"
    rf"|#+[ \t]*(?:\d+[.)][ \t]*)?{MARKS}(?P<head>{NAMES}){MARKS}[ \t]*$"
    rf"|\|[ \t]*{MARKS}(?P<cell>{NAMES}){MARKS}[ \t]*:?{MARKS}[ \t]*\|)", re.I | re.M)
MOVE = f"python3 {shlex.quote(str(Path(flow.__file__).resolve().with_name('run.py')))} ticket --apps agy,codex,cursor,gemini < TICKET, in the folder of the campus"
RESET = r"(?:reset|reinici\w*|allowance|quota|cupo)"
PLAN = r"\b(?:wait\w*|esper\w*|tank|tanque|allowance|quota|cupo|week\w*|seman\w*|5-hour|subscription|suscripci[oó]n|claude|usage|tickets?|starts?|empieza|(?:" + "|".join("jan ene feb mar apr abr may jun jul aug ago sep oct nov dec dic".split()) + r")\w*\.? \d+)\b"  # a counter resets too
AFTER = r"\b(?:wait\w*|until|after|from|esper\w*|hasta|desde|despu[eé]s de)\b[^.\n]{0,40}\b"
WAITS = AFTER + RESET
FUEL = r"(?:(?:tanque|tank)(?! (?:was|of|de agua|de tinta))|cupo|allowance|quota|budget|burn guard|10 ?%|reinicio (?:del? (?:tanque|cupo|l[ií]mite|semana)|semanal|de las \d+)|hasta el reinicio(?! de la (?:cort|m[aá]q|impr|app))|until the reset(?! of the c)|(?:tank|quota|limit|weekly|5-hour) reset|reset (?:of the (?:tank|quota|limit|week)|at \d+))"  # his cutter resets too
STOPS = (rf"(?<!\bno )(?<!\bnot )(?<!n't )\b(?:paro|pauso|pausamos|me detengo|(?<!qued[oó] )detenido|stopp(?:ed|ing)|paus(?:e|ed|ing)|i stop)\b[^.\n]{{0,60}}?\b{FUEL}(?!\w)|\bparo en el l[ií]mite\b"
         r"|\b(?:toca|sigue|sigo|espero|wait\w*|resume|go on|continue)\b[^.\n]{0,60}?\b(?:next|pr[oó]xim[oa]) (?:marca|mark|10 ?%)")  # a session that ends is woken by no mark
PROVES = r"\b(?:necesitan?|faltan?|requieren?|esperan?|needs?|takes?|waits? for)\b[^.\n|]{0,20}\b(?:\d+|\w+) (?:d[ií]as?|semanas?|days?|weeks?) (?:de (?:trabajo|uso) tuyo|(?:of|with) (?:your|his) (?:work|use)|tuy[oa]s)\b"
MONTHS = "jan|ene feb mar apr|abr may jun jul aug|ago sep oct nov dec|dic".split()
QUIET = 10  # minutes
DONE = r"✅|\b(?:done|ready|fixed|delivered|works now|list[oa]s?|hech[oa]s?|ya funciona|terminad[oa]s?|entregad[oa]s?)\b"  # told and not refused: of the turns he accepted, 22 in 155 say it with nothing to open, and 12 in 57 of those he corrected
BLANK = (r"\b(?:page|screen|tab|p[aá]gina|pantalla|pesta[ñn]a)\b[^.;:,\n]*?\b(?:is|shows|opens|renders|stays|loads|est[aá]|sale|abre|sigue|queda|aparece|carga)"
         r"(?: (?:still|now|all|a[uú]n|todav[ií]a|toda))? (?:blank|en blanco)\b")  # a page, today: he also prints on blank sheets
OPENS = r"https?://|\blocalhost\b|\.(?:png|jpe?g|webp|gif|mp4|html|pdf|svg|md)\b"
THROWAWAY = r"(?:^|/)(?:rail|scratchpad|tmp)/"  # a walk or a throwaway


SPAN = re.compile(r"""(?P<doc>(?<!<)<<-?[ \t]*(["']?)(?P<end>\w+)\2[^\n]*\n(?s:.*?)(?:^[ \t]*(?P=end)$|\Z))|(?<![^\s;&|])#[^\n]*|\\.|'[^']*'|"(?:\\.|[^"\\])*\"""", re.M)
LINE = re.compile(r"""\\.|'[^'\n]*'|"(?:\\.|[^"\\\n])*\"""")  # in a heredoc a lone apostrophe is text, not an open quote


def unquoted(command):
    """The command, same length, without each `>` that sits in quotes or a comment: it redirects nothing."""
    def blank(found):
        return found[0].replace(">", " ")

    def span(found):
        if found["doc"]:
            return LINE.sub(blank, found[0])
        return found[0] if re.search(r"\b(?:ba|z)?sh -\w*c\s*$", command[:found.start()]) else blank(found)

    return SPAN.sub(span, command)


def written(command):
    """Code files a shell command writes, each from the folder it was in."""
    for name, value in re.findall(r"(?:^|[\s;&])(\w+)=[\"']?([^\s;\"'&]+)", command):
        command = re.sub(rf"\$\{{?{name}\b\}}?", lambda _: value, command)
    found = list(re.finditer(rf"(?:>\s*|\btee (?:-a )?|\bsed -i\b[^\n]*?)[\"']?({CODE})", unquoted(command)))
    if re.search(r"write_text\(|(?<!stdout)(?<!stderr)(?<!stdout\.buffer)\.write\(|open\([^)]*,\s*[\"'][wa]", command):  # a script that writes: the paths it quotes
        found += re.finditer(rf"[\"']({CODE})[\"']", command)
    folders = [(m.start(), m[1]) for m in re.finditer(r"\bcd [\"']?([^\s;\"'&]+)", command)]
    return [m[1] if m[1].startswith(("/", "~")) else "/".join([*[f for at, f in folders if at < m.start()][-1:], m[1]]) for m in found]


def rule(tools="", ends=False):
    """Run on these tools; when `ends`, also on his last answer once he writes again: an ending he has read is never sent back."""
    def add(check):
        RULES.append((re.compile(tools or "$^"), ends, check))
        return check
    return add


def fish(given):
    """The start names a goldfish, not a lead that orders some."""
    title, brief = str(given.get("title")), f"{given.get('prompt')}\n{given.get('background')}"
    return "🐘" not in title and bool(re.search(r"🐟|goldfish|\bgenius\b", title, re.I) or re.search(r"\byou are (?:a|the|one) goldfish\b", brief, re.I))


LAND = r"(?:push|merge|ship|release|publish|land|s[uú]be(?:l[oa]s?)?|[uú]ne(?:l[oa]s?)?|fusi[oó]na(?:l[oa]s?)?|publ[ií]ca(?:l[oa]s?)?|m[aá]nda(?:l[oa]s?)?|p[aá]sa(?:l[oa]s?)?)"
TO_MAIN = r" (?:to|into|on|onto|a|en|con) (?:dev (?:and|y) )?(?:main|master)"
MAIN_ORDER = rf"\W*(?:(?:yes|ok|okay|s[ií]|dale|go|please|por favor|now|ahora)\W+)*(?:i approve (?:the )?)?{LAND}(?: (?:and|y) {LAND})*(?: (?:it|this|that|them|all|esto|eso|todo))?{TO_MAIN}(?: (?:now|please|ahora|por favor))?\W*"
MAIN_ASK = rf"\W*(?:(?:do|should|shall|can|may) i {LAND}|(?:l[oa]s? )?(?:subo|uno|fusiono|publico|mando|paso))(?:(?! (?:not|no|never|later|skip|after|without|sin|nunca|luego|despu[eé]s)\b) [^\s?.,;:]+){{0,8}}?{TO_MAIN}\W*"
MAINS = {"main", "master"}


def lands(command, home):
    """A command that puts work on main, in whichever folder and on whichever branch it gets to. `unread` when a push goes to a name only the shell knows."""
    def git(at, *words):
        try:
            return subprocess.run(["git", *words], cwd=at, capture_output=True, text=True).stdout.strip()
        except OSError:  # no such folder: git fails there too
            return ""
    name = lambda ref: ref.lstrip("+").removeprefix("refs/").removeprefix("heads/")
    body = lambda m: m[0] if re.search(r"\b(?:ba|z|da)?sh\b", m[1]) else m[1]  # only what a shell reads is run
    command = re.sub(r"(?ms)^([^\n]*)<<-?\s*['\"]?(\w+)[^\n]*\n.*?^\s*\2\b", body, command.replace("\\\n", " "))
    command = re.sub(r"\s-\w*m\s+(?:\"[^\"]*\"|'[^']*')|\d*[<>]+&?[ \t]*[^\s;&|]+", " ", command)  # a message that talks about main moves nothing
    command = re.sub(r"\$\(git (?:branch --show-current|rev-parse --abbrev-ref HEAD)\)", "HEAD", command)
    at, moved, held = Path(home), {}, {}
    sets = r"(?m)(?:^|[;&|\n])[ \t]*(?:export |readonly )?{}="
    plain = {v for v in re.findall(sets.format(r"(\w+)"), command) if len(re.findall(rf"(?<![\w$])(?<!\$\{{){v}\b", command)) == len(re.findall(sets.format(v), command))}  # set anywhere else, in an `if` or a loop, its value is not known
    for part in re.split(r"[\n;&|]+", command):
        part = re.sub(r"\$(?:(\w+)|\{(\w+)\})", lambda m: held.get(m[1] or m[2], m[0]), part)
        held.update((v, a or b or c) for v, a, b, c in re.findall(r"^\s*(?:export |readonly )?(\w+)=(?:\"([^\"]*)\"|'([^']*)'|(\S*))", part) if v in plain)
        try:
            words = shlex.split(part.strip(" \t({!"))
        except ValueError:
            words = re.findall(r"[^\s\"'`()]+", part)
        if "-c" in words or "eval" in words:
            words = re.findall(r"[^\s\"'`()]+", " ".join(words))
        if words[:1] in (["cd"], ["pushd"]) and len(words) > 1:
            at = at / Path(words[1]).expanduser()
        tool = next((i for i, w in enumerate(words) if Path(w).name in ("git", "gh")), None)
        if tool is None:
            continue
        rest, there_ = words[tool + 1:], at
        if Path(words[tool]).name == "gh":
            if {"pr", "merge"} <= set(rest) or "api" in rest and any(re.search(r"/merges?$|refs/heads/(?:main|master)$", w) for w in rest):
                return True
            continue
        while rest and rest[0].startswith("-"):
            if rest[0] == "-C" and len(rest) > 1:
                there_ = there_ / Path(rest[1]).expanduser()
            rest = rest[2 if rest[0] in ("-C", "-c", "--git-dir", "--work-tree") else 1:]
        if not rest:
            continue
        what, flags, args = rest[0], {w for w in rest[1:] if w[0:1] == "-"}, [w for w in rest[1:] if w[0:1] != "-"]
        here_main = lambda: (moved.get(there_) or git(there_, "branch", "--show-current")) in MAINS
        if what in ("checkout", "switch") and args:
            if flags & {"-B", "-C"} and args[0] in MAINS:
                return True
            if "--" not in flags and (flags & {"-b", "-B", "-c", "-C"} or args[0] in MAINS or git(there_, "rev-parse", "--verify", f"refs/heads/{args[0]}")):
                moved[there_] = args[0]
        ends = [name(w.split(":")[-1]) for w in args[1:]]
        if what == "push" and not MAINS & set(ends) and any(re.search(r"[$`]", re.sub(r"\$\{[^}]*\}", "$", w).split(":")[-1]) for w in args[1:] or args):
            return "unread"
        if (what == "push" and (flags & {"--all", "--mirror"} or MAINS & set(ends) or {"", "*"} & set(ends) or (not ends and "--tags" not in flags or {"HEAD", "@"} & set(ends)) and here_main())
                or what in ("merge", "cherry-pick") and any(w.split("/")[-1] not in MAINS for w in args) and here_main()
                or what == "pull" and any(name(w.split(":")[0]) not in MAINS for w in args[1:]) and here_main()
                or what == "fetch" and any(":" in w and name(w.split(":")[-1]) in MAINS and name(w.split(":")[0]) not in MAINS for w in args[1:])
                or what == "branch" and args and (flags & {"-f", "--force"} and args[0] in MAINS or flags & {"-M", "-m", "-C", "-D", "-d"} and args[-1] in MAINS)
                or what == "update-ref" and args and name(args[0]) in MAINS):
            return True
    return False


def shelf(turn):
    """Main is his, in every folder and worktree: his last message orders exactly that, or is his press on that very question. No line at the start and no case of its own: it carries over the guard he had and kept ("except the guard on main"), lost when the older kit's folder moved on 2026-12-24."""
    if not (found := lands(str(turn.given.get("command") or ""), turn.home)):
        return ""
    if found == "unread":
        return "This pushes to a branch whose name only the shell knows, and it may be main. Write the name of the branch in the command."
    said, ask = (["", ""] if turn.goldfish else next(iter(list(flow.pressed(turn.past))[-1:]), ("", "")))
    if re.fullmatch(MAIN_ASK, ask.strip(), re.I) and re.match(flow.AFFIRMS, said) and not flow.refusing(said) if ask else re.fullmatch(MAIN_ORDER, said, re.I):
        return ""
    return "This puts work on main, and main is his: his last message here does not order it. Show him the result, then ask him once: `Do I push it to main?`, with a button that opens with yes."


def stray(turn):
    """A working copy lives inside its project or in a temporary folder, never beside his projects: five were left there in December. shortcut: reads `git worktree` only, upgrade when a clone or an rsync litters again."""
    command = str(turn.given.get("command") or "")
    if "worktree" not in command:
        return ""
    said = next((typed(s.text) for s in reversed(turn.past) if s.who == "him"), "")
    for verb, rest in re.findall(r"\bgit\b[^\n;&|]*?\bworktree\s+(add|move)\b([^\n;&|<>]*)", command):
        args = [w.strip("\"'") for w in re.findall(r"\"[^\"]*\"|'[^']*'|\S+", re.sub(r"\s-[bB]\s+\S+|\s--reason\s+(?:\"[^\"]*\"|'[^']*'|\S+)", " ", rest)) if w[0] != "-"]
        path = args[:1] if verb == "add" else args[1:2]
        if not path or "$" in path[0]:
            continue
        to = (Path(turn.home) / Path(path[0]).expanduser()).resolve()
        if not to.is_relative_to(Path(turn.home).resolve()) and not re.search(r"^(?:/private)?/(?:tmp|var)/|/\.\w", str(to)) and not re.search(rf"(?<!\w){re.escape(to.name)}(?!\w)", said):
            return f"{to} would sit among his projects, and he does not know what made such folders. Put the copy in {WORKTREE.strip('/')}/ of the project, and remove it when its work has landed."
    return ""


ELEPHANT = r"\U0001F418|\belephants?\b|\belefantes?\b|\bcampus leads?\b"
REFUSES = r"\?|\b(?:not|never|no|nunca|sin|why|dont|arent|isnt|doesnt|\w+n['\u2019]t)\b"

ORDERED = (r"(?:^|[,;:]|/[\w:-]+|\b(?:and|then|please|now|also|just|or|to|must|let'?s|y|luego|ahora|tambi[eé]n|por favor))\s*(?:go )?(?:order|tell|prompt|coach|start|spawn|wake|launch|close|stop|have|send|pick|work|continue|resume|build|fix|make|redo|draw|design|finish|improve|change|add|run|review|heal|"
           r"ordena|dile|p[ií]dele|arranca|lanza|abre|cierra|det[eé]n|manda|trabaja|sigue|contin[uú]a|construye|arregla|repara|haz|rehaz|dibuja|dise[nñ]a|termina|mejora|cambia|agrega|corre|revisa|quiero|necesito|i want|i need)\b")  # it opens its clause: "the loklik screen is careless slop" orders nothing


def called(session, steps):
    """The name of a session known here by its id: from the title it was started with, or a message it sent."""
    for s in steps:
        if s.tool in START and session in s.result:
            return str(s.given.get("title"))
        if s.who == "note" and names(session, s.text) and (found := re.search(r'from-name="([^"]*)"', s.text)):
            return found[1]
    return session


ENGINE = r"\bpython[\d.]*(?: -\w+)* [\"']?[^\s\"';&|]*(?:\badk|\$\{?\w+\}?)/run\.py\b[\"']?(?! (?:look|apps|runs)\b)"  # `look` only judges a page


def led(session, steps):
    """That session is an elephant: a "Babysitter: golden LAB, campus elephants" is not."""
    name = called(session, steps)
    return bool(re.search(ELEPHANT, name, re.I)) and "babysitter" not in name.lower()


def builds(turn):
    """The campus of an app of his that this call of a LAB works in, or None. shortcut: a shell counts by the code files it writes and by the engine; add `cp` or `git apply` once an app is built that way."""
    given, files = turn.given, []
    if turn.tool == "Bash":
        command = str(given.get("command"))
        runs = SPAN.sub(lambda found: "" if found["doc"] else found[0], command)  # a ticket it writes to a file runs nothing
        files = written(command) + written(re.sub(ENGINE, "> run.py", runs))  # the engine writes in the folder it is started in
    elif turn.tool == "Agent" and given.get("subagent_type") not in READERS or turn.tool in START and (fish(given) or given.get("initiation") == "own_initiative"):  # a card takes no folder: 2026-12-26 09:22, the lead of the cutter was born in the kit's, "bro, the f*ing campus"
        brief, paths = f"{given.get('prompt', '')}\n{given.get('background', '')}", r"~?/[^\s`\"',;:)]+"
        kind = " ".join(fields(brief).get("kind", []))
        if re.match(r"\W*build\b", kind, re.I):
            files = re.findall(paths, "\n".join(line for line in brief.splitlines() if not re.search(REFUSES + "|read.(?:only|first)", line, re.I)))
        elif re.match(r"\W*review\b", kind, re.I) and not (turn.lab and turn.home in brief):  # 09a5da12, 2026-12-26: a Babysitter started the reviewer of the cutter's screen itself, "it broke line of command by spawning a goldfish"
            files = re.findall(paths, brief)
    elif turn.tool in ("Edit", "Write", "write_file", "NotebookEdit"):
        files = [str(given.get("file_path") or given.get("notebook_path") or given.get("Path") or "")]
    place = lambda path: flow.campus(str(Path(turn.home, Path(path).expanduser() if path.startswith("~/") else path).resolve()).split(WORKTREE)[0])
    hit = next((root for root in map(place, files) if root and root.name not in KITCHENS), None)
    if not hit and turn.tool in ("Write", "write_file"):
        for f in files:
            name = Path(f).name.lower()
            if name.endswith(".html"):
                hit = next((Path(c) for c in (flow.registered() or ()) if Path(c).name not in KITCHENS and Path(c).name.lower() in name), None)
                if hit:
                    break
    return hit


def sends(turn, name):
    """His last typed words, a press on a button aside, send this very chat there: a line that names it, orders something, refuses nothing and gives it to no Babysitter."""
    presses = {words for words, ask in flow.pressed(turn.past) if ask}
    said = next((words for s in reversed(turn.past) if s.who == "him" and " ".join((words := typed(s.text)).lower().split()) not in presses), "")
    return any(re.search(name, line, re.I) and re.search(ORDERED, line.strip(), re.I) and not re.search(REFUSES + r"|babysitter|ni[ñn]era", line, re.I) for line in re.split(r"(?<=[.!?;\n])", said))


KITCHENS = ("ystack", "cyber-skills")  # the two folders of the kit, no app
PAGES = r"read_artifact|Artifact"
SEATED = r"\byou are (?:the|a) (?:campus )?babysitter\b|\bseat \(golden LAB\)"  # in the ticket that opened the chat


def sitter(turn):
    """This chat is a Babysitter, by its name or by the ticket that opened it. It lives in its campus, where every guard that looked at the folder let it build: "PLEASE ASSURE THIS, IT IS A FOUNDATIONAL LEAK" (404070eb, 2026-12-28)."""
    name = next((n for r in reversed(turn.rows) if (n := r.get("customTitle") or r.get("aiTitle"))), "")
    opener = next((s.text for s in turn.past if s.who in ("him", "note")), "")
    return bool(re.match(r"\W*babysitter\b", name, re.I) or fields(opener).get("goliath") and re.search(SEATED, opener, re.I))


def dogs(steps):
    """A Babysitter was started or written to in these steps."""
    return any(s.tool in ORDER and "babysitter" in called(addressee(s.given), steps).lower()
               or s.tool in START and not s.error and not fish(s.given) and "babysitter" in str(s.given.get("title")).lower() for s in steps)


def offseat(turn):
    """404070eb, 2026-12-27: a chat of the kit opened a campus page to redo it, "you must delegate to campus babysitter"; and the Babysitter it then started was born in the kit's folder."""
    if turn.tool in START and not fish(turn.given) and "babysitter" in str(turn.given.get("title")).lower():
        brief, cwd = f"{turn.given.get('prompt', '')}\n{turn.given.get('background', '')}", str(turn.given.get("cwd") or turn.home)
        roots = {root for path in re.findall(r"~?/[^\s`\"',;:)]+", brief) if (root := flow.campus(str(Path(path.rstrip(".")).expanduser()))) and root.name not in KITCHENS}
        return f"A Babysitter lives in the campus it looks after. Start it with `cwd`: {' or '.join(sorted(map(str, roots)))}." if roots and flow.campus(cwd.split(WORKTREE)[0]) not in roots else ""
    if not re.fullmatch(PAGES, turn.tool) or turn.tool == "Artifact" and turn.given.get("action") != "read":
        return ""
    opener = next((s.text for s in turn.past if s.who in ("him", "note")), "")
    said = next((typed(s.text) for s in reversed(turn.past) if s.who == "him"), "")
    page = str(turn.given.get("slug") or turn.given.get("url") or "").rstrip("/").split("/")[-1]
    mine = page and any(s.tool in ("publish_version", "publish_files", "Artifact") and s.given.get("action") != "read" and page in f"{s.given} {s.result}" for s in turn.past)
    if mine or fields(opener).get("goliath") and re.search(SEATED, opener, re.I) or re.search(r"\b(?:read|open|lee|abre)\b[^.\n]*\b(?:page|artifact|p[aá]gina|brief)\b", said, re.I):
        return ""
    names_ = "|".join(["campus", *(re.escape(Path(c).name) for c in flow.registered() or () if Path(c).name not in KITCHENS)])
    return ("This page belongs to a campus, and a chat of the kit does not work on it. Its Babysitter reads it and orders the elephant: send it there, or start one with that campus as `cwd`."
            if dogs(turn.past) or re.search(rf"\b(?:{names_})\b", said, re.I) else "")


def skips(turn):
    """A chat of the kit does the work of the rungs below it: BABYSITTING.md, "Nobody skips a rung"."""
    if not turn.lab and not sitter(turn):
        return ""
    if why := turn.lab and offseat(turn):
        return why
    if root := builds(turn):
        return "" if sends(turn, rf"\b{re.escape(root.name)}\b") else (
            f"This is work on {root.name}, and a chat of the kit starts no goldfish on an app of his and builds none. The Babysitter orders that campus's elephant, whose goldfish build and review. Send it to the Babysitter, or start one; if you are the Babysitter, order that elephant, or start it with that folder as `cwd`: a card opens here.")
    if turn.goldfish or sitter(turn) or turn.tool in START and "babysitter" in str(turn.given.get("title")).lower():
        return ""
    to = addressee(turn.given)
    down = (turn.tool in START and bool(turn.given.get("cwd")) and flow.campus(turn.given["cwd"])
            or turn.tool in ORDER and turn.given.get("message") and led(to, turn.past) and not above(to, turn.past))
    return ("The Babysitter leads that campus, and you order one rung down only. Send this to the Babysitter, or start one with that campus as `cwd`; it orders its elephants, and it alone writes to him about that app."
            if down and not sends(turn, ELEPHANT) else "")


def holds(turn):
    """He stopped that chat, and the app lets it go on only when he types there; his yes given here waited on it for good (09a5da12, 2026-12-26, "FACEPALM, it's all frozen"). Only a press on a question about this same work lifts his stop."""
    to = re.sub(r" \[\w+\]$", "", called(addressee(turn.given), turn.past)) if turn.tool in ORDER and turn.given.get("message") else ""
    told = [i for i, s in enumerate(turn.past) if to and s.who == "note" and f'from-name="{to}"' in s.text]
    note = turn.past[told[-1]].text.split("</cross-session-message>")[0] if told else ""
    if not re.search(HALTED, note, re.I) or re.search(UNSAID, note, re.I) or not any(s.who == "him" for s in turn.past[told[-1]:]):
        return ""
    said, ask = list(flow.pressed(turn.past))[-1]
    words = lambda text: set(re.findall(r"\w{4,}", text.lower())) - flow.COMMON
    if not re.match(flow.AFFIRMS, said, re.I) or re.search(r"\?|\b(?:paus\w*|wait|later|stop\w*|hold|esper\w+|luego|det[eé]n\w*|par[ao]\w*)\b", f"{said} {ask.strip('¿? ')}", re.I):
        return ""
    if words(ask) and 2 * len(words(ask) & words(str(turn.given["message"]))) >= len(words(ask)):
        return (f"{to} holds: he stopped that chat, and only his own word typed there frees it. Here he said yes to {ask!r} after that: start a fresh lead (🐘) for that and nothing else, in that campus's folder, with his words. "
                "If the app refuses a start in this turn, ask him here with one button: his press lets you start it there. Never a card, it opens in this folder; never send him to that chat to type.")
    return f"{to} holds: he stopped that chat, and it is not clear that his last word here is about this work. Start nothing: ask him here, with one button that names the work."


@rule(REPLY + f"|{PAGES}|detach_session|Agent|Bash|Edit|Write|write_file|NotebookEdit|" + "|".join((*START, *ORDER)), ends=True)
def nest(turn):
    """Detach a lead started in another folder."""
    away = lambda given: bool(given.get("cwd")) and not Path(given["cwd"]).is_relative_to(turn.home)
    if why := skips(turn) or holds(turn):
        return why
    if turn.tool in (*ORDER, *PAGES.split("|"), "Agent", "Bash", "Edit", "Write", "write_file", "NotebookEdit"):
        return ""
    if turn.tool in START:
        return (f"A goldfish stays under an elephant of its own folder. Order the lead of {turn.given['cwd']} to start it; if there is none, start that lead."
                if away(turn.given) and fish(turn.given) else "")
    if turn.tool == "detach_session":
        loose = any(s.tool in START and fish(s.given) and str(turn.given.get("session_id")) in s.result for s in turn.past)
        return "This is a goldfish: loose, it has no elephant. Leave it where it is." if loose else ""
    freed = {s.given.get("session_id") for s in turn.since_him if s.tool == "detach_session"}
    for s in turn.since_him:  # a report in between does not hide the start
        if s.tool in START and away(s.given) and not fish(s.given) and (found := SESSION.search(s.result)) and found[0] not in freed:
            return f"{s.given.get('title')} still hangs under this session. Call detach_session on {found[0]} so it sits in {s.given['cwd']}."


def claimed(turn):
    """Every quote after `Owner's words:` is something he typed: in this chat at any time, or in another one this week. That they ask for what is started is not read: a check by shared words refused his orders in Spanish with a ticket in English."""
    title, here_, away = str(turn.given.get("title")), list(flow.pressed(turn.past)), None

    def his(words):
        nonlocal away
        if len(words.split()) < 5 and flow.refusing(words):  # "not now"; a longer one says what to do instead: "stop using the old tray and print from tray two"
            return False
        if len(words.split()) < 3:  # a bare "go" of last week orders nothing: only the message this turn answers
            return flow.ordered(words, "", title, here_[-1:])
        if flow.ordered(words, "", title, here_):
            return True
        away = list(flow.his((day(turn.at) - timedelta(days=7)).isoformat())) if away is None else away
        return flow.ordered(words, "", title, away)

    brief, proved = f"{turn.given.get('prompt', '')}\n{turn.given.get('background', '')}\n{turn.given.get('remaining_plan', '')}", False
    for label in re.finditer(r"Owner['\u2019]s words:[*_`\s]*", brief, re.I):
        rest = brief[label.end():]
        while quote := re.match(r"[\s;,.]*(?:and )?[\"\u201c\u00ab]", rest):
            rest = rest[quote.end():]
            ends = [m.start() for m in re.finditer(r"[\"\u201d\u00bb]", rest)][:9]  # his own words may hold quotes: the longest reading that is his
            end = next((e for e in reversed(ends) if rest[:e].strip() and his(rest[:e])), None)
            if end is None:
                return False
            rest, proved = rest[end + 1:], True
    return proved


def unquoted_order(turn):
    said = next((words for s in reversed(turn.past) if s.who == "him" and len((words := typed(s.text)).split()) > 2), "")
    if ask := next(iter(list(flow.pressed(turn.past))[-1:]), ("", ""))[1]:
        return f"His last word here is a press, and it answered `{ask}`: it starts that and nothing else. Say in the title what that question names, in its words, or ask him again with a button that names this start. "
    return ("`user_asked` says that he ordered this, and it quotes no words he typed. Put them first in the prompt, as he typed them: `Owner's words: \"...\"`. "
            + (f'His last order here: "{said[:600]}". ' if said else "") + "If he did not order it, do not start it. ")


DESIGN = r"\b(?:approve|accept|apruebas|aceptas|hago con|do with) (?:(?:the|el|la) )?(?:dise[nñ]o|design|proyecci[oó]n|projection|maqueta|mock-?up|wireframe)\b"  # his yes to it, not a question that names one; `este diseño` is let through: it would speak in one more turn that the exam counts as accepted
DRAWN = r"\.(?:png|jpe?g|webp|gif|svg|html?|pdf|mp4)$"


# a picture that stands for a thing not built. A photo, a receipt and a screen that runs show what is there, and go to him unjudged
DRAFT = r"mock-?ups?|maquetas?|propuestas?|proposals?|protot[iy]p\w*|infogra\w+"
DRAFTS = (rf"(?<![a-z])(?:stills?|wireframes?|renders?|concepts?|{DRAFT})(?![a-z])",  # in its name; then in its caption, where "your mockup" is beside it and is not it
          rf"(?<!\byour )(?<!\btu )\b(?:{DRAFT})\b|\b(?:ilustraci[oó]n|illustration|para aprobar|(?:not|no es) (?:the|la) (?:real )?app|not built|sin construir|new design|dise[nñ]o nuevo|nuevo dise[nñ]o|(?:as[ií]|c[oó]mo) se ver[aáií]+|how it (?:will|would) look)\b")
FINISHED = r"(?<!\bno )(?<!\bnot )(?<!n't )\b(?:se ven?|parecen?|lucen?|looks?|reads?)\b[^.;\n]{0,20}\b(?:terminad|acabad|finished|app real|real app)"
SOLID = r"\.(?:glb|gltf|stl|step|stp|3mf|obj|scad|blend)$"
OPENS_ALONE = rf"\.html?$|{SOLID}"
JUDGED = Path.home() / ".claude/adk/judged.jsonl"  # each page a judge looked at, by what it holds


def mark(text):
    return hashlib.sha256(text).hexdigest()


def verdicts():
    """What the judges said, oldest first: [{page: what it holds, file, clear}]."""
    try:
        return [r for r in map(json.loads, JUDGED.read_text().splitlines()) if {"page", "clear"} <= r.keys()]
    except (OSError, ValueError, AttributeError):
        return []


def reviewed(path, said=""):
    """A cold judge looked at this page as it is now: it is clear, or it had its two rounds and `said` names the faults."""
    rows, now = verdicts(), mark(path.read_bytes())
    mine = [r for r in rows if r["page"] == now]
    rounds = [r for r in rows if r.get("file") == str(path.resolve())]
    return any(r["clear"] for r in mine) or bool(mine) and len(rounds) > 1 and bool(re.search(r"\bfaults?\b|\bfallas?\b|\bdefectos?\b", said, re.I))


def dropped(turn):
    """The page a judge refused since his last message, that nobody finished, or ''. "keep orchestrating upstream quality" (d5282935, 2026-12-24): 13 of 19 pages were left at their refusal, 9 after one round, until he wrote again."""
    him = next((s.at for s in turn.since_him if s.who == "him"), "")[:19]
    looks = " ".join(str(s.given.get("command")) for s in turn.since_him if s.tool == "Bash" and re.search(r"run\.py\S* look ", str(s.given.get("command"))))
    if not him or not looks or turn.running or any(map(turn.wakes, turn.since_him)):  # somebody is on it, and wakes this chat
        return ""
    last = [r for r in verdicts() if r.get("file") and r.get("at", "")[:19] >= him and Path(r["file"]).name in looks][-1:]  # shortcut: only the last one judged, since a new picture of the same page has another name (ef04ca0d)
    return next((r["file"] for r in last if not r["clear"] and Path(r["file"]).is_file() and not reviewed(Path(r["file"]), turn.words)), "")


def unseen(turn):
    """The page, or the picture of a design, that this puts before him and no judge cleared, or ''. Whoever made it."""
    given, shown = turn.given, []
    if turn.tool == "edit_version":
        return "" if given.get("path") and not str(given["path"]).endswith(".html") else "an edit made straight on the live page"
    draft = lambda f, caption="": bool(re.search(DRAWN, f, re.I)) and not f.lower().endswith(".mp4") and bool(re.search(DRAFTS[0], Path(f).name, re.I) or re.search(DRAFTS[1], caption, re.I))
    if turn.tool == "publish_version":
        shown = [("the page", str(given.get("content", "")).encode())]
    elif turn.tool == "show_widget":
        shown = [("the drawing", str(given.get("widget_code", "")).encode())] if re.search(DRAFTS[0] + r"|screen|pantalla", str(given.get("title")), re.I) else []
    elif turn.tool == "open_wizard":  # it opens the brief itself
        shown = [unquote(str(given["briefUri"])).removeprefix("file://")] if given.get("briefUri") else []
    elif turn.tool not in ("", *REPLY.split("|")):
        files = [str(f.get("path", "")) if isinstance(f, dict) else str(f) for f in given.get("files") or []]
        shown = [f for f in files if re.search(OPENS_ALONE, f, re.I) or draft(f, str(given.get("caption")))]
    else:  # a link in what he reads, or his chat calling finished a design it has just opened
        shown = [f for link in re.findall(r"\]\(([^)\n]+)\)", turn.words) if draft(f := unquote(link).removeprefix("file://")) or re.search(OPENS_ALONE, f, re.I) and "://" not in f]
        shown += [f for s in turn.now if s.tool == "Read" and draft(f := str(s.given.get("file_path")))] if re.search(FINISHED, turn.words, re.I) else []
    if not shown:
        return ""
    from summon import own  # it loads the whole kit: only when there is a page to look at
    clear = {r["page"] for r in verdicts() if r["clear"]}
    for one in shown:
        path = Path(turn.home, one).expanduser() if isinstance(one, str) else None
        if path and own(path):
            continue
        if path and re.search(SOLID, path.name, re.I):  # a judge reads pictures: the model is cleared by its own still, beside it
            stills = [s for s in path.parent.glob("*") if s.stem == path.stem and re.search(r"\.(?:png|jpe?g|webp)$", s.name, re.I)]
            if not any(mark(s.read_bytes()) in clear for s in stills):
                return f"a picture of {path.name}, saved beside it as {path.stem}.png"
            continue
        if mark((path.read_bytes() if path.is_file() else b"") if path else one[1]) not in clear:
            return path.name if path else one[0]
    return ""


def drawn(step):
    """This step put a picture or a page in front of him."""
    return not step.error and (step.tool in ("publish_files", "publish_version", "show_widget") or step.tool == "SendUserFile" and any(re.search(DRAWN, str(f), re.I) for f in step.given.get("files") or []))


@rule(REPLY + "|" + "|".join(START) + "|publish_files|publish_version|edit_version|show_widget|SendUserFile|open_wizard", ends=True)
def card(turn):
    """One click approves a projection."""
    if turn.tool not in START:
        if not turn.goldfish and (page := unseen(turn)):
            return (f"No judge has cleared {page}, and he is not the first to look, whoever made it. In a file of its own: python3 {shlex.quote(str(Path(flow.__file__).resolve().with_name('run.py')))} look FILE, with "
                    "--as design (a picture of a screen or a thing), infographic (what he gets, in one picture), projection (what he is to approve, whole) or report (what happened), and --show \"STATE = CONTROL > CONTROL\" for a page. Raise what it finds, and show that same file when it is clear.")
        if turn.tool not in ("", *REPLY.split("|")):
            return ""
        if turn.tool and not turn.goldfish and (page := dropped(turn)):
            return (f"The judge refused {Path(page).name} and this goes back to him with it unfinished: he does not have to ask for it again. Fix what the judge named and run the same `run.py look {shlex.quote(page)}` on it now. "
                    "After two rounds it may go as the judge last saw it, with its faults named in one line.")
    if turn.tool in START:
        if re.search(r"Owner['\u2019]s words:[*_`\s]*[\"\u201c\u00ab]", f"{turn.given.get('prompt', '')}\n{turn.given.get('background', '')}\n{turn.given.get('remaining_plan', '')}", re.I) and not claimed(turn):
            return unquoted_order(turn) + template(here(turn))  # a quote is checked whoever opened the turn, and on a hand-off too
        if not fish(turn.given) and turn.past and turn.past[turn.began].who == "note":  # the app starts nothing on another session's word: the orchestrator's own card is the only way it spawns its lead
            return ""
        if turn.tool == "hand_off_to_session":  # it passes on the task he already gave, and has no `initiation`
            return ""
        if turn.given.get("initiation") == "user_asked" and turn.starts:
            return "" if claimed(turn) else unquoted_order(turn) + template(here(turn))
        return (
            "This start waits for his click. " + (SEEN if turn.starts else "The app starts a session only when he has written in this chat: run it with the Agent tool, isolation worktree, and log it. The next approval he owes this work is asked in THIS chat: his press opens a turn of his here, and from it you start goldfish he sees under you. ") + template(here(turn)))
    if turn.tool and re.search(DESIGN, turn.ask, re.I) and not any(map(drawn, turn.past)):  # shortcut: any one in this chat counts, tie it to the design when an old one hides a miss
        return "He is asked about a design he cannot see. First send a projection he opens on his phone: a mockup, the stack, its cost, where a rival wins, and what his yes covers. Then ask."
    if not any(s.tool in (*START, *ORDER, "Agent") for s in turn.past):  # no session was ordered here: a card is a part of his product
        return ""
    if errand := re.search(ERRAND, turn.words, re.I | re.M):
        return f"This makes him carry words to another session: {' '.join(errand[0].split())[:120]!r}. Ask him here with one button (wrap_up), and pass his answer on yourself with SendMessage."
    for sent in re.finditer(r"\b(?:(?:dale|da|haz|hazle|click|press|tap)\b[^.\n]{0,40}|start (?:it|them|the \w+|\w+ \w+)(?: \w+)? (?:from|on|with|by) (?:\w+ )?)(?:tarjeta|\bcard\b)", turn.words, re.I):
        if not re.search(r"(?:n't|\b(?:not|never|no|no le|nunca|sin))\s*$", turn.words[:sent.start()], re.I):
            return "This sends him to click a card. Take the card back, have the lead start the goldfish, then tell him what is running."


BAR = r"\b(?:kit|adk|ex[aá]men|prueba|meta|promesa|requisito|goliath|check|test|exam|goal|promise|requirement)s?\b"
LOWERS = (rf"{BAR}[^?.\n]{{0,20}}\b(?:exi[gj]\w*|requier\w*|pid[ea]\w*|requires?|demands?|asks? for|needs?)\b[^?.\n]{{0,20}}\b(?:solo|s[oó]lo|only|just|menos|fewer|less)\b[^?\n]*"
          rf"|\b(?:bajo|bajamos|relajo|aflojo|quito|recorto|salto|omito|lower|relax|loosen|drop|skip) (?:a \w+ del? )?(?:\w+ ){{0,2}}{BAR}[^?\n]*|\b(?:acept\w+|accept\w*|doy por \w+)\b[^?\n]*\b(?:fall[ea]n?|en rojo|fails?|is red)\b")  # a check, a promise or what the kit demands; never what his yes costs
REPAIR = r"¿(?:arreglo|reparo|corrijo)\b|¿quito [^?\n]*\b(?:repetid|duplicad)[oa]s?\b|\b(?:should|shall) I (?:fix|repair)\b"  # in the lab a repair needs no yes of his (03f681ed, 2026-12-26: "¿Quito los mensajes repetidos?")
HALTED = r"\bme detuviste\b|\byou (?:stopped|interrupted) me\b|\bhe stopped (?:it|me)\b"  # what a session says when he stopped it
UNSAID = r"\bhe has(?: not|n't) (?:said yes|given (?:that|his) (?:go|yes))\b"  # he never said yes (09a5da12, 2026-12-26: told to start a theme he had not approved)


IDLE = r"¿(?:qu[eé] (?:quieres|deseas) que (?:haga|hagamos)|qu[eé] hago ahora)\?|\bwhat (?:would you like|do you want) me to do(?: next)?\?|\bwhat should I do(?: next| now)?\?"  # 3a08b7b7: cold started, it read nothing and asked


@rule(REPLY, ends=True)
def pick(turn):
    """Choices are yours; cold start checks first."""
    stopped = next((s.text for s in reversed(turn.past) if s.who == "him"), "").startswith("[Request interrupted") or any(s.who == "note" and re.search(f"{HALTED}|{UNSAID}", s.text, re.I) for s in turn.now)  # what he stopped by hand, here or in the session he is told about, starts again only on his word
    if any(s.tool in START and s.error and "once the user asks you here" in s.result for s in turn.since_him):  # the app itself waits for his word in this chat (2026-12-25: a LAB that another chat started)
        return ""
    if not stopped and re.search(IDLE, re.sub(QUOTED, "", turn.words), re.I):
        return (f"You ask him what to do. A cold start is a shift onboarding ({Path(__file__).resolve().parents[1] / 'spec/BABYSITTING.md'}, section 3): index the project goal, have the technical overview critiqued, "
                "grade the core modules as giant shadows, map the line and the campus, and order the productivity projection. Build nothing until he promotes one to Goliath.")
    if not stopped and (found := re.search(GO, re.sub(QUOTED, "", turn.words), re.I)) and not re.search(HIS, found[0], re.I):
        return f"You stop to ask for a go: {found[0]!r}. If he ordered it, start it now, end with what is done, and ask only what is his: money, his machine, main, deleting."
    if found := re.search(LOWERS, turn.ask, re.I):
        return f"This asks him to want less so that a check passes: {found[0]!r}. What was promised stays. Work on what he can open, and say plainly what is not met."
    crew = any(s.tool in (*START, *ORDER, "Agent") for s in turn.past)
    kit = turn.lab and re.search(rf"{BAR}|{REPAIR}", turn.ask, re.I) and not re.search(r"abandon|\bdrop|\bborr|elimin|delet|p[uú]blic|enciend|activ|apag|settings|ajustes", turn.ask, re.I)  # giving up a goal, deleting, publishing and his app's settings are his; "stop asking me for trivial project foundational principles!" (03f681ed, 2026-12-26)
    if turn.ask and (kit or re.search(SEAT, turn.ask, re.I) or re.search(MAYBE, turn.ask, re.I) and re.search(f"{MINE}|{ORDERS}" if crew else MINE, turn.ask, re.I)) and not re.search(HIS, turn.ask, re.I):
        return f"This is yours to decide, not his: {turn.ask!r}. Decide it, order it, and bring him the result." + (" What he wants of the ADK is written in spec/: read it there." if kit else "")


ANSWERS = r"respuesta|respond|contest|elig[ea]|escog|answer|repl(?:y|ies)\b|choose|pick\b|\?"
NUMBERED = r"\b1\s?[a-e]\b[\s,·/]+2\s?[a-e]\b"  # `1a 2a 3a 4a`: he is asked to type a code
YES_NO = r"(?:\?[^\w\n]*|\b(?:respond|contest|answer|reply)\w*[^\n?]{0,40}?)\b(?:s[ií]|yes|y)\s*(?:/|\||,?\s(?:o|or)\b)\s*no?\b"
BEST = r"\b(?:recommended|recomendad[oa]|recomiendo)\b"


def poll(turn):
    """The decision this text asks him to type, or '': one shown as buttons in this turn is no poll."""
    shown = lambda tool, given: tool == "AskUserQuestion" or tool == "wrap_up" and bool(asked(given) and (given.get("actions") or given.get("steps")))
    if turn.goldfish or WORKTREE in turn.home or shown(turn.tool, turn.given) or any(shown(s.tool, s.given) and not s.error for s in turn.now):
        return ""
    found = re.search(YES_NO, re.sub(QUOTED, "", turn.words), re.I)
    typed_ = next((m for line in turn.words.splitlines() if re.search(ANSWERS, line, re.I) and (m := re.search(NUMBERED, line, re.I))), None)
    return (found or typed_)[0].strip(" ?*") if found or typed_ else ""


def bare_card(given):
    """What a question card leaves unsaid of the four facts: what the item is, what each answer changes, and which one is recommended; or ''."""
    qs = given.get("questions") or []
    if isinstance(qs, str):
        try:
            qs = json.loads(qs)
        except ValueError:
            return ""
    for q in qs if isinstance(qs, list) else ():
        if not isinstance(q, dict):
            continue
        options = [o if isinstance(o, dict) else dict(zip(("label", "description"), [*re.split(r"\s*[:\u2014]\s+", str(o), maxsplit=1), ""])) for o in q.get("options") or []]
        about = [part for part in re.split(r"(?<=[.!?:\n])\s+", str(q.get("question", ""))) if not part.rstrip().endswith("?")]
        lacks = ["what the item is, in a sentence before the question"] * (not any(len(part.split()) > 3 for part in about))
        lacks += [f"what {o.get('label')!r} changes" for o in options if len(str(o.get("description", "")).split()) < 3]
        lacks += ["one option marked as recommended"] * (sum(bool(re.search(BEST, f"{o.get('label')} {o.get('description')}", re.I)) for o in options) != 1)
        if lacks:
            return "; ".join(lacks)
    return ""


@rule(REPLY, ends=True)
def summon(turn):
    """Ask with buttons."""
    kit = shlex.quote(str(Path(__file__).resolve().with_name("summon.py")))
    if found := poll(turn):
        return f"You ask him to type his decision: {found!r}. Ask it with AskUserQuestion: what the item is, what a yes changes, what a no leaves, and one recommendation. python3 {kit} CAMPUS LEVER writes the shift card and that question. Do not repeat the text he has read."
    if turn.goldfish or WORKTREE in turn.home:
        return ""
    if turn.tool == "AskUserQuestion" and (lacks := bare_card(turn.given)):
        return f"He cannot decide from this card. It lacks, in his words: {lacks}."
    if turn.ask and sitter(turn) and not any(not s.error and (s.tool == "open_wizard" or s.tool == "Bash" and re.search(r"\bsummon\.py\b", str(s.given.get("command")))) for s in turn.since_him):
        return f"A decision comes with the shift card: spend, line of command, tickets. Run python3 {kit} CAMPUS LEVER, show what it writes, then ask."


NOTICE = re.compile(r'\[Cross-session idle notice\] "(?P<who>[^"]*)".*?reports: \u00ab(?P<said>.*?)\u00bb'
                    r'|The session "(?P<title>[^"]*)"[^\n]{0,200}?finished a turn.*?It reported[^:]*: "(?P<report>.*?)"\s*Read it'
                    r"|<task-id>(?P<task>[^<]*)</task-id>.*?<status>(?P<status>[^<]*)</status>"
                    r"|\[Message\]\s+timestamp=\S+\s+sender=(?P<agy_who>\S+)[^\n]*?content=(?P<agy_what>.*?)(?:\n</SYSTEM_MESSAGE>|$)", re.S)
SAME = r"\b(?:sin (?:cambios|novedad(?:es)?)|no hay (?:novedad(?:es)?|cambios)|nada (?:nuevo|cambi[oó])|no cambia nada|no changes?|nothing (?:new|has changed|changed))\b"
NEWS = "[\U0001f534❓✅]"  # broken, his to decide, or done: a line he wants even when a notice brought it
EXCEPTION = "This notice brings nothing new"


def items(text):
    """What the automatic notices in this text report: {(who, what)}."""
    return {tuple(" ".join(part.split()) for part in found.groups() if part is not None) for found in NOTICE.finditer(text)}


def stale(text, before):
    """This text is only notices, and each was seen since the last order or edit of this chat, or says itself that nothing changed."""
    moved = max((i for i, s in enumerate(before) if s.tool in ORDER and str(s.given.get("message") or "").strip() or s.tool in (*START, "Agent", "Edit", "Write")), default=-1)
    known = set().union(*(items(s.text) for s in before[moved + 1:] if s.who == "note"))
    return bool(found := items(text)) and all(item in known or re.search(SAME, item[-1], re.I) and not re.search(NEWS, item[-1]) for item in found)


def quiet(turn):
    """A turn only a notice opened, about to tell him that nothing changed: he manages by exception (edbbdeb1, 23:11 to 23:12)."""
    if turn.tool not in ("", "wrap_up") or turn.goldfish or not turn.past or turn.past[turn.opened].who != "note" or re.search(NEWS, turn.words):
        return ""
    him = max((i for i, s in enumerate(turn.before) if s.who == "him"), default=-1)
    owed = him >= 0 and not any(s.who == "say" for s in turn.before[him:])
    worked = any(s.tool in ("Edit", "Write", *START, "Agent") or s.tool in ORDER and str(s.given.get("message") or "").strip() for s in turn.now)
    note = turn.past[turn.opened].text
    if owed or worked or not items(note) or not (stale(note, turn.before) or re.search(SAME, turn.words, re.I)):
        return ""
    return f"{EXCEPTION}: write him nothing, no recap and no TLDR. Keep what will wake you, and end. He hears when something breaks, is finished, or needs him."


@rule(REPLY, ends=True)
def watch(turn):
    """Read ordered sessions first."""
    if why := quiet(turn):
        return why
    for session, i in ordered(turn.before, wrote=turn.lab).items():  # a lead's messages go up, to report
        # shortcut: one look after the order is enough; ask again by age when a session he waits for finishes after that look
        if minutes(turn.past[i].at, turn.at) >= (2 if session in ordered(turn.before, wrote=False) else 10) and not seen(session, turn.past[i + 1:]):
            return f"You ordered {session} and have not looked since. Read it with list_events, check what it finished, then write to him."
    if turn.tool in ("", "wrap_up") and turn.hinted and (open_ := turn.unwoken):  # told at the order, and ended without it
        return wake(open_)


def wake(sessions):
    """How a lead is woken by its work: said with the order, where it stops nothing, and once more when it ends without it."""
    return (f"{WAKE} when {', '.join(sessions)} finishes: he would have to write. Before you end, SendMessage to its name in ListAgents (a local_ id cannot be subscribed) with notify_when_idle: true. "
            "If nothing was subscribed: a Bash with run_in_background that loops with sleep until its commit or check is there, and exits 1 when it gives up. "
            "When woken: look, run the check, then order the next piece or show him the result. Still nothing is no message to him.")


def hint(turn):
    """What an order is told as it leaves, or a "done" before he reads it, or ''."""
    claim = " ".join(part for part in re.split(r"[.;:\n]+(?=\s|$)", turn.words) if not re.search(rf"\b(?:{flow.NO})\b", part, re.I))  # "not done yet" claims nothing
    if turn.tool == "wrap_up" and not turn.goldfish and re.search(DONE, claim, re.I) and not re.search(OPENS, turn.words) and not any(s.tool == "SendUserFile" and not s.error for s in turn.since_him):
        return "This says done, and he was sent nothing he can open. In your closing message give the link or file where he sees it, or say plainly: not delivered."
    to = addressee(turn.given)
    if turn.goldfish or turn.tool not in ORDER or to == "main" or turn.given.get("notify_when_idle") and not SESSION.fullmatch(to) or turn.hinted or above(to, turn.past) or started(to, turn.past):
        return ""
    return wake([to])


def verbatim(turn):
    """His sentence as he typed it, when this order comes from him and leaves without it, or ''."""
    key = "message" if turn.tool in ORDER else "prompt" if turn.tool in (*START, "Agent") and turn.given.get("subagent_type") not in READERS else ""
    if not key or not turn.given.get(key) or turn.goldfish or not turn.past or turn.past[turn.began].who != "him":
        return ""
    to, words = addressee(turn.given), typed(turn.past[turn.began].text)
    again = any(s.tool in ORDER and not s.error and addressee(s.given) == to for s in turn.past[turn.began:])  # the same session heard it already
    has = " ".join(words.split()) in " ".join(f"{turn.given[key]} {turn.given.get('background', '')}".split())
    return "" if len(words.split()) < 3 or has or turn.tool in ORDER and (again or above(to, turn.past)) else words


@rule("wrap_up", ends=True)
def narrow(turn):
    """Machine blocked: order other work."""
    reset = weekly(turn.reading)[1]
    when = reset and day(reset).astimezone()  # "from the 27th" waits for a reset only when the week resets that day
    date = when and rf"(?:(?:{MONTHS[when.month - 1]})\w*\.? {when.day}\b|{when.day} (?:de )?(?:{MONTHS[when.month - 1]}))"
    waiting = any(re.search(WAITS, line, re.I) and re.search(PLAN, line, re.I) for line in re.split(r"[.\n]", turn.words))
    if (waiting or date and re.search(AFTER + date, turn.words, re.I)) and not any(re.search(r"\b(?:run\.py ticket|pickup\.py)\b", str(s.given.get("command"))) for s in turn.since_him):
        return f"Work does not wait for a reset. Write the open ticket and move it now: {MOVE}. If no app answers, say which ones you asked and what they said."
    if turn.spent < 95 and (found := re.search(STOPS, re.sub(QUOTED, "", turn.words), re.I)) and not turn.ordered_here:
        return (f"You stop for the tank: {found[0]!r}, and " + (f"it is at {turn.spent:g} %" if turn.spent else "you have no fresh reading of it: call get_usage") + ". He wants work until 95 %, and no mark wakes a session that ended. Take the next piece now; "
                "if none is left, say so and say nothing of the tank.")
    if found := re.search(PROVES, turn.words, re.I):
        return f"This proof waits for days of his: {found[0]!r}. His saved chats already hold them: replay those now, and tell him what they show."
    if not any(s.tool in (*START, *ORDER, "Agent") for s in turn.past):  # nobody to order
        return ""
    waits = r"(?:tu|su) (?:máquina|cortadora|impresora)\b|your (?:machine|cutter|printer)\b"
    needs = r"\b(?:wait|esper|need|necesit|falta)\w*"  # 92dc78, 44c965: a report that only names his machine waits for nothing
    his = r"\b(?:consult|pregunt)\w*|\bask(?:ing)? you\b"  # d5282935, 09:37: "I ask you only for money, your cutter, main, deleting" waits for nothing
    if any(re.search(waits, line, re.I) and re.search(needs, line, re.I) and not re.search(his, line, re.I) for line in re.split(r"[.\n]", turn.words)) and not any(s.tool in (*START, *ORDER, "Agent") for s in turn.now):
        return "This waits for his machine and nothing else was set moving. Order one area that needs no machine, now, then write to him."


@rule(".*", ends=True)
def log(turn):
    """Long commands: background."""
    if turn.goldfish or not turn.ordered_here:  # the last order was his: he is in this chat. A goldfish is judged on its elephant's chat: its own lines never count
        return ""
    ran = [*[(s.tool, s.at) for s in turn.now], ("", turn.at)]
    shut = any(a[0] == "Bash" and "T" in a[1] and "T" in b[1] and minutes(a[1], b[1]) > 2 for a, b in zip(ran, ran[1:]))  # one already kept orders out
    if shut and turn.tool == "Bash" and (turn.given.get("timeout") or 0) > 120_000 and not turn.given.get("run_in_background"):
        return "No order reaches you while this runs. Start it with run_in_background and do another part meanwhile."
    told = max((i for i, s in enumerate(turn.past) if s.who in ("him", "say") or s.who == "note" and (
        "<cross-session-message" in s.text or i and turn.past[i - 1].who == "say")), default=0)  # a notice counts only when it wakes a session that had ended
    silent = turn.past[told:]
    if turn.tool in ("ToolSearch", "update_plan", "wrap_up") or not silent or "T" not in silent[0].at or sum("[log]" in s.result for s in silent) > 1:  # twice at most: it never locks a session
        return ""
    quiet = minutes(silent[0].at, turn.at)
    if quiet >= QUIET:
        return (f"{quiet:.0f} minutes without a word in this chat. Write one line now, then go on: what he can open that you opened and saw work, or \"nothing yet\" and why. "
                "If your last line also said nothing yet, change how you work: show the smallest piece that runs.")


def language():
    """His, set once in his own rules: `OWNER_LANGUAGE: Spanish (Mexico)`; '' when it is not."""
    try:
        found = re.search(r"^OWNER_LANGUAGE:\s*(\w+)", (Path.home() / ".claude/rules/ora.md").read_text(), re.M)
    except OSError:
        found = None
    return found[1].lower() if found else ""


@rule(REPLY, ends=True)
def tongue(turn):
    """Three short lines in his language: works, missing, one question if his; no jargon."""
    other, sign = NEIGHBOUR.get(language(), ("", ""))
    said = re.sub(QUOTED, "", turn.words if turn.tool else "\n".join(re.findall(r"^\W*TLDR.*", turn.words, re.M | re.S)))
    if not turn.goldfish and (found := flow.INSIDE.search(said)):
        return f"{found[0]!r} is a word of the kit, and any reader must understand this. Say project, proposal, goal, specialist, supervision or project lead, in his language, and approve for promote."
    if other and not turn.goldfish and len(re.findall(sign, said, re.I)) > 1:
        return f"This is {other}, and he reads {language().capitalize()}: write that part again in his language, and nothing else."


@rule("wrap_up", ends=True)
def sizes(turn):
    """See his screen small and dark first."""
    if not any(s.tool == "SendUserFile" and flow.PICTURE.search(str(s.given.get("files"))) for s in turn.since_him):
        return ""
    # shortcut: sees only looks through the browser tools; read a script's pictures too once one of them misleads him
    size, light, local, looks = "his", "his", False, set()
    for s in turn.since_him:
        for name, given in [(a.get("name", ""), a.get("input") or {}) for a in s.given.get("actions") or [] if isinstance(a, dict)] or [(s.tool, s.given)]:
            if name == "resize_window":
                preset = "his" if given.get("preset") == "desktop" else given.get("preset")  # it only gives back his own size
                size, light = given.get("width") or preset or size, given.get("colorScheme") or light
            local = local or bool(re.search(r"//(?:localhost|127\.0\.0\.1)\b", str(given.get("url"))))
            if given.get("action") in ("screenshot", "zoom"):
                looks.add((size, light))
    if local and looks and min(len({a for a, _ in looks}), len({b for _, b in looks})) < 2:
        return "You saw his screen in one window size or one theme only. Look again at about 960x700 and in the other theme (resize_window, then a screenshot), then say what holds there and what does not."


@rule("Bash|Write|Edit|" + REPLY, ends=True)
def popup(turn):
    """No windows on his screen."""
    if turn.tool in ("", *REPLY.split("|")):  # f4d6345a, 05:25: it saw the page blank, told him so, and left it open in front of him: "why are you showing me this?"
        acts = [act for s in turn.since_him if not s.error for act in ([(a.get("name", ""), a.get("input") or {}) for a in s.given.get("actions") or [] if isinstance(a, dict)] or [(s.tool, s.given)])]
        moves = [name for name, given in acts if name in ("navigate", "tabs_close") or name == "preview_start" and given.get("url")]
        blank = re.search(BLANK, turn.words, re.I)
        return ("You say this page is blank, and it is still open in front of him. Close its tab (tabs_close), then tell him."
                if blank and not re.search(r"\b(?:no|not|never|nunca)\b", blank[0], re.I) and moves and moves[-1] != "tabs_close" else "")
    text = "\n".join(str(turn.given.get(key, "")) for key in ("command", "content", "new_string"))
    own = r"(?![\"']?(?:\$\{?HOME|~))"  # his real one, by name
    shell = rf"\bexport HOME={own}|(?<!\S)HOME={own}\S[^\n;|&]*Chrome\.app"
    script = r"\{\s*\.\.\.process\.env\b[^{}]*?\bHOME\s*:(?!\s*process\.env)"  # every program it starts gets it; a HOME given to one server is right
    if re.search(r"Chrome\.app/Contents/MacOS", text) and re.search(f"{shell}|{script}", text) and "--use-mock-keychain" not in text:
        return ("This starts Chrome with another HOME: macOS finds no keychain there and asks him, over his work, with a button that resets his own. "
                "Start Chrome with --use-mock-keychain.")


@rule("Read|Edit|Write|NotebookEdit|Bash")
def lead(turn):
    """One ticket: goldfish builds and ends. Elephant orders and checks."""
    if turn.spent >= 95:  # no helper may start at a full tank: refusing here too left nobody to build
        return ""
    if turn.goldfish or turn.lab or turn.memory < HEAVY or any(s.tool == "Agent" and not s.error for s in turn.now):  # after the goldfish: its review, or a small fix
        return ""
    if turn.tool == "Bash":
        command = turn.given.get("command", "")
        touched = written(command) + re.findall(rf"\b(?:cat|sed -n|head|tail|nl)\b[^|;&\n]*?[\s\"']({CODE})", command)
    else:
        touched = [turn.given.get("file_path") or turn.given.get("notebook_path") or ""]
    code = [w for w in touched if re.search(CODE + "$", w) and not re.search(THROWAWAY, w)]  # a walk or a throwaway is the lead's own
    if code:  # reading it counts: a refusal after the code is typed pays for it twice
        return f"Your memory is {turn.memory // 1000}k tokens, read again at each step. Do not open or type {code[0]}: start one goldfish (one ticket, a named model, the check it must pass), then review its diff."


def here(turn):
    """The Goliath over this session. A worktree is no campus, so its parent's record speaks; one that cannot be read names none."""
    try:
        now = turn.goal
        if not now.root and "goal" not in turn.event and WORKTREE in turn.home:
            now = flow.goal(flow.campus(turn.home.split(WORKTREE)[0]))
        return now
    except Exception:
        return flow.goal(None)


def homes(turn):
    """{session: its folder} for each one this chat started."""
    return {found[0]: s.given.get("cwd") for s in turn.past if s.tool in START and (found := SESSION.search(s.result))}


def there(turn):
    """The Goliath of the other campus this chat last sent work to: what he says here is about it. None when the work is here."""
    if "goal" in turn.event:  # a replayed turn reads no record of today
        return flow.goal(None)
    known = homes(turn)
    for s in reversed(turn.past):
        if home := s.given.get("cwd") if s.tool in START else known.get(addressee(s.given)) if s.tool in ORDER else "":
            root = flow.campus(home.split(WORKTREE)[0])
            return flow.goal(root if root != flow.campus(turn.home.split(WORKTREE)[0]) else None)
    return flow.goal(None)


TEMPLATE = "A ticket has a named `model`"


def template(now):
    """What a ticket holds: said here only, so one refusal from any rule is enough."""
    text = (f"{TEMPLATE} (the Agent parameter) and these fields, each starting its line, with a value: "
            + " ".join(f"`{f}:`" for f in FIELDS) + ". `kind:` is build or review, one of them. A review has `files: none`; "
            "read-only research is such a review, or an Explore agent. A build says `Skill: PUBLISHER:SKILL`, looked for before it is ordered.")
    if now.root and now.state == "shadow":
        kit = shlex.quote(str(Path(flow.__file__).resolve()))
        text += f' No goliath is named: to build, name it first, in {now.root}: python3 {kit} name "GOLIATH" "CHECK" "HIS WORDS". From an idea with no project yet: methods.py start bigbang.'
    elif now.goliath:
        text += f' The Goliath named in {now.root} is "{now.goliath}": a build copies it.'
    return text


def fields(brief):
    """{name: values} for each field that starts a line: the rest of that line and the lines up to the next field."""
    found, out = list(HEADER.finditer(brief)), {}
    for head, after in zip(found, [*found[1:], None]):
        out.setdefault(head[head.lastgroup].lower(), []).append(brief[head.end():after.start() if after else len(brief)])
    return out


def goldfish_named(steps, to):
    """(position, names) of the latest start of the goldfish `to` names, or None."""
    for i, s in reversed(list(enumerate(steps))):
        if s.tool == "Agent" and not s.error and s.given.get("subagent_type") not in READERS:
            names = {s.given.get("name"), *re.findall(r"agentId: ([\w-]+)", s.result)}
            if to in names:
                return i, names


def sketched(root, got):
    """A screen is built from his newest drawing (7aca9eb4, 09:04: stageshow ran on an older picture, "is fucked up!"), and from all of it (80cc89b5, 2026-12-26: "controls it draws that the app lacks are not this ticket"; nobody asked him: "making inferences too poor")."""
    drawn = [p.name for p in (root / "docs/design/sketches").glob("[0-9][0-9][0-9][0-9]-*") if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg", ".pdf")]
    screen = any(re.search(r"\b(?:screen|pantalla|ui|wireframe)\b", re.sub(r"\b(?:no|not|without)\b[^.;,]*", "", v), re.I) for v in got.get("outcome", []))
    newest = [n for n in sorted(drawn) if n[:10] == max(drawn)[:10]]  # their names start with the day
    cut = re.search(r"[^.;,(\n]*\b(?:draws|drew|drawn)\b[^.;,)\n]*\b(?:is|are) (?:out\b|not (?:this|part)\b)[^.;,)\n]*", "\n".join(v for vs in got.values() for v in vs), re.I)
    if screen and newest and cut:
        return f'It drops part of his drawing without his word: "{cut[0].strip()}". He drew it because he wants it: take that out, and have what the app cannot do yet shown in its place, marked as not ready.'
    return "" if not screen or not newest or any(n in v for n in newest for vs in got.values() for v in vs) else (
        f"It builds a screen and names none of his newest drawings in docs/design/sketches/: {', '.join(newest)}. Put the one it follows in `read first:`.")


def forbidden(brief):
    """A brief that names a skill and forbids what that skill does gets the skill's name without its work (same ticket: "no ... filming")."""
    for path in re.findall(r"(/[^\s`,()]+/SKILL\.md)", brief):
        try:
            text = Path(path).read_text(errors="ignore")
        except OSError:
            continue
        banned = " ".join(re.findall(r"\b(?:no|not|don.t|never|without|skip|sin)\b([^.:;\n]*)", brief, re.I))
        # shortcut: only the work a brief has forbidden so far; add a word when another one costs him a turn
        if lost := [stem for stem in ("film", "screenshot", "rehears", "subagent") if re.search(rf"\b{stem}", banned, re.I) and re.search(rf"\b{stem}", text, re.I)]:
            return f"It names {path} and forbids what that skill does: {', '.join(lost)}. Take the ban out, or do not name the skill."
    return ""


VISIBLE = r"https?://|\blocalhost\b|\.(?:png|jpe?g|gif|mp4|html)\b"  # something he can open; "no screen change" names a screen too


def gaps(brief, now):
    """(fields it lacks, what else is wrong, its kind, it names something he can open): what a ticket must hold, for a chat and for the engine alike."""
    got = fields(brief)
    lacks, wrong = [f"`{f}:`" for f in FIELDS if not any(re.search(r"[^\W_]", v) for v in got.get(f, []))], []
    # the first word of each `kind:`, and whether its line goes on to name the other one
    lines = [re.findall(r"[a-z]+", next((line for line in v.splitlines() if re.search(r"[^\W_]", line)), "").lower()) for v in got.get("kind", [])]
    words = {w for line in lines for w in line}
    kinds = {line[0] for line in lines if line}
    kind = kinds.pop() if len(kinds) == 1 else ""
    if "`kind:`" not in lacks and (kind not in KINDS or words & KINDS != {kind}):
        kind = ""
        wrong.append("`kind:` must be one word, build or review.")
    if kind == "review" and "`files:`" not in lacks and not all(re.match(r"[\W_]*none\b", v, re.I) for v in got["files"]):
        wrong.append("A review changes nothing: `files: none`.")
    if kind == "build":
        wrong += [w for w in (sketched(now.root, got), forbidden(brief)) if w]
    opens = any(re.search(VISIBLE, re.sub(r"\b(?:no|without|sin)(?: (?:a|an|any|hay|un|una))? (?!https?:|localhost)[\w/-]*\.(?:png|jpe?g|gif|mp4|html)\b", "", v, flags=re.I), re.I) for v in got.get("outcome", []))  # "no index.html yet"
    late = flow.late(now) if kind == "build" else 0
    if late and not opens:
        wrong.append(f"This Goliath is late by {late:.0f} h: the next piece is one he can open. Say in `outcome:` its link or file, and what he does there.")
    if now.state == "shadow" and kind != "review":
        wrong.append("Nothing can be built in the shadow.")
    plain = lambda text: " ".join(re.findall(r"\w+", text.lower()))
    if now.goliath and kind == "build" and "`goliath:`" not in lacks and not any(plain(now.goliath) in plain(v) for v in got["goliath"]):
        kit = shlex.quote(str(Path(flow.__file__).resolve()))
        drop = f'python3 {kit} drop "HIS WORDS", then ' if now.state in flow.OPEN else ""
        wrong.append(f'The Goliath named in {now.root} is "{now.goliath}", not this one. Copy it, or, if he ordered something else, name that first: {drop}python3 {kit} name "GOLIATH" "CHECK" "HIS WORDS".')
    return lacks, wrong, kind, opens


def unresearched(brief):
    """"nor pack.md or skills research are being done" (03f681ed, 2026-12-25): in the 38 hours before, nobody had searched the catalog once. The search is done here, on the outcome of the order."""
    import tools
    got = fields(brief)
    if tools.named(brief, [*got.get("skill", []), *got.get("craft", [])]):
        return ""
    kit = shlex.quote(str(Path(tools.__file__).resolve()))
    found = tools.find(" ".join(fields(brief).get("outcome", [])))
    return ("It names no skill, so nobody looked for one. " + (f"The catalog has for this outcome: {'; '.join(f'{name} ({what[:70]})' for name, _, what in found[:4])}. " if found else "")
            + f"Look: python3 {kit} pack, and python3 {kit} find WORDS. Then write `Skill: PUBLISHER:SKILL`, or `Skill: none,` and why none fits.")


# shortcut: hand_off_to_session passes this session's own task on, so no ticket is asked of it
@rule("Agent|start_session|AskUserQuestion|" + "|".join(ORDER))
def ticket(turn):
    """Goldfish gets a whole ticket; asks nobody."""
    if turn.tool == "Agent" and turn.given.get("subagent_type") in READERS:
        return ""
    now = here(turn)
    if turn.tool in START and turn.given.get("cwd") and "goal" not in turn.event:  # the Goliath of the folder it will work in, not of this one
        now = flow.goal(flow.campus(turn.given["cwd"].split(WORKTREE)[0]))
    if not now.root:
        return ""
    if turn.tool in ORDER:
        to = addressee(turn.given)
        if started := goldfish_named(turn.past, to):
            i, names = started
            if any(o.tool in ORDER and not o.error and addressee(o.given) in names for o in turn.past[i + 1:]):
                return f"This is the third order to goldfish {to}. End it, cut the ticket smaller and start a new one."
        message = str(turn.given.get("message", ""))
        return unresearched(message) if re.match(r"\W*build\b", " ".join(fields(message).get("kind", [])), re.I) else ""  # a build ordered by letter
    if turn.goldfish:
        return f"You are a goldfish: one ticket, no {turn.tool}. Do the work yourself, then report what is done, what is open, or any safety/permission decision to your lead."
    if turn.tool == "AskUserQuestion":
        return ""
    if turn.spent >= 95:
        return f"Claude's tank is at {turn.spent:g} %. This ticket goes to another subscription, whole: {MOVE}."
    lacks, faults, kind, opens = gaps(f"{turn.given.get('prompt', '')}\n{turn.given.get('background', '')}", now)
    if turn.tool == "Agent" and not turn.given.get("model"):
        lacks.append("a named `model`")
    wrong = [f"It lacks {', '.join(lacks)}."] if lacks else []
    if turn.tool == "Agent" and turn.starts:
        wrong.append(SEEN.strip())
    if words := verbatim(turn):
        wrong.append(f'It lacks his order as he typed it. Put it first: `Owner\'s words: "{words}"`.')
    before = lambda s: " ".join(fields(f"{s.given.get('prompt', '')}\n{s.given.get('background', '')}").get("kind", []))
    built = [i for i, s in enumerate(turn.past) if s.tool in (*START, "Agent") and not s.error and re.match(r"\W*build\b", before(s), re.I)]
    if kind == "build" and len(built) > 1 and not opens and not any(
            s.who == "say" and re.search(r"https?://|\.png\b", s.text) or s.tool == "SendUserFile" for s in turn.past[built[-2]:]):
        wrong.append("Your last two goldfish gave him nothing to open, and this one names nothing either: his tank drains with no win. Edge cases wait. "
                     "Put what is built on his screen first, and say in `outcome:` the link and what he does there; if that is another lead's part, report and end.")
    wrong += [*faults, *filter(None, [kind == "build" and unresearched(f"{turn.given.get('prompt', '')}\n{turn.given.get('background', '')}")])]
    return " ".join(["This ticket is not whole.", *wrong, template(now), "Send it once, complete."]) if wrong else ""


def worked(turn):
    """Work for this Goliath: code, a goldfish, an order, a report on one, or his correction. Not another folder's work, nor a peer's message and its answer."""
    if not turn.past:
        return False
    opener = turn.past[turn.began]
    known = homes(turn)
    sender = SENDER.search(opener.text) if opener.who == "note" else None
    peer = sender and sender[1] not in known and sender[1]
    away = lambda home: bool(home) and not Path(home).resolve().is_relative_to(here(turn).root)
    for s in turn.past[turn.began:]:
        if s.tool in START and away(s.given.get("cwd")) or s.tool in ORDER and (addressee(s.given) == peer or away(known.get(addressee(s.given)))):
            continue
        files = [str(s.given.get("file_path") or s.given.get("notebook_path"))] if s.tool in ("Edit", "Write", "NotebookEdit") else written(str(s.given.get("command", "")))
        if s.tool in (*START, *ORDER, "Agent") or any(re.search(CODE + "$", f) and not re.search(THROWAWAY, f) for f in files):
            return True
    return turn.opens(opener) and (not (peer or sender and away(known[sender[1]])) if opener.who == "note" else bool(CORRECTS.search(typed(opener.text))))


def took(turn, now):
    """This chat named that Goliath, or a ticket gave it to it. accdd106, 2026-12-26: a chat asked for an installer was sent back to his old corrections."""
    return any(s.who in ("him", "note") and now.goliath in " ".join(fields(s.text).get("goliath", []))
               or s.tool == "Bash" and not s.error and re.search(r"flow\.py[\"']? name ", command := str(s.given.get("command"))) and now.goliath in command for s in turn.past)


def yes_pending(step):
    """A question only he can say yes to, that reached him and has no answer in it."""
    return (step.tool in REPLY.split("|") and bool(re.search(HIS, asked(step.given), re.I))
            and bool(step.result) and not step.error and not re.search(r"have been answered|The user answered", step.result[:60]))


def smaller(turn, check):
    """The ticket this chat was opened with proves something else than the whole Goliath: a goldfish ends with its own check."""
    opener = next((s.text for s in turn.past if s.who in ("him", "note")), "")
    proof = " ".join(fields(opener).get("check", []))
    return bool(proof) and check not in proof


def unproven(turn):
    """A result from another campus is shown to him while that campus's own check fails: said once, unless this turn ran that check itself."""
    now = there(turn)
    own = turn.home.split(WORKTREE)[0] + "/"  # a file of this folder is no result of another campus
    shown = any(s.tool == "SendUserFile" and not s.error and not all(str(f).startswith(own) for f in s.given.get("files") or []) for s in turn.past[turn.began:]) or any(
        session in s.text for s in turn.now if s.who == "note" for session, home in homes(turn).items() if home and flow.campus(home.split(WORKTREE)[0]) == now.root)  # the report of a session of this folder is not that campus's
    if now.state not in flow.OPEN or not shown or turn.refused or any(now.check in str(s.given.get("command")) for s in turn.past[turn.began:]) or flow.probe(now.check, now.root) != "none":
        return ""
    return f"You show him work on \"{now.goliath}\", and its check still fails: `{now.check}` in {now.root}. Run it there, tell him first what it names, and call nothing done."


@rule("wrap_up")
def goal(turn):
    """Open Goliath: nothing ends while check fails."""
    try:  # any fault in here lets the ending through: this rule never locks a session by accident
        began = time.monotonic()
        if why := unproven(turn):
            return why
        now, place, tree = here(turn), None, WORKTREE in turn.home
        if tree:  # its code is judged where it is; the record stays the campus's
            campus, _, branch = turn.home.partition(WORKTREE)
            place = Path(campus + WORKTREE + branch.strip("/").split("/")[0])
            if now.state == "built" or smaller(turn, now.check):
                return ""
        built = now.state == "built" and now.at and turn.past and minutes(turn.past[turn.began].at, now.at) > -1 / 60  # passed in this turn; a row has no fraction of a second
        if not (built or now.state in flow.OPEN) or not now.root or not now.check or not now.root.is_dir() or not took(turn, now) or not worked(turn):
            return ""
        if turn.running or re.search(HIS, turn.ask, re.I) or any(yes_pending(s) for s in turn.since_him) or (turn.tank or 0) >= 95 or turn.refused:  # holding again only makes it write him the same line
            return ""
        shown = any(s.tool == "SendUserFile" and flow.PICTURE.search(str(s.given.get("files"))) for s in turn.past[turn.began:])
        picture = "" if shown else f"Send him a picture of {now.goliath} working that he can open (SendUserFile), then end."
        if built:
            return picture and f"`{now.check}` passed in this turn. {picture}"
        found = flow.probe(now.check, place or now.root, limit=max(1, 15 - (time.monotonic() - began)))  # the hook has 20 seconds for both checks
        if tree and found == "found":  # it passes there, not yet on the campus
            return ""
        kit = shlex.quote(str(Path(flow.__file__).resolve()))
        if found == "found":
            if now.state == "reopened" and not shown:
                return (f"He corrected {now.goliath} after `{now.check}` passed, so that check does not see what he saw. In {now.root}, name one that fails on his words: "
                        f'python3 {kit} name {shlex.quote(now.goliath)} "NEW CHECK", or send him a picture of it fixed.')
            flow.log(now.root, now.goliath, now.check, "pass")
            return picture and f"`{now.check}` passes. {picture}"
        if found == "running":
            return f"`{now.check}` takes longer than this hook waits, and it goes on by itself. Wait for its answer: python3 {kit} check, in {now.root}. Then end, or finish what it shows."
        if found == "unreadable":
            return f"The kit could not run `{now.check}` for {now.goliath}: it timed out or did not start. You must: run it in {now.root} and finish what it shows."
        late = flow.late(now)
        why = (f"Late by {late:.0f} h. " if late else "") + f"{now.goliath} is not done: `{now.check}` fails in {place or now.root}. Finish it before you end."
        if now.state == "derailed":
            why += " It is derailed. Keep that check as it is; order a smaller ticket: one thing the check names."
        if not turn.usage[1] or minutes(turn.usage[1], turn.at) > 60:
            why += " Read get_usage if this session has it: the 10 % look hangs on it."
        return why
    except Exception:
        return ""
