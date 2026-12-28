"""pool: what was asked and not answered, what was found and not repaired, and recital shadows awaiting confirmation. Nothing leaves it by being forgotten.

  python3 adk/pool.py                                      what is open in this campus
  python3 adk/pool.py ask "QUESTION" "YOUR PICK" ["CHECK"]  he has not answered: go on with what holds either way; the check proves that your pick works
  python3 adk/pool.py gap "WHAT IS WRONG" ["CHECK"]        found, not repaired; the check fails while it is there
  python3 adk/pool.py shadow "TOPIC" "DETAIL"              log or enrich an unconfirmed recital shadow (awaits confirmation under a Goliath)
  python3 adk/pool.py topics                               open recital shadow topics, comma-separated
  python3 adk/pool.py catalog ID "GOLIATH" "HIS WORDS"     promote a shadow under a confirmed Goliath (requires words he typed since it was logged)
  python3 adk/pool.py answer ID "HIS WORDS"                as he typed them, in any chat, after the question
  python3 adk/pool.py look                                 file the question that each old chat of this campus ended with and he never answered
  python3 adk/pool.py obsolete ID "WHY"                     a question events overtook: closed with the reason, which is never his yes
  python3 adk/pool.py close ID "HOW"                       a gap repaired; one with a check closes when it passes
The hook files by itself the question a turn ends with, in its box or in its last lines, and what its recap says was not checked; it runs the checks in the background. His silence is never a yes.
Exit 0 done, 1 its check does not pass, 2 refused."""
import contextlib
import fcntl
import hashlib
import json
import re
import sys
import time
from pathlib import Path

import flow

POOL = Path.home() / ".claude/adk/pool.jsonl"  # added to, never rewritten; his words, so not in the campus
LEFT = re.compile(r"\b(?:not|never|isn't|wasn't|aren't|weren't) (?:yet )?(?:been )?(?:checked|verified|tested|proved|proven|reviewed|tried)\b|\buntested\b|\bunverified\b"
                  r"|\b(?:sin|falta(?:n)?|queda(?:n)? por) (?:probar|verificar|revisar|comprobar|arreglar)\b|\bno (?:est[aá]n? |fue(?:ron)? |se )?(?:prob|verific|revis|comprob)(?:ad[oa]s?|[eé]|aron|[oó]|amos)\b", re.I)
IDLE = re.compile(r"\bni (?:cambi|toqu|modifiqu)[eé]\b|\b(?:nothing|no files?) (?:was |were )?changed\b", re.I)  # nothing was built, so nothing is left to check
AT_ONCE = 3  # checks started by one look


def rows(root):
    """{id: row} of this campus, or of every one with None, each as its last line leaves it."""
    found = {}
    for line in POOL.read_text(errors="ignore").splitlines() if POOL.is_file() else []:
        with contextlib.suppress(ValueError, AttributeError, KeyError):
            row = json.loads(line)
            if root is None or row.get("campus") == str(root):
                found[row["id"]] = {**found.get(row["id"], {}), **row}
    return found


def waiting(root, kind=""):
    """What is open; a question he was asked again later, in other words, gives its place to the later one, answered or not."""
    known = [r for r in rows(root).values() if r.get("text")]
    return [r for i, r in enumerate(known) if "closed" not in r and kind in ("", r["kind"]) and not (r["kind"] == "ask" and any(n["kind"] == "ask" and again(r["text"], n["text"]) for n in known[i + 1:]))]


