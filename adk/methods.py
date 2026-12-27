"""methods: BMAD, GSD or EGM on a Goliath of his, whose own check says when it is done.

  python3 adk/methods.py start brief|bigbang|bmad|gsd|egm "GOLIATH"   writes docs/plan/METHOD.md, for the Goliath that is open
  python3 adk/methods.py next                            the first step with no evidence, who does it and where the evidence goes
brief when he asks for a brief, a value proposition or an idea on one page: three steps and one goldfish, never a build of many tickets. bigbang when there is an idea and no project yet: the brief first,
then the stack, the folder and the first piece he opens. bmad when the product is not clear yet, gsd when the work is long, egm when a design needs doubt. These are starters in this kit's own words:
nothing is installed or fetched, and a publisher's skill is named when it is on this machine. Exit 2 when refused."""
import re
import shlex
import sys
import time
from pathlib import Path

import flow
import tools

BRIEF = [  # "simple brief orchestration is failing" (03f681ed, 2026-12-25): one page went through eleven hours, four goldfish and three forms, and it was not what he asked for
    ("ask", "elephant", "Write his words as he typed them, and beside them what the page must hold: how it works, what to buy, the total cost, unless he named something else. Then look for the skills before anybody draws: `tools.py pack brief` and `tools.py find WORDS`. Write the one that is used and why, or why none fits. Ask him only what nobody can look up.", ""),
    ("page", "goldfish", "One ticket, one goldfish, one HTML file. No picture in its place, no second page, no part of the product built for it. It is judged with `run.py look FILE --as brief`; two rounds at most, then he sees it with its faults named. Evidence: the path of the file and the verdict.", ""),
    ("approve", "him", "Send him the page. Ask with a button, in these words: `Approve the brief?` or `¿Apruebas el brief?`. The evidence quotes his press or his typed yes: `His words: \"...\"`.", "")]

BIGBANG = [*BRIEF,  # the runbook the older kit had and this one lost when its folder moved (2026-12-24): no stack is chosen before he approves what it is for
    ("stack", "elephant", "Settle what it is built with, from the brief: `tools.py pack stack`, then `tools.py find WORDS`. Each part names the option it beat. The version is the newest stable one in its own documentation, read today and never remembered. Write the one command that starts the empty project.", "source-driven-development"),
    ("ground", "elephant", "Make the folder ready: git, that command, a test command that runs, an AGENTS.md of one page that points to the brief, the stack and the checks, and this kit: `install.py install FOLDER`, until `install.py doctor FOLDER` says ok. Write what each one answered.", ""),
    ("first", "goldfish", "The thinnest piece of the brief that works from end to end, by one goldfish with one ticket. Write the link or the file where he opens it.", "incremental-implementation")]

METHODS = {  # name: (where it comes from, [(step, who, what to do, the publisher's skill)])
    "brief": ("", BRIEF),
    "bigbang": ("", BIGBANG),
    "bmad": ("https://docs.bmad-method.org/", [
        ("clarify", "elephant", "Say what must be true when it works, what must not change, and what is left out. Mark each guess as a guess.", "bmad-agent-analyst"),
        ("plan", "elephant", "Cut it into stories. A story is one thing he can see working, of about 500 changed lines. The ticket is the whole spec of its story.", "bmad-agent-po"),
        ("build", "goldfish", "One story in a fresh chat: build it, test it, have it reviewed. Write what ran and what it answered. Then the next story.", "bmad-build"),
        ("learn", "elephant", "Say what each story taught, and what changes in the plan because of it.", "bmad-retrospective")]),
    "gsd": ("https://github.com/open-gsd/gsd-core", [
        ("discuss", "elephant", "Settle the choices that change the result before anyone plans. Write the choice and its reason.", "gsd-discuss-phase"),
        ("plan", "elephant", "Small tasks in order. Each has a command that checks it, and the way that command fails today.", "gsd-plan-phase"),
        ("execute", "goldfish", "Each task in a fresh chat, its result on disk before the next one starts.", "gsd-execute-phase"),
        ("verify", "elephant", "Run every check yourself. Write found, none or unreadable: one that could not look is not a pass.", "gsd-verify-work"),
        ("ship", "elephant", "Put it where he can open it, and write the link or file.", "gsd-ship")]),
    "egm": ("https://github.com/google/elephant-goldfish-model", [
        ("draft", "elephant", "Write the design with all you know of the project: what, why, and what was turned down. For a screen, show a picture with a finished look on his layout: his sketch says where things go, never how they look.", "egm-draft"),
        ("review", "goldfish", "A fresh chat reads the draft and the files it names, never this chat. It writes what is missing, assumed or wrong. If the draft shows a picture, another one that has not seen his sketch says from the picture alone if it is a finished app or a wireframe, and what gives it away, in a line `Look: finished` or `Look: wireframe`.", "egm-review"),
        ("resolve", "elephant", "Answer every finding: the draft changes, or the reason it does not. `Look: wireframe` takes no reason: make a new picture, have a fresh chat judge it, and write its line here.", "egm-resolve"),
        ("approve", "him", "Show him the trade-offs in a few lines. Ask with a button, in these words: `Approve the design?` or `¿Apruebas el diseño?`. The evidence quotes his press or his typed yes: `His words: \"...\"`.", ""),
        ("drift", "goldfish", "Build it, then compare the code with the approved design. Write each difference and which side is right.", "egm-drift-report")])}


