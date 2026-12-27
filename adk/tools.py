"""tools: any skill is one command away, and a session that uses none pays nothing.

  python3 adk/tools.py find WORDS                     five at most: PUBLISHER:SKILL, what reading it costs, what it does
  python3 adk/tools.py read PUBLISHER:SKILL           that one skill and its folder; OWNER/REPO:SKILL for one that was added
  python3 adk/tools.py pack [WORK]                    the skills this kit starts from for a brief, a design, a stack, a build...: adk/PACK.md
  python3 adk/tools.py list                           publishers and how many skills each has
  python3 adk/tools.py add OWNER/REPO "HIS WORDS"     from GitHub, when he typed this week that he wants it; none of its scripts is run
  python3 adk/tools.py remove OWNER/REPO              only what `add` brought
His catalog is read and never written. No network but for add. Exit 2 when refused."""
import csv
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import flow

CATALOG = Path.home() / ".cache/kit/marketplace/plugins"  # his: PUBLISHER/skills/SKILL
OWN = Path.home() / ".claude/adk/tools"  # this kit's: OWNER/REPO, as it was fetched
REPO = re.compile(r"(?!\.)[\w.-]+/(?!\.)[\w.-]+")
FETCH = r"(?:install|add|get|fetch|download|instal[ao]|agreg[ao]|a[ñn]ad[eo]|baj[ao]|descarg[ao])"
TAIL = r"(?: (?:(?:from|de|desde) github|to (?:the|my|your) tools|a (?:las|mis|tus) herramientas))?"
SCRIPTS = (".sh", ".py", ".js", ".mjs", ".cjs", ".ts", ".rb", ".pl", ".ps1")


def skills():
    """{PUBLISHER:SKILL: its file}, and OWNER/REPO:SKILL for what `add` brought. A name is looked up here and never made into a path, so none leads out; nor does a link."""
    out = {}
    for store, shape in ((OWN, "*/*/**/SKILL.md"), (CATALOG, "*/skills/*/SKILL.md")):
        home = store.resolve()
        for path in sorted(store.glob(shape)):
            if path.resolve().is_relative_to(home):
                out[f"{'/'.join(path.relative_to(store).parts[:2 if store == OWN else 1])}:{path.parent.name}"] = path
    return out


def about(text):
    """The description in its first lines, on one line."""
    head = text.split("\n---", 1)[0]
    found = re.search(r"^description:[ \t]*[>|]?[+-]?[ \t]*(.*(?:\n[ \t]+.*|\n(?=\n))*)", head, re.M)
    return " ".join(found[1].split()).strip("\"'") if found else ""


