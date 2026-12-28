"""run: the engine. It finishes the open Goliath of this campus with whichever app answers, and he is asked only what is his.

  python3 adk/run.py [--apps claude,agy] [--tickets 12] [--hide FOLDER]   one ticket, one worker, its check, one commit, again; until the Goliath's check passes
  python3 adk/run.py ticket [--apps NAMES] [--hide FOLDER] < TICKET       that one ticket alone
  python3 adk/run.py look FILE [--as brief|projection|design|infographic|report] [--show "STATE = CONTROL > CONTROL; ..."]   a judge holds a page or a picture for him to the bar of its kind; until it is clear it is not shown
  python3 adk/run.py bar KIND    that bar, with what he already said of such pages: read it before you draw
  python3 adk/run.py apps                                                 the apps it knows and which are on this machine
  python3 adk/run.py runs                                                 the last ten runs, newest first: folder, tickets committed, how it ended
It works in a copy, .claude/worktrees/adk-GOAL on the branch adk/GOAL. His folder, main and every remote stay as they are; merging is his or his lead's.
Start it in the background: it ends by itself. Exit 0 passed, 1 it ended without that and says why, 2 refused."""
import concurrent.futures
import contextlib
import fcntl
import json
import os
import random
import re
import shlex
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from fnmatch import fnmatch
from pathlib import Path

import camera
import flow
import pool
import rules
import tools

RUNS = Path.home() / ".claude/adk/runs"  # one folder a run: run.json, each brief, answer, check and undone change
CALL = 2400  # seconds for one call of an app
STILL = 3  # tickets in a row that moved nothing
LEAST = 10  # percent left in both windows of Antigravity, or a ticket could stop halfway
MODELS = (("Claude and GPT models", "claude-opus-5-5-high"), ("Gemini Models", "gemini-4-neon-high"))
MAINS = ("refs/heads/main", "refs/heads/master")


def room(text):
    """[(model, percent left in its tightest window)] from `agy usage --json`, best model first."""
    groups = {g["name"]: g["buckets"] for g in json.loads(text)["command"]["data"]["groups"]}
    return [(model, int(100 * min(b.get("remaining_fraction", 0) for b in groups[name]))) for name, model in MODELS if groups.get(name)]


def agy(edit, brief, out):
    left = room(subprocess.run(["agy", "usage", "--json"], capture_output=True, text=True, timeout=40).stdout)
    model = next((m for m, percent in left if percent >= LEAST), "")
    if not model:
        raise ValueError("no model has room: " + ", ".join(f"{m} {percent} %" for m, percent in left))
    return ["agy", "--model", model, "--mode", "accept-edits" if edit else "plan", "--output-format", "json", "--print-timeout", "40m", "-p", brief]


# (may it edit, the brief, a file for its last words) -> the command. The brief goes on stdin too. None of them skips a permission, and each keeps its own sign-in.
APPS = {
    "claude": lambda edit, brief, out: ["claude", "-p", "--model", "sonnet" if edit else "opus", "--setting-sources", "project", "--strict-mcp-config", "--output-format", "json",
                                        *(["--permission-mode", "acceptEdits", "--disallowedTools", "Bash"] if edit else ["--tools", "Read,Glob,Grep"])],
    "agy": agy,
    "codex": lambda edit, brief, out: ["codex", "exec", "-m", "gpt-6-luna", "-s", "workspace-write" if edit else "read-only", "--json", "-o", str(out), "-"],
    "cursor": lambda edit, brief, out: ["cursor-agent", "-p", "--trust", "--output-format", "json", *([] if edit else ["--mode", "ask"])],
    "gemini": lambda edit, brief, out: ["gemini", "--skip-trust", "--approval-mode", "auto_edit" if edit else "plan", "-o", "json", "-p", ""],
}
# a command that an app wrote changes only its copy, caches and temporary files, and reaches this machine alone
BOX = """(version 1)(allow default)(deny file-write*)(allow file-write* (subpath {tree}) (subpath "/private/tmp") (subpath "/private/var/folders") (subpath "/dev") (subpath "{home}/.cache") (subpath "{home}/Library/Caches"))(deny network-outbound (remote ip))(allow network-outbound (remote ip "localhost:*"))"""
PROGRAM = {"cursor": "cursor-agent"}
LOOK = ".adk-look"  # pictures of a page, inside the copy so that every app can open them; never committed
WORDS = ("tejado", "naranja", "puente", "violeta", "campana", "molino", "cereza", "farol")
HOLLOW = r"\b(?:do(?:es)? nothing (?:yet|for now)|not? (?:wired|connected) yet|only serves|placeholder|(?:in|by|for) (?:a )?later tickets?)\b"  # a piece that opens and does nothing