def write(row):
    POOL.parent.mkdir(parents=True, exist_ok=True)
    with POOL.open("a") as out:
        fcntl.flock(out, fcntl.LOCK_EX)
        out.write(json.dumps({**row, "at" if "text" in row else "ended": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, ensure_ascii=False) + "\n")


def again(old, new):
    """The same question in other words: most of the long words of the shorter one are in the other. "leaves open questions all over transcripts" (83c1c65b, 2026-12-26): six wordings of one question filled the start of every chat."""
    old, new = ({w for w in re.findall(r"\w+", text.lower()) if len(w) > 3} for text in (old, new))
    return min(len(old), len(new)) > 2 and len(old & new) >= .75 * min(len(old), len(new))


def add(root, kind, text, **more):
    """The id of this question, gap, or shadow; an open duplicate is not filed twice. An open shadow with the same topic is updated in place."""
    text = " ".join(text.split())
    topic = " ".join(str(more.get("topic", "")).split())
    if kind == "shadow" and topic:
        more["topic"] = topic
        for r in waiting(root, "shadow"):
            if r.get("topic", "").lower() == topic.lower():
                if r["text"].lower() != text.lower():
                    write({"id": r["id"], "campus": str(root), "text": text, "topic": topic})
                return r["id"]
    for r in waiting(root, kind):
        if r["text"].lower() == text.lower():
            return r["id"]
    key = hashlib.sha256(f"{root}{kind}{topic or text}{time.time()}".encode()).hexdigest()[:6]
    write({"id": key, "campus": str(root), "kind": kind, "text": text, "goliath": "" if kind == "shadow" else flow.goal(root).goliath, **{k: v for k, v in more.items() if v}})
    return key


def close(root, key, how, **more):
    write({"id": key, "campus": str(root), "closed": how, **more})


def answered(root=None):
    """[(when, the question, what he answered)] in his own words, newest first; the press of a button says nothing beyond its label."""
    return sorted(((r["at"], r["text"], " ".join(r["his"].split())) for r in rows(root).values() if r.get("text") and r.get("at") and len(str(r.get("his") or "").split()) > 3 and r["his"] not in r.get("labels", [])), reverse=True)


def told(row):
    head = f"[{row['topic']}] " if row.get("kind") == "shadow" and row.get("topic") else ""
    return f"{row['id']} {head}{row['text']}" + (f" Pick: {row['pick']}." if row.get("pick") else "") + (" The pick is proved." if row.get("proved") else "")


def topics(root):
    """Open recital shadow topics, comma-separated."""
    return ", ".join(r.get("topic") or r["text"] for r in waiting(root, "shadow"))


def confirmed_words(row, words):
    """True when `words` match a whole sentence (or message) he typed since `row['at']`."""
    plain = lambda text: " ".join(re.findall(r"\w+", text.lower()))
    whole = {plain(part) for said, ask in flow.his(row["at"]) if not ask or plain(ask) == plain(row["text"]) for part in (said, *re.split(r"[.!?]+(?=\s|$)|[;\n]+", said))}  # a part of a sentence can say the opposite of it
    return bool(plain(words)) and plain(words) in whole


def parting(text):
    """The question a message leaves with him: the last one in its last four lines, outside code and quotes; or ''."""
    kept = []

    def aside(found):
        kept.append(found[0])
        return f"\x00{len(kept) - 1}\x00"
    text = re.sub(r"`[^`\n]*`|\"[^\"\n]*\"|“[^”\n]*”", aside, re.sub(r"```.*?(?:```|\Z)", "", text, flags=re.S))
    lines = [line for line in text.splitlines() if line.strip()][-4:]
    asked = [q.strip(" *_-\t") for line in lines if not re.match(r"\s*(?:>|\|)", line) for q in re.findall(r"(?:¿[^?¿]+|(?:(?<=[.!:;?] )|^)[^.!?:;¿]+)\?", line)]
    return re.sub(r"\x00(\d+)\x00", lambda m: kept[int(m[1])], next((q for q in reversed(asked) if len(q.split()) > 2), ""))


def look(root):
    """File what the old chats of this campus ended with: a question, and no word of his after it. A question filed once, open or closed, is not filed again."""
    from turn import Turn, asked
    known, new = {" ".join(r.get("text", "").lower().split()) for r in rows(root).values()}, []
    for path in sorted((Path.home() / ".claude/projects" / re.sub(r"[^A-Za-z0-9]", "-", str(root))).glob("*.jsonl")):
        past = Turn({"transcript_path": str(path)}).past
        since = past[max((i for i, s in enumerate(past) if s.who == "him"), default=len(past)) + 1:]
        if any(s.tool == "AskUserQuestion" and not s.error for s in since):
            since = since[max(i for i, s in enumerate(since) if s.tool == "AskUserQuestion" and not s.error) + 1:]  # he answered that card
        box = next((asked(s.given) for s in reversed(since) if s.tool == "wrap_up" and not s.error and asked(s.given)), "")
        text = " ".join((box or parting(next((s.text for s in reversed(since) if s.who == "say"), ""))).split())
        if text and text.lower() not in known:
            known.add(text.lower())
            new.append((add(root, "ask", text, chat=path.stem), text))
    return new


def harvest(turn, root):
    """At the end of a turn: the question it leaves with him, and what its recap says was not checked."""
    for s in turn.since_him:  # a card he answered in full also closes the question filed earlier in the same words
        asks = [" ".join(q.get("question", "").lower().split()) for q in s.given.get("questions") or []] if s.picks and len(s.picks) == len(s.given.get("questions") or []) else []
        for r in waiting(root, "ask") if asks else []:
            if r["text"].lower() in asks:
                close(root, r["id"], "answered", his=s.picks[asks.index(r["text"].lower())][0])
    last = next((s for s in reversed(turn.since_him) if s.tool in ("wrap_up", "AskUserQuestion")), None)
    from turn import asked
    if not last or last.tool == "wrap_up" and last.error:
        if question := parting(turn.words):
            add(root, "ask", question, chat=turn.event.get("session_id", ""))
        return
    if (ask := asked(last.given)) and (last.tool == "wrap_up" or last.error):  # a card he answered brought his answer back
        buttons = [a for a in last.given.get("actions") or [] if isinstance(a, dict)] + [{"label": s.get("text"), "steps": 1} for s in last.given.get("steps") or [] if isinstance(s, dict)]
        first = next((a for a in buttons if a.get("label")), {})
        add(root, "ask", ask, pick=" ".join(filter(None, (first.get("label"), first.get("line")))), labels=[a["label"] for a in buttons if a.get("label")], chat=turn.event.get("session_id", ""))
    for part in re.split(r"(?<=[.;!?])\s+", str(last.given.get("recap") or "")):
        if LEFT.search(part) and not IDLE.search(part):
            add(root, "gap", part, chat=turn.event.get("session_id", ""))


def heard(root, words, chat):
    """He wrote: a button closes its question with his press, and any other message leaves the questions of this chat for the session to settle."""
    said, mine = " ".join(words.lower().split()), [r for r in waiting(root, "ask") if r.get("chat") == chat]
    for r in reversed(mine):
        labels = [" ".join(label.lower().split()) for label in r.get("labels", [])]
        if said and any(said == label or said.startswith(label + "\n") or len(label.split()) > 4 and label in said for label in labels):
            close(root, r["id"], "answered", his=words)
            return ""
    if not mine:
        return ""
    return ("He has not answered yet: " + " · ".join(told(r) for r in mine[-5:]) + f". If this message answers one, file it: python3 {Path(__file__).resolve()} answer ID \"HIS WORDS\". "
            "If not, do what he says now, go on with what holds whatever he answers, and prove your pick without doing what is his. Ask again at the end of this turn only what he did not take to another chat, "
            "and never the bare question: brief it in his language, one plain line each: what it is, what a yes changes, what a no leaves, and your pick.")


def sweep(root):
    """Run what can prove an open row, in the background; a gap whose check passes is closed, and a pick that works is marked."""
    todo = [r for r in waiting(root) if r.get("check") and not r.get("proved")]
    for r in sorted(todo, key=lambda r: r["at"])[:AT_ONCE]:
        if flow.probe(r["check"], root, limit=.5) == "found":
            close(root, r["id"], "its check passes") if r["kind"] == "gap" else write({"id": r["id"], "campus": str(root), "proved": True})


def brief(root):
    """Compact SessionStart / 10% mark summary of open pool items, or ''."""
    asks, gaps, shadows = waiting(root, "ask"), waiting(root, "gap"), waiting(root, "shadow")
    parts = ([f"{len(asks)} ask ({' '.join(told(asks[-1]).split()[:8])})"] if asks else []) + ([f"{len(gaps)} gap{'s' * (len(gaps) > 1)}"] if gaps else []) + ([f"shadows: {topics(root)[:30]}"] if shadows else [])
    return f"Pool: {'; '.join(parts)} (pool.py; silence != yes)." if parts else ""


def main(argv, cwd="."):
    def refuse(why):
        print("refused: " + why)
        return 2

    root = flow.campus(cwd) or flow.campus(str(Path(cwd).resolve()).split("/.claude/worktrees/")[0])
    if not root:
        return refuse(f"no campus here. Put the kit in it: python3 {Path(__file__).resolve().with_name('install.py')} install FOLDER")
    verb, args = argv[0] if argv else "", [a.strip() for a in argv[1:]]
    if not argv:
        sweep(root)
        print("\n".join(f"{r['kind']} {told(r)}" + (f" Check: `{r['check']}`" if r.get("check") else "") for r in waiting(root)) or "nothing is open")
        return 0
    if verb == "look" and not args:
        print("\n".join(f"{key} {text}" for key, text in look(root)) or "no old chat ends with a question that is not filed")
        return 0
    if verb == "topics" and not args:
        print(topics(root))
        return 0
    if verb == "shadow" and len(args) == 2 and all(args):
        print(add(root, "shadow", args[1], topic=args[0]))
        return 0
    if verb == "ask" and len(args) in (2, 3) and all(args):
        print(add(root, "ask", args[0], pick=args[1].rstrip("."), check="".join(args[2:])))
        return 0
    if verb == "gap" and len(args) in (1, 2) and all(args):
        if args[1:] and flow.run(args[1], root, flow.LONG) != "none":
            return refuse("this check passes now, or cannot run: name one that fails because of the gap")
        print(add(root, "gap", args[0], check="".join(args[1:])))
        return 0
    if verb == "catalog" and len(args) == 3 and all(args):
        row = {r["id"]: r for r in waiting(root)}.get(args[0])
        if not row:
            return refuse(f"nothing open is called {args[0]}")
        if row["kind"] != "shadow":
            return refuse("only a shadow is cataloged under a Goliath")
        if not confirmed_words(row, args[2]):
            return refuse("he has not typed those words since the shadow was logged: confirm with him first")
        close(root, row["id"], "cataloged", goliath=args[1], his=args[2])
        print(f"cataloged {row['id']} under {args[1]}")
        return 0
    if verb == "obsolete" and len(args) == 2 and all(args):
        if args[0] not in {r["id"] for r in waiting(root, "ask")}:
            return refuse(f"no open question is called {args[0]}")
        close(root, args[0], "obsolete: " + args[1])
        print(f"closed {args[0]}")
        return 0
    row = {r["id"]: r for r in waiting(root)}.get(args[0]) if verb in ("answer", "close") and len(args) == 2 and args[1] else None
    if not row:
        if verb in ("answer", "close") and len(args) == 2:
            return refuse(f"nothing open is called {args[0]}")
        print(__doc__)
        return 2
    if verb == "answer":
        if row["kind"] != "ask":
            return refuse("only a question is answered")
        if not confirmed_words(row, args[1]):
            return refuse("he has not typed those words since the question: copy his whole sentence, or ask him again")
        close(root, row["id"], "answered", his=args[1])
    else:
        if row["kind"] == "ask":
            return refuse(f'a question leaves with his words: python3 {Path(__file__).resolve()} answer {row["id"]} "HIS WORDS"')
        if row["kind"] == "shadow":
            return refuse(f'a shadow leaves only when confirmed under a Goliath: python3 {Path(__file__).resolve()} catalog {row["id"]} "GOLIATH" "HIS WORDS"')
        if row.get("check") and flow.run(row["check"], root, flow.LONG) != "found":
            print(f"still there: `{row['check']}` does not pass")
            return 1
        close(root, row["id"], args[1])
    print(f"closed {row['id']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