DESIGN = r"(?:the|this|that|el|este|ese) (?:design|dise[ñn]o|brief)"
YES = rf"(?:(?:yes|s[ií]|ok|okay),? )?(?:(?:i )?approved?|apruebo|aprobado)(?: (?:it|{DESIGN}))?[.!]?"  # the whole of his message
ASK = rf"¿?(?:do you |shall i )?(?:approve|apruebas|apruebo) {DESIGN}\b[^?]*\?"


def shown(root, name):
    return root / f"docs/plan/{name}.md"


def proof(root, name, n):
    return root / f"docs/plan/{name}/{n + 1}-{METHODS[name][1][n][0]}.md"


def looks(root, name, n):
    """A design that shows a picture is judged by how it looks too: "that's a sketch wireframe quality" (d5282935, 2026-12-24) passed a review of its controls and code."""
    read = lambda i: proof(root, name, i).read_text(errors="ignore") if proof(root, name, i).is_file() else ""
    if name != "egm" or n not in (1, 2) or not flow.PICTURE.search(read(0)):
        return True
    said = re.findall(r"^\W*Look:\W*(finished|wireframe)\b", read(1) + ("\n" + read(2) if n == 2 else ""), re.I | re.M)
    return bool(said) and (n == 1 or said[-1].lower() == "finished")


def closed(root, name, n, goliath):
    """This step has its evidence. His approval is his only when he typed it after the method started, and it says yes."""
    path = proof(root, name, n)
    text = path.read_text(errors="ignore").strip() if path.is_file() else ""
    if METHODS[name][1][n][0] == "page" and not any((root / p).is_file() for p in re.findall(r"[^\s`\"'()\[\]]+\.html\b", text)):  # a brief is a page that is there
        return False
    if METHODS[name][1][n][1] != "him":
        return looks(root, name, n) and len(text.split()) > 4 and not re.search(r"\b(?:TODO|TBD)\b|^\W*(?i:todo|tbd)\s*(?::|$)", text, re.M)  # a word is a promise of evidence
    since = re.search(r"^Started: (\S+)", shown(root, name).read_text(errors="ignore"), re.M)
    return any(flow.allowed(words, since[1] if since else "9", YES, ASK) for words in re.findall(r"His words:\s*[\"\u201c](.+?)[\"\u201d]\s*(?:\n|$)", text, re.S))


def page(name, now):
    source, steps = METHODS[name]
    todo = "\n".join(f"{n + 1}. **{step}** ({who}): {do} Evidence: `{proof(Path(), name, n)}`" for n, (step, who, do, _) in enumerate(steps))
    said = (f"The steps of {name.upper()} in the words of this kit: a starter, not the publisher's product. Source: {source}" if source else f"The steps of a {name}, as this kit does it.")
    return (f"# {name.upper()} starter\n\nGoliath: {now.goliath}\nCheck: `{now.check}`\nStarted: {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}\n\n"
            f"{said}\n\n{todo}\n\nIt ends when the check passes, not when the pages are written.\n")


def main(argv, cwd="."):
    def refuse(why):
        print("refused: " + why)
        return 2

    root = flow.campus(cwd)
    now, kit = flow.goal(root), shlex.quote(str(Path(flow.__file__).resolve()))
    if argv[:1] == ["start"] and len(argv) == 3 and argv[1] in METHODS:
        name, goliath = argv[1:]
        if now.state not in flow.OPEN:
            return refuse(f'a method ends on the check of a Goliath, and none is open. Name it first: python3 {kit} name "GOLIATH" "CHECK" "HIS WORDS"')
        if goliath.strip().lower() != now.goliath.lower():
            return refuse(f"the open Goliath is `{now.goliath}`")
        if shown(root, name).exists() or shown(root, name).with_suffix("").exists():
            return refuse(f"{shown(root, name)} is there already: go on with `next`, or move it and its folder away first")
        shown(root, name).parent.mkdir(parents=True, exist_ok=True)
        shown(root, name).write_text(page(name, now))
        print(f"{shown(root, name)}")
        return main(["next"], cwd)
    if argv != ["next"]:
        print(__doc__)
        return 2
    mine = [name for name in METHODS if root and shown(root, name).is_file() and f"\nGoliath: {now.goliath}\n" in shown(root, name).read_text(errors="ignore")] if now.goliath else []
    if not mine:
        return refuse("no method was started for the Goliath of this campus: start brief|bigbang|bmad|gsd|egm \"GOLIATH\"")
    name = max(mine, key=lambda m: shown(root, m).stat().st_mtime)
    for n, (step, who, do, skill) in enumerate(METHODS[name][1]):
        if not closed(root, name, n, now.goliath):
            print(f"{name} step {n + 1}, {step} ({who}): {do}\nEvidence: {proof(root, name, n).relative_to(root)}")
            if known := next((k for k in tools.skills() if skill and k.split(":")[1] == skill), ""):
                print(f"The publisher's own: python3 {shlex.quote(str(Path(tools.__file__).resolve()))} read {known}")
            return 0
    if now.state in flow.OPEN:
        print(f"{name}: every step has its evidence, and it is not finished: `{now.check}` has not passed. Make it pass, then: python3 {kit} check")
    else:
        print(f"{name} is done: {now.goliath}, its check passed. The grade is his.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