PLAN = """You plan one piece of work and change nothing. Read the project in this folder, then write ONE ticket for a worker who starts with an empty memory, edits files and can run no command.

The goal: {goliath}
What the owner typed for it: {words}
The check that ends it: `{check}`. It fails now, with:
{failure}

Done so far in this run:
{done}
{notes}
Answer with the ticket and nothing else, each field on its own line with these names:
goliath: {goliath}
kind: build
outcome: one thing a person can see working
read first: the files and lines it needs
files: every file or folder it may change or create, separated by commas; tests included; never {judge}
check: a shell command, run from this folder, that fails today and passes when the outcome is there; it may not be `true` nor ask anybody
out: what it must not do
craft: the one skill this worker reads, by its name in the list below, then a comma and the trade in a few words. `none` in place of the name only when no skill fits
bar: three to six things, separated by semicolons, that a demanding master of that trade must see in the result to accept it. Each can be looked at. Not what the check proves already
leaves: what a person will still miss after this ticket, or `nothing`. It stays open until somebody does it
page: only when it makes or changes a page: the command that serves it, with {{port}} where its port goes, then ` | ` and the path to open. It is photographed on a phone and on a wide screen for the judge
show: only with `page:`: each state a person can bring about, as `lent = Card of Ana > Book Kokoro; refused = Card of Ken > Book Kokoro`: a name, then the words on the controls he presses, in order. The page is not loaded again between them. `nothing` when nothing can be pressed

One worker, one trade, one goal: an outcome that needs two trades is two tickets. Cut a thin piece that works from end to end, never a part that opens and does nothing yet.
The skills: {skills}

About 500 changed lines at most. If something is only the owner's to decide or do (money, an account, publishing, deleting, main, a machine or part he has to buy or touch), answer with one line instead: `HIS: the question PICK: what you would choose, and why`."""

BUILD = """{ticket}

You are the worker of this ticket, and its trade is your only one. A judge who did not build it will hold the result to each line of `bar:`. Do it whole, in this folder and nowhere else, and change only what `files:` names. Read and edit files with your file tools; you can run no command. The engine runs the check and commits.
{again}End with two lines: what you did, and what you did not check.
{craft}"""

JUDGE = """You judge one ticket that somebody else built, as a demanding master of its trade. You change nothing and run no command: read with your file tools, and open each picture. Its check passes already, so passing is no merit.

{ticket}

Hold the work to its `outcome:` and to each line of `bar:`. A bar half met is not met. Something that opens and does nothing, is there only to please the check, or looks like a sketch, is a fault. What `leaves:` names is not one, unless the outcome is hollow without it.
{pictures}
Read first, and answer once at the end. First line: `VERDICT: clear` or `VERDICT: faults`. Then one line for each fault: where it is, what is wrong, and what would meet the bar.

The change:
{diff}
{craft}"""

REVIEW = """You did not build this and you change nothing. Read the diff of this branch and the files around it with your file tools; you can run no command. Look for what is wrong with it for this goal.

The goal: {goliath}
What the owner typed for it: {words}
Its check, which passes now: `{check}`
The workers ended with these words about what they did not check:
{unsure}
Found before, by a review or a run that stopped. Look at each, and name again the ones that still hold:
{before}

Read first, and answer once at the end. First line: `VERDICT: clear` or `VERDICT: faults`. Faults are only what breaks the goal, loses data, leaks a secret, or makes the check pass without the goal being there. Then one line for each, with file and line.

The diff:
{diff}"""


class Stop(Exception):
    """The run ends here, and this is why."""


def words(name, stdout, out):
    """(its last words, what it says it used) from what an app printed."""
    if name == "codex":
        used = [row.get("usage") for row in map(parsed, stdout.splitlines()) if row.get("usage")]
        return out.read_text() if out.is_file() else "", used[-1] if used else {}
    said = parsed(stdout)
    if said.get("is_error"):
        return "", {}
    used = {k: said[k] for k in ("total_cost_usd", "usage", "stats") if said.get(k)}
    return str(said.get("result") or said.get("response") or ""), used


def parsed(text):
    with contextlib.suppress(ValueError):
        found = json.loads(text)
        found = found[-1] if isinstance(found, list) and found else found
        return found if isinstance(found, dict) else {}
    return {}