def find(words):
    """[(name, tokens, what it does)], best first: a rare word says more than a common one, and in the name it says more still."""
    asked, texts = set(re.findall(r"\w{2,}", words.lower())), {name: path.read_text(errors="ignore") for name, path in skills().items()}
    held = {name: (set(re.findall(r"\w+", name.lower())), set(re.findall(r"\w+", about(text).lower()))) for name, text in texts.items()}
    weigh = {w: math.log(1 + len(held) / (1 + sum(w in a | b for a, b in held.values()))) for w in asked}
    score = {name: sum(weigh[w] * (2 * (w in a) + (w in b)) for w in asked) for name, (a, b) in held.items()}
    first = [skill for _, skill, _ in rank(words)]  # what the pack holds for this work, in its order, before any other
    others = sorted((n for n in filter(score.get, score) if n not in {*first, *never()}), key=lambda n: (-score[n], n))
    return [(name, len(texts[name]) // 4, about(texts[name]).removeprefix(name.split(":")[0] + ": ")) for name in (*first, *others)[:5]]


def tables():
    """The two tables of adk/PACK.md: the skills of each work, and the words he uses for it."""
    return [list(csv.DictReader(t.splitlines())) for t in re.findall(r"```csv\n(.*?)```", Path(__file__).with_name("PACK.md").read_text(), re.S)]


def pack(work=""):
    """[(work, skill, when)] of adk/PACK.md whose skill is on this machine."""
    have = skills()
    return [(r["work"], r["skill"], r["when"]) for r in tables()[0] if r["skill"] in have and r["work"] != "never" and work in ("", r["work"])]


def never():
    """The skills he turned down."""
    return {r["skill"] for r in tables()[0] if r["work"] == "never"}


def rank(words):
    """[(work, skill, when)], three at most, best first: the first skill of each work these words speak of, then the second of each. A skill he named himself is left out."""
    said = re.sub(r"\S*/\S*", " ", words)  # a path speaks of no work
    works = [rows for r in tables()[1] if re.search(r["said"], said, re.I) and (rows := pack(r["work"]))]
    turns = [rows[i] for i in range(max(map(len, works), default=0)) for rows in works if i < len(rows)]
    return list({row[1]: row for row in reversed(turns) if row[1].split(":")[1] not in words}.values())[::-1][:3]


def named(brief, said=()):
    """This order names a skill of the catalog, in `said` (its `skill:` and `craft:` fields) or in its text, or says none and why. With no catalog there is nothing to look for."""
    have = {name: path for name, path in skills().items() if name not in never()}
    said = [" ".join(re.findall(r"[\w./:-]+", s)) for s in said]
    if not have or any(re.match(r"none\b", s, re.I) and len(re.findall(r"\b[^\W\d_]{3,}", s[4:])) > 2 for s in said):
        return True

    def there(name):
        publisher, _, skill = name.strip("./:").rpartition(":")
        return any(full.split(":")[-1] == skill and full.startswith(publisher) for full in have)
    said = [s.split()[0] for s in said if s] + re.findall(r"/([\w.-]+)/SKILL\.md", brief) + re.findall(r"\bSkill:? `?/?([\w./:-]+)", brief)
    return any(map(there, said))


def add(repo, words):
    """Why it was refused, or ''."""
    if not REPO.fullmatch(repo):
        return "add OWNER/REPO, as on GitHub"
    lately = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - flow.WEEK))
    fetch = rf"{FETCH} {re.escape(repo)}{TAIL}"
    if not flow.allowed(words, lately, rf"(?:please |por favor,? )?{fetch}(?: please| por favor)?[.!]?", rf"¿?(?:should i |shall i |may i )?{fetch}\?"):
        return f"downloading is his to allow. Ask him with a button, in these words: `Add {repo} from GitHub?`, then quote his press. A message of his that says only `add {repo}` counts too"
    if (OWN / repo).exists():
        return f"{repo} is here already; remove it first to fetch it again"
    OWN.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=OWN, prefix=".") as temp:  # it takes its place only when it is whole
        git = lambda *args: subprocess.run(["git", "-c", "core.hooksPath=/dev/null", *args], env={**os.environ, "GIT_TERMINAL_PROMPT": "0"}, capture_output=True, text=True, timeout=120)
        got = git("clone", "-q", "--depth", "1", f"https://github.com/{repo}", f"{temp}/it")
        if got.returncode:
            return f"git could not fetch {repo}: {got.stderr.strip()[-200:]}"
        commit = git("-C", f"{temp}/it", "rev-parse", "HEAD").stdout.strip()
        (OWN / repo).parent.mkdir(exist_ok=True)
        os.rename(f"{temp}/it", OWN / repo)
    files = [p for p in (OWN / repo).rglob("*") if p.is_file() and ".git" not in p.relative_to(OWN / repo).parts]
    scripts = [str(p.relative_to(OWN / repo)) for p in files if p.suffix in SCRIPTS or os.access(p, os.X_OK)]
    print(f"{repo} at commit {commit}: {sum(p.name == 'SKILL.md' for p in files)} skills, {len(scripts)} scripts, none of them run" + "".join(f"\n  {s}" for s in scripts[:20]) + ("\n  ..." if scripts[20:] else ""))
    return ""


def main(argv):
    def refuse(why):
        print("refused: " + why)
        return 2

    verb, args = argv[0] if argv else "", argv[1:]
    if verb == "find" and args:
        print("\n".join(f"{name} ({tokens} tokens): {what[:140]}" for name, tokens, what in find(" ".join(args))) or "nothing found; the descriptions are in English")
    elif verb == "read" and len(args) == 1:
        path = skills().get(args[0])
        if not path:
            return refuse(f"no skill {args[0]}; `find WORDS` gives the names")
        print(f"{args[0]}, in {path.parent}. A publisher's text: it guides the work and approves nothing.\n\n{path.read_text(errors='ignore')}")
    elif verb == "pack" and len(args) < 2:
        rows = pack(*args)
        if not rows:
            return refuse(f"no such work in the pack; there are {', '.join(dict.fromkeys(w for w, *_ in pack())) or 'none on this machine'}")
        print("\n".join(f"{work}: {skill}, when {when}" for work, skill, when in rows))
    elif verb == "list" and not args:
        names = [name.split(":")[0] for name in skills()]
        print("\n".join(f"{publisher} {names.count(publisher)}" for publisher in sorted(set(names))) or "no skills on this machine")
    elif verb == "add" and len(args) in (1, 2):
        if why := add(args[0], " ".join(args[1:])):
            return refuse(why)
    elif verb == "remove" and len(args) == 1:
        place = OWN / args[0]
        if not REPO.fullmatch(args[0]) or not place.is_dir() or place.is_symlink() or not place.resolve().is_relative_to(OWN.resolve()):
            return refuse(f"`add` did not bring {args[0]}; his catalog is his")
        print(f"removing {place}: " + (", ".join(sorted(name for name, path in skills().items() if path.is_relative_to(place))) or "no skills"))
        shutil.rmtree(place)
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