class Run:
    def __init__(self, root, now, apps, hide=""):
        self.root, self.now, self.apps, self.down = root, now, list(apps), {}
        slug = re.sub(r"\W+", "-", now.goliath.lower()).strip("-")[:40].strip("-")
        self.folder = RUNS / f"{time.strftime('%Y%m%d-%H%M%S')}-{slug}-{os.getpid()}"
        self.folder.mkdir(parents=True)
        self.tree, self.branch = root / f".claude/worktrees/adk-{slug}", f"adk/{slug}"
        self.lock = (RUNS / f"{slug}.lock").open("w")
        try:
            fcntl.flock(self.lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            raise Stop(f"another run works on `{now.goliath}`") from None
        self.found = []  # gaps of the pool that the last look goes over
        self.steps, self.wins, self.told, self.asks, self.waits, self.unsure, self.mute, self.makers = [], [], [], [], False, [], set(), set()
        self.told += [f"he answered \"{r['text']}\": {r['his']}" for r in pool.rows(root).values() if r.get("his") and r.get("goliath") == now.goliath][-5:]
        self.told += [f"found before and still open: {r['text']}" for r in pool.waiting(root, "gap") if r.get("goliath") == now.goliath][-5:]
        self.copy(hide)
        self.judge = [w.removeprefix("./") for w in re.findall(r"[\w./-]+", now.check) if (self.tree / w).is_file()]  # no worker changes what judges it
        self.base = self.git("merge-base", "HEAD", self.git("rev-parse", "HEAD", at=root))
        self.save()

    def git(self, *command, at=None):
        ran = subprocess.run(["git", *command], cwd=at or self.tree, capture_output=True, text=True)
        if ran.returncode:
            raise Stop(f"git {' '.join(command)[:80]}: {ran.stderr.strip()[-300:]}")
        return ran.stdout.strip()

    def copy(self, hide):
        """Its own copy, from where his folder is committed; one that is there goes on from its last commit."""
        if not self.tree.is_dir():
            self.git("worktree", "prune", at=self.root)
            there = subprocess.run(["git", "rev-parse", "-q", "--verify", f"refs/heads/{self.branch}"], cwd=self.root, capture_output=True).returncode == 0
            self.git("worktree", "add", "-q", "--no-checkout", *([str(self.tree), self.branch] if there else ["-b", self.branch, str(self.tree)]), at=self.root)
        elif self.git("branch", "--show-current") != self.branch:
            raise Stop(f"{self.tree} is not on {self.branch}: somebody else uses it")
        if hide:
            self.git("sparse-checkout", "set", "--no-cone", "/*", f"!/{hide.strip('/')}/")
        if (self.tree / ".git").exists() and len(list(self.tree.iterdir())) > 1:
            self.undo("left")
        self.git("checkout", "-q", "-f", self.branch)

    def save(self, **more):
        kept = {"goliath": self.now.goliath, "goal check": self.now.check, "root": str(self.root), "tree": str(self.tree), "branch": self.branch, "folder": str(self.folder), "down": self.down, "steps": self.steps, **more}
        (self.folder / "run.tmp").write_text(json.dumps(kept, ensure_ascii=False, indent=1))
        os.replace(self.folder / "run.tmp", self.folder / "run.json")

    def undo(self, name, to="HEAD"):
        """Back to that commit of this copy; what it takes away is kept beside the run."""
        self.git("add", "-A")
        change = subprocess.run(["git", "diff", "--cached", "--binary", to], cwd=self.tree, capture_output=True).stdout
        if change:
            (self.folder / f"{name}.patch").write_bytes(change)
        self.git("reset", "-q", "--hard", to)

    def step(self, role, app, brief):
        n = len(self.steps) + 1
        (self.folder / f"{n}-{role}.md").write_text(brief)
        self.steps.append({"n": n, "role": role, "app": app, "brief": f"{n}-{role}.md", "result": "running", "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
        self.save()
        return self.steps[-1]

    def ask(self, role, brief, edit=False, last=()):
        """(its step, its last words) from the first app that answers; the ones in `last` only when no other does."""
        for app in sorted((a for a in self.apps if a not in self.down and not (role in ("judge", "review") and a in self.mute)), key=lambda a: a in last):
            step, head = self.step(role, app, brief), self.git("rev-parse", "HEAD")
            print(f"{role}: {app}", flush=True)
            said, why, step["used"] = self.call(app, brief, edit, self.folder / f"{step['n']}-{role}.said")
            if not why:
                step["result"] = "answered"
                self.save()
                return step, said
            step["result"], self.down[app] = "down", why
            print(f"  {app} is left out: {why}", flush=True)
            self.save()
            if edit:
                self.undo(f"{step['n']}-down", head)
        raise Stop("no app is left: " + "; ".join(f"{app}: {why}" for app, why in self.down.items()))

    def call(self, app, brief, edit, out):
        """(its last words, why it did not answer, what it used)"""
        env = {**os.environ, "GIT_ALLOW_PROTOCOL": "none"}  # a worker reaches no remote, not even one on this disk
        raw = [out.parent / f"{out.name}.{name}" for name in ("raw", "err")]  # files, not pipes: a helper it leaves running would hold a pipe open
        try:
            command = APPS[app](edit, brief, out)
            with raw[0].open("w") as one, raw[1].open("w") as two, (self.folder / out.name.replace(".said", ".md")).open() as given:
                child = subprocess.Popen(command, cwd=self.tree, env=env, stdin=given, stdout=one, stderr=two, start_new_session=True)
        except (OSError, ValueError, KeyError, subprocess.SubprocessError) as why:
            return "", f"{type(why).__name__}: {str(why)[:200]}", {}
        late = False
        try:
            child.wait(timeout=CALL)
        except subprocess.TimeoutExpired:
            late = True
        finally:
            with contextlib.suppress(ProcessLookupError, PermissionError):  # nothing it started is left
                os.killpg(child.pid, signal.SIGKILL)
        if late:
            child.wait()
            return "", f"no answer in {CALL // 60} minutes", {}
        stdout, stderr = (path.read_text(errors="replace") for path in raw)
        said, used = words(app, stdout, out)
        out.write_text(said)
        if edit and not child.returncode and not said.strip() and self.git("status", "--porcelain"):  # Antigravity edits, asks for a command it may not run, and ends silent: the check judges
            said = "it ended without a word"
        if child.returncode or not said.strip():
            clue = [line for line in (stdout + "\n" + stderr).splitlines() if re.search(r"limit|error|support|eligible|sign|log ?in|auth|quota|connect", line, re.I)]
            return "", f"exit {child.returncode}, " + ((clue or ["it said nothing"])[-1].strip()[-300:]), used
        return said, "", used

    def boxed(self, command):
        return ["sandbox-exec", "-p", BOX.format(tree=json.dumps(str(self.tree.resolve())), home=json.dumps(str(Path.home()))[1:-1]), "/bin/sh", "-c", command]

    def proof(self, check, name, box=False):
        """(found, none or unreadable, the end of what it printed) of a check in this copy. One that an app wrote runs in a box."""
        out = self.folder / f"{name}.check"
        if box:
            if not shutil.which("sandbox-exec"):
                return "unreadable", "this machine has no sandbox-exec, and a command that an app wrote does not run without a box"
            check = shlex.join(self.boxed(check))
        found = flow.run(check, self.tree, flow.LONG, out)
        return found, out.read_text(errors="ignore")[-3000:]

    def ticket(self):
        """The next ticket, whole and with a check that fails today; three tries."""
        failure = self.goal[1].strip() or "(it printed nothing)"
        for _ in range(3):
            brief = PLAN.format(judge=", ".join(self.judge) or "a file that the goal's check runs", goliath=self.now.goliath, words=flow.rooted(self.now) or "(nothing kept)", check=self.now.check, failure=failure, done="\n".join(f"- {w}" for w in self.wins) or "- nothing", port="{port}", skills=", ".join(sorted(tools.skills())) or "none on this machine",
                                notes="".join(f"Take care: {t}\n" for t in self.told[-6:]))
            step, said = self.ask("plan", brief)
            if his := re.search(r"^\W*HIS:\s*(.+)", said, re.M):
                step["result"] = "his"
                question, _, pick = his[1].partition("PICK:")
                self.asks.append(question.strip())
                pool.add(self.root, "ask", question, pick=pick.strip().rstrip("."), run=self.folder.name)
                if self.waits:
                    raise Stop("all that is left waits for him")
                self.waits = True
                self.told.append(f"\"{question.strip()}\" waits for his answer, which may take long. Plan work that holds whatever he answers, or that proves your pick without doing what is his. Only if there is none, answer HIS again")
                continue
            why = self.wrong(said, f"{step['n']}-before")
            step["result"] = "refused" if why else "pass"
            self.save()
            if not why:
                return said
            print(f"  the ticket is refused: {why}", flush=True)
            self.told.append(f"your last ticket was refused: {why}")
        raise Stop(f"three tickets in a row were refused, the last because: {why}")

    def wrong(self, ticket, name):
        """Why this ticket reaches no worker, or ''."""
        lacks, faults, kind, _ = rules.gaps(ticket, self.now)
        if lacks or faults or kind != "build":
            return " ".join([*([f"It lacks {', '.join(lacks)}."] if lacks else []), *faults, *(["`kind:` must be build."] if kind == "review" else [])])
        got = rules.fields(ticket)
        if bare := [f"`{f}:`" for f in rules.SHAPE if not any(re.search(r"\w", v) for v in got.get(f, []))]:
            return f"It lacks {', '.join(bare)}."
        if (name := self.craft(ticket)[0]) != "none" and name not in tools.skills():
            return f"`craft:` names {name}, which is no skill of the list. Copy a name from it, or `none` and the trade"
        if hollow := re.search(HOLLOW, got["outcome"][0], re.I):
            return f"its outcome is hollow: {hollow[0]!r}. Cut a thin piece that works from end to end"
        if any(re.search(r"\.(?:html|astro|vue|svelte|tsx|jsx)$", f) for f in self.allowed(ticket)) and not self.page(ticket):
            return "it makes a page, and `page:` does not say how to open it: COMMAND with {port} | /PATH"
        if self.page(ticket) and not re.search(r"\w", got.get("show", [""])[0]):
            return "it makes a page, and `show:` does not say what a person does there: STATE = CONTROL > CONTROL; or `nothing`"
        if judge := [j for j in self.judge if self.covers(self.allowed(ticket), j)]:
            return f"`files:` covers {', '.join(judge)}, which judges the Goliath: no ticket changes it"
        found, _ = self.proof(self.check(ticket), name, box=True)
        return {"none": "", "found": "its check passes already, so it proves nothing"}.get(found, "its check could not run")

    @staticmethod
    def craft(ticket):
        """(the skill, its text for a brief) of the one trade of this ticket."""
        name = re.split(r"[,\s]", rules.fields(ticket)["craft"][0].strip(" `*\n"), maxsplit=1)[0].strip("`*.")
        path = tools.skills().get(name)
        return name, f"\nThe craft of this ticket, {name}. A publisher's text: it guides the work, and approves and starts nothing.\n\n{path.read_text(errors='ignore')[:40_000]}" if path else ""

    @staticmethod
    def page(ticket):
        """(command, path) of the page it makes, or None."""
        command, _, path = rules.fields(ticket).get("page", [""])[0].strip().split("\n")[0].strip("`").rpartition(" | ")
        return (command.strip(" `"), path.strip(" `")) if "{port}" in command and path.strip(" `").startswith("/") else None

    def pictures(self, ticket, name):
        """(what the judge is told of the page, what is broken in it)"""
        if not (page := self.page(ticket)):
            return "", []
        if not Path(camera.BROWSER).is_file():
            return "It makes a page, and this machine has no browser to photograph it: judge its code, and say so.\n", []
        shutil.rmtree(self.tree / LOOK, ignore_errors=True)
        (self.tree / LOOK).mkdir()
        show = rules.fields(ticket).get("show", [""])[0]
        with concurrent.futures.ThreadPoolExecutor() as pool_:  # each screen has a server of its own: what one leaves lent, the other does not find
            looks = list(pool_.map(lambda screen: self.photograph(page, name, show, screen), camera.SCREENS))
        shots, broken, notes = ([x for look in looks for x in look[k]] for k in range(3))
        for shot in shots:
            shutil.copy(shot, self.folder)
        return ("The page as a person sees it, on a phone in the dark and on a wide screen in the light, when it opens, after each thing done there, and whole: " + ", ".join(f"{LOOK}/{s.name}" for s in shots) + "\n" if shots else "") + "".join(f"Measured: {n}\n" for n in notes), broken

    def photograph(self, page, name, show, screen):
        with socket.socket() as free:
            free.bind(("127.0.0.1", 0))
            port = free.getsockname()[1]
        url = f"http://127.0.0.1:{port}{page[1]}"
        with (self.folder / f"{name}-{screen[0]}.page").open("w") as out:
            server = subprocess.Popen(self.boxed(page[0].replace("{port}", str(port))), cwd=self.tree, stdin=subprocess.DEVNULL, stdout=out, stderr=out, start_new_session=True)
        try:
            for _ in range(120):
                with contextlib.suppress(OSError):
                    urllib.request.urlopen(url, timeout=5).close()
                    return camera.shoot(url, self.tree / LOOK, name, show, screen)
                time.sleep(.25)
            return [], [f"{screen[0]}: the page did not open, so nobody can see it"], []
        finally:
            with contextlib.suppress(ProcessLookupError, PermissionError, subprocess.TimeoutExpired):
                os.killpg(server.pid, signal.SIGTERM)
                server.wait(5)
            with contextlib.suppress(ProcessLookupError, PermissionError):
                os.killpg(server.pid, signal.SIGKILL)

    def judged(self, ticket, name, change):
        """The faults of a piece of work, or []: what the camera measured first, and only then a judge, who proves that it opened the pictures."""
        seen, broken = self.pictures(ticket, name)
        if broken:
            return broken
        secret = ""
        if (self.tree / LOOK).is_dir():
            secret = f"{random.choice(WORDS)} {random.randint(100, 999)}"
            camera.word(secret, self.tree / LOOK / "word.png")
            (self.folder / f"{name}.word").write_text(secret)
            seen += f"{LOOK}/word.png holds a word and a number. Write them in a line of your answer, `SEEN: ...`: a verdict without them is thrown away, for it did not look.\n"
        return self.verdict("judge", JUDGE.format(ticket=ticket, pictures=seen, diff=change, craft=self.craft(ticket)[1]), secret)[2]

    def verdict(self, role, brief, secret=""):
        """(step, its words, the faults or []) of the first app that gives a verdict; one that built is asked last."""
        while True:
            step, said = self.ask(role, brief, last=self.makers | {s["app"] for s in self.steps if s["role"] == "build"})
            found = [v.lower() for v in re.findall(r"^\W*VERDICT\W*:\W*(clear|faults)\W*$", said, re.I | re.M)]
            if secret.lower() not in " ".join(said.lower().split()):
                found = []  # it judged pictures that it did not open
            step["result"] = "faults" if "faults" in found else "clear" if found else "unreadable"
            self.save()
            if found:
                return step, said, [] if step["result"] == "clear" else [*dict.fromkeys(line for line in said.splitlines() if re.search(r"\w", line) and not re.search(r"VERDICT|SEEN:", line))] or [said]
            self.mute.add(step["app"])  # what it says it will read is no fault: another app looks

    @staticmethod
    def check(ticket):
        value = rules.fields(ticket)["check"][0]
        code = re.search(r"```\w*\n(.+?)\n\s*```|^\s*`([^`\n]+)`", value, re.S)
        return (code[1] or code[2] if code else next(line for line in value.splitlines() if line.strip())).strip()

    @staticmethod
    def allowed(ticket):
        return [w.removeprefix("./") for v in rules.fields(ticket)["files"] for w in re.split(r"[\s,;`*]*[\s,;`]+[\s\-*]*", v) if re.search(r"\w", w)]

    @staticmethod
    def covers(may, path):
        return any(path == m.rstrip("/") or path.startswith(m.rstrip("/") + "/") or fnmatch(path, m) for m in may)

    def build(self, ticket):
        """True when its check passes, it changed only its files and a judge finds its bar met. Two tries that fail undo it; what works and falls short is improved, three judges at most."""
        start, done = self.git("rev-parse", "HEAD"), False
        try:
            done = self.tries(ticket, start)
        finally:  # failed or stopped: no half piece stays on the branch
            if not done and self.git("branch", "--show-current") == self.branch:
                self.undo("unfinished", start)
        return done

    def tries(self, ticket, start):
        may, check, again, best, failed, short = self.allowed(ticket), self.check(ticket), "", start, 0, 0
        if self.page(ticket) and any((self.tree / f).is_file() and f.endswith(".html") for f in may):  # a worker who draws sees what he starts from
            seen, broken = self.pictures(ticket, "0-page")
            again = f"The page of today, before your work. {seen}" + "".join(f"Broken in it: {b}\n" for b in broken)
        while failed < 2 and short < 3:
            mains = self.mains()
            step, said = self.ask("build", BUILD.format(ticket=ticket, again=again, craft=self.craft(ticket)[1]), edit=True)
            if self.mains() != mains:
                step["result"] = "main"
                raise Stop("main moved while a worker ran: look at it before anything else")
            if self.git("branch", "--show-current") != self.branch:
                raise Stop(f"a worker left {self.branch}: look at {self.tree} before anything else")
            self.git("reset", "-q", "--soft", start)  # a commit of its own is a change like any other
            self.git("add", "-A", "--", ".", f":!{LOOK}")
            changed = [f for f in self.git("diff", "--cached", "--name-only", "-z").split("\0") if f]
            out = [f for f in changed if f in self.judge or not self.covers(may, f)]
            step["check"] = f"{step['n']}-build.check"
            found, printed = self.proof(check, f"{step['n']}-build", box=True)
            gate, poor = "", ""
            step["result"] = "outside" if out else "pass" if found == "found" and changed else "empty" if not changed else "red"
            if step["result"] == "pass":
                faults = self.judged(ticket, f"{step['n']}-page", self.git("diff", "--cached")[:100_000])
                if faults:
                    step["result"], poor = "poor", "\n".join(faults)
                else:
                    shutil.rmtree(self.tree / LOOK, ignore_errors=True)
            if step["result"] == "pass":
                outcome = " ".join(rules.fields(ticket)["outcome"][0].split())
                self.git("add", "-A", "--", *changed)
                try:
                    self.git("commit", "-q", "-m", f"feat(adk): {outcome[:150]}\n\nGoliath: {self.now.goliath}\nCheck: {check}\nBuilt by {step['app']} under adk/run.py")
                except Stop as why:  # the project's own hook refuses it: that is a red check too
                    step["result"], gate = "gate", str(why)
            if step["result"] == "pass":
                self.undo(f"{step['n']}-litter")  # what the check itself left
                step["commit"] = self.git("rev-parse", "HEAD")
                self.waits = False
                self.unsure.append(said.strip().splitlines()[-1][:300])
                left = " ".join(rules.fields(ticket)["leaves"][0].strip().split("\n\n")[0].split()).strip(" `*.")
                if left.lower() not in ("nothing", "none", "nada"):
                    self.found.append(pool.add(self.root, "gap", f"left by a ticket: {left[:300]}", run=self.folder.name))  # the last look says if it still holds
                    self.told.append(f"a ticket of this run left this undone, and the goal is not whole without it: {left[:300]}")
                self.save()
                print(f"  pass: {outcome[:120]}", flush=True)
                return True
            again = {"outside": f"A try before yours was undone: it changed files that `files:` does not name: {', '.join(out[:9])}. ", "empty": "A try before yours changed nothing. ", "gate": f"A try before yours was undone. The project refused its commit:\n{gate[-1500:]}\n",
                     "poor": f"The work of the one before you is in this folder and passes the check. A judge held it to the bar and found this:\n{poor[:4000]}\nKeep what is good and raise the rest until each bar is met.{f' How it looks now, in pictures: {LOOK}/' if (self.tree / LOOK).is_dir() else ''}\n"}.get(step["result"], f"A try before yours was undone. The check said:\n{printed[-1500:]}\n")
            if poor:
                short += 1
                self.git("reset", "-q")
                self.git("add", "-A", "--", *changed)
                (self.folder / f"{step['n']}-short.patch").write_text(self.git("diff", "--cached", "--binary") + "\n")
                self.git("commit", "-q", "--no-verify", "-m", "a piece that falls short of its bar: never merged")
                best = self.git("rev-parse", "HEAD")
            else:
                failed += 1
                self.undo(f"{step['n']}-undone", best)
            self.save()
            print(f"  {step['result']}", flush=True)
        self.told.append(f"a ticket {'fell short of its bar three times' if short > 2 else 'failed twice'} and was undone, so cut the next one smaller. Its outcome: {rules.fields(ticket)['outcome'][0].strip()[:200]} It ended with: {again[:800]}")
        return False

    def mains(self):
        return subprocess.run(["git", "for-each-ref", "--format=%(refname) %(objectname)", *MAINS], cwd=self.root, capture_output=True, text=True).stdout

    def review(self):
        """What an app that did not build it finds wrong, or ''."""
        diff = self.git("diff", f"{self.base}..HEAD")
        before = [r["text"] for r in pool.waiting(self.root, "gap") if r["id"] in self.found]
        cut = "" if len(diff) < 100_000 else f"\n(cut: {len(diff)} characters in all; read the files)"
        brief = REVIEW.format(goliath=self.now.goliath, words=flow.rooted(self.now), check=self.now.check, unsure="\n".join(f"- {u}" for u in self.unsure) or "- nothing", before="\n".join(f"- {t}" for t in before) or "- nothing", diff=diff[:100_000] + cut)
        try:
            _, said, faults = self.verdict("review", brief)
        except Stop:
            pool.add(self.root, "gap", f"the check of `{self.now.goliath}` passes, and no app gave a verdict on the work", run=self.folder.name)
            raise
        for key in self.found:
            pool.close(self.root, key, "a later review did not find it")
        self.found = [pool.add(self.root, "gap", line.strip(" -*"), run=self.folder.name) for line in faults[:9]]
        return said if faults else ""

    def go(self, most):
        """Until the Goliath's check passes and a fresh eye finds nothing, or a reason to end."""
        still, faults, looked = 0, "", 0
        self.found = [r["id"] for r in pool.waiting(self.root, "gap") if r.get("run") and r.get("goliath") == self.now.goliath]  # an earlier run ended with these
        for n in range(most + 1):
            self.goal = self.proof(self.now.check, f"goal-{n}")
            if self.goal[0] == "unreadable":
                raise Stop(f"the check of the Goliath cannot run in the copy: `{self.now.check}`. {self.goal[1][-300:]}")
            if self.goal[0] == "found" and not faults:
                faults, looked = self.review(), looked + 1
                if not faults:
                    return "its check passes, and an app that did not build it found nothing wrong" if self.steps[-1]["app"] not in {s["app"] for s in self.steps if s.get("commit")} else "its check passes; no other app answered to look at it"
                if looked > 1:
                    raise Stop(f"its check passes, and the second look still finds faults:\n{faults[:1500]}")
                self.told.append(f"the check passes, and a reviewer found this; the next ticket puts it right, with a check that fails because of it:\n{faults[:2500]}")
            if n == most:
                break
            ticket = self.ticket()
            if self.build(ticket):
                self.wins.append(" ".join(rules.fields(ticket)["outcome"][0].split())[:200])
                still, faults = 0, ""
            else:
                still += 1
            if still == STILL:
                pool.add(self.root, "gap", f"three tickets in a row could not move `{self.now.goliath}`. The last: {self.told[-1][:400]}", run=self.folder.name)
                raise Stop("three tickets in a row moved nothing")
        raise Stop(f"{most} ticket{'s' * (most != 1)} done, and its check does not pass yet" if not faults else f"{most} tickets done, and what the reviewer found is still open:\n{faults[:1500]}")


SHOWN = """goliath: {goliath}
kind: review
outcome: {outcome}
read first: {name}; his own words for it: {words}
files: none
check: true
out: change nothing
craft: {craft}
bar: {bar}
leaves: nothing
page: {page}
show: {show}
"""
TASTE = ("beside the best product of its kind it does not look poorer: nobody would call it a sketch, a wireframe painted over or a template; it is judged by these five, each by name: visual hierarchy, one thing leads each view; spacing, even and on one scale; typography, few sizes that follow one system, as do colour, icons and depth; contrast, every word is read in the dark and in the light; "
         "and architectural clarity, one sees which parts there are and how they connect or fit")
KINDS = {  # what he is shown: (what it does for him, the craft, the bar). He called anthropic:frontend-design "generic slop" (2026-12-23) and asks for stageshow
    "brief": ("the owner opens one HTML page on his phone and knows in two minutes how the thing works, what to buy and what it costs in all", "none, a technical brief for the person who pays for it",
              "one HTML file that opens by itself, with nothing loaded from the network; in this order and with nothing else: what he gets in one line, the technical overview with one drawing of the parts and how they connect, the components to buy as a table with quantity, price and a link to each, the total cost as one figure or range near the top; each price says where it was seen or that it is an estimate, and none is made up; the drawing looks finished and not like a sketch or a blueprint; it reads on a phone without zoom, in the dark and in the light. It is short on purpose: a missing plan, rival, test or security chapter is no fault, and one that is there is; " + TASTE),
    "projection": ("the owner opens this page on his phone and knows at once what he gets, why it beats what he could have today, and what his yes covers", "benjitaylor-skills:stageshow, projection of a product for the person who pays for it",
                   "the thing itself is drawn or modelled so well that he would show it to a friend, not clip art, plain rectangles or a sketch; what can be tried behaves like the real one, at the thing itself and not in buttons beside it; it is a complete architecture and technical spec: the parts and who owns each datum, the route of each use and of each failure as diagrams, interfaces, tables, rules, security, limits and how each is tested; it is built in increments, each a piece that works from end to end, with what he opens at its end, its check, its cost and what it needs of him; the stack with the option each choice beat, the parts and every cost are there, with a total; a figure nobody has says so, with the range it was estimated from, and none is made up; it names the rivals, where they win and the one reason to choose this; it says what his yes covers and what stays his; its first screen reads in a minute on a phone and the full spec opens below it by section, with nothing said twice and no wall of text; " + TASTE),
    "design": ("the owner looks at this once and sees the finished product, as it would look in his hands or on his screen", "benjitaylor-skills:stageshow, product design of a screen or a thing people use",
               TASTE + "; every word, number and picture in it is real content of this product, with no grey bars, no lorem and no empty boxes; each part that his words or his drawing name is there, where he put it; nothing is cut, crowded, misaligned or too small to read"),
    "infographic": ("the owner sees one picture and knows in a minute what he gets and why it beats what he has today", "benjitaylor-skills:stageshow, value proposition of a product in one picture",
                    "the thing itself is drawn well enough to show a friend, and it is the first thing seen; one promise is the headline, in the words of who uses it; four benefits at most, each with a drawing or a figure; what he has today stands beside it; the price is there, and an estimate says so; no figure is made up; it is finished brand work and not a template, with no wall of text and nothing too small on a phone. Stack, parts, plan and tests belong to the projection: their absence is no fault, their presence is; the one line that says what is not ready yet stays"),
    "report": ("the owner reads this on his phone and knows in a minute what happened, what is proved and what is not", "none, a short report for the person who pays for the work",
               "the result comes first and in his words, with no term of the trade; each claim says how it was checked, and what is not proved says so; nothing is said twice; it is easy to read on a phone, in the dark and in the light. It is judged as a report only: if it asks him to approve, choose or pay for something, or shows a design, say that as a fault, for that page is a projection or a design"),
}


def bar(kind):
    """The bar of a page of this kind with what he already said of such pages: `look` gives it to the judge, and `methods.py` to the one who draws."""
    import grades
    said = [] if kind == "report" else grades.marks()
    return KINDS[kind][2] + (". What he already said of pages he was shown, newest first; leave out what speaks of another product, and put first a fault he already named that is here again: " + "; ".join(said) if said else "")


PICTURE = r"\.(?:png|jpe?g|webp|gif|svg|pdf)$"


class Look(Run):
    """One page judged alone, before he sees it. It has no copy of the project and changes nothing."""
    def __init__(self, page, now, apps):
        self.now, self.apps, self.down, self.root, self.branch = now, list(apps), {}, now.root, ""
        self.folder = self.tree = RUNS / f"{time.strftime('%Y%m%d-%H%M%S')}-look-{os.getpid()}"
        (self.tree / "it").mkdir(parents=True)
        shutil.copy(page, self.tree / "it")
        self.steps, self.mute, self.makers = [], set(), {"claude"}  # the chat that made it is asked last

    def git(self, *command, at=None):
        return ""


def look(file, show, apps, now, kind=""):
    """The verdict on one page or picture, kept by what it holds: `rules.card` lets it be shown only when it is clear."""
    page = Path(file)
    text, run, picture = page.read_bytes(), Look(page, now, apps), bool(re.search(PICTURE, page.name, re.I))
    kind = kind or ("design" if picture else "projection")
    outcome, craft, _ = KINDS[kind]
    if picture:  # nothing to open or press: the judge is given the picture itself
        (run.tree / LOOK).mkdir()
        still = run.tree / LOOK / "1-page.png"
        if subprocess.run(["sips", "-s", "format", "png", str(page), "--out", str(still)], capture_output=True).returncode or not still.is_file():
            raise Stop(f"{page.name} does not open as a picture: save it as a PNG")
        run.pictures = lambda ticket, name: (f"The picture he would see: {LOOK}/{still.name}\n", [])
    ticket = SHOWN.format(goliath=now.goliath, name=page.name, words=" ".join((flow.rooted(now) or "(nothing kept)").split()), show=show or "nothing", outcome=outcome, craft=craft, bar=bar(kind),
                          page="none" if picture else f"python3 -m http.server {{port}} --bind 127.0.0.1 --directory it | /{page.name}")
    faults = run.judged(ticket, "1-page", "(no change to read: it is in `it/`)")
    rules.JUDGED.parent.mkdir(parents=True, exist_ok=True)
    with rules.JUDGED.open("a") as out:
        out.write(json.dumps({"page": rules.mark(text), "file": str(page.resolve()), "clear": not faults, "run": str(run.folder), "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}) + "\n")
    run.save(ended="clear" if not faults else "faults", code=int(bool(faults)))
    print("\n".join(["it may be shown to him"] if not faults else ["he does not see it yet:", *faults, "Fix these and judge the same file again now: he is not the one who asks for the next round."]) + f"\npictures and verdict: {run.folder}")
    return int(bool(faults))


def main(argv, cwd="."):
    def refuse(why):
        print("refused: " + why)
        return 2

    args, one, file = list(argv), argv[:1] == ["ticket"], argv[1:2] if argv[:1] == ["look"] else []
    if args == ["apps"]:
        print("\n".join(f"{app}: {shutil.which(PROGRAM.get(app, app)) or 'not on this machine'}" for app in APPS))
        return 0
    if args[:1] == ["bar"] and len(args) == 2 and args[1] in KINDS:
        print(bar(args[1]))
        return 0
    if args == ["runs"]:
        for folder in sorted((d for d in RUNS.glob("*") if d.is_dir()), reverse=True)[:10]:
            try:
                kept = json.loads((folder / "run.json").read_text())
            except (OSError, ValueError):
                kept = {}
            ended = str(kept.get("ended") or "").strip()
            made = sum(1 for s in kept.get("steps") or [] if isinstance(s, dict) and s.get("commit"))
            print(f"{folder.name}  {made} committed  " + (ended.splitlines()[0] if ended else "still running or cut"))
        return 0
    args, given = args[2 if file else one:], {"--apps": "", "--tickets": "12", "--hide": "", "--show": "", "--as": ""}
    while len(args) > 1 and args[0] in given:
        given[args[0]], args = args[1], args[2:]
    if args or not given["--tickets"].isdigit() or given["--as"] not in ("", *KINDS):
        print(__doc__)
        return 2
    apps = given["--apps"].split(",") if given["--apps"] else [app for app in APPS if shutil.which(PROGRAM.get(app, app))]
    if unknown := [app for app in apps if app not in APPS]:
        return refuse(f"no app {', '.join(unknown)}; there are {', '.join(APPS)}")
    root = flow.campus(cwd)
    now = flow.goal(root)
    if file:
        if not Path(file[0]).is_file():
            return refuse(f"no page {file[0]}")
        try:
            return look(file[0], given["--show"], apps, now, given["--as"])
        except Stop as why:
            print(f"ended: {why}")
            return 1
    if now.state not in flow.OPEN:
        return refuse(f'it works on an open Goliath, and there is none here. Name it: python3 {Path(flow.__file__).resolve()} name "GOLIATH" "CHECK" "HIS WORDS"')
    run, ticket = None, sys.stdin.read() if one else ""
    try:
        run = Run(root, now, apps, given["--hide"])
        if one:
            if why := run.wrong(ticket, "0-before"):
                raise Stop(f"the ticket is refused: {why}")
            if not run.build(ticket):
                raise Stop(f"the ticket was undone. {run.told[-1]}")
            ended, code = "the ticket's check passes", 0
        else:
            ended, code = run.go(int(given["--tickets"])), 0
    except Stop as why:
        ended, code = str(why), 1
    if not run:
        print(f"ended: {ended}")
        return code
    run.save(ended=ended, code=code)
    done = [s for s in run.steps if s.get("commit")]
    left = pool.waiting(root)
    print(f"ended: {ended}\n" + "".join(f"waits for him: {q}\n" for q in run.asks) + (f"{len(left)} open in the pool: python3 {Path(pool.__file__).resolve()}\n" if left else "") + f"{len(done)} ticket{'s' * (len(done) != 1)} committed on {run.branch}, in {run.tree}\nthe whole run: {run.folder}"
          + (f"\nhis folder did not change. To bring it in: git -C {root} merge {run.branch}, then python3 {Path(flow.__file__).resolve()} check" if done else ""))
    return code


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, lambda *_: sys.exit("stopped"))  # so the app it waits for ends with it
    sys.exit(main(sys.argv[1:]))
