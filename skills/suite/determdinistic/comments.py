#!/usr/bin/env python3
"""Tagged comments on any node of the map. Each author appends to its own file; what is open is merged on read.

  comments.py list [tag]
  comments.py resolve <id> "what was done"
  comments.py wait          block until the owner presses Send in the app, then print the comments
  comments.py hook          an agent hook: prints the open #agent comments as added context, or nothing
"""
import json
import re
import sys
import time
import uuid
from pathlib import Path

FOLDER = "draft/comments"
TAG = re.compile(r"(?<!\w)#([a-z][\w-]*)", re.I)


def append(root, author, row):
    folder = Path(root) / FOLDER
    folder.mkdir(parents=True, exist_ok=True)
    with open(folder / (re.sub(r"[^\w-]", "-", author)[:60] + ".jsonl"), "a") as out:
        out.write(json.dumps({**row, "ts": time.time(), "author": author}) + "\n")


def add(root, author, target, text, at=None, also=None):
    text, target = str(text).strip(), str(target).strip()
    if not text or not target or len(text) > 600 or len(target) > 120:
        raise ValueError("a comment is short text on a node")
    key = uuid.uuid4().hex[:8]
    spot = {}
    if at is not None:  # where it was placed, from the node's corner, so it moves with the node
        try:
            spot = {"at": [round(float(at[0])), round(float(at[1]))]}
        except (TypeError, IndexError, OverflowError) as e:
            raise ValueError("a spot is two numbers") from e
    if also:  # a box selection: the other things the same words are about
        if len(also) > 60:
            raise ValueError("select fewer things")
        spot["also"] = [str(t)[:120] for t in also]
    append(root, author, {"id": key, "target": target, "text": text, **spot})
    return key


def resolve(root, author, key, note=""):
    if key not in {c["id"] for c in open_(root)}:
        raise ValueError("no open comment " + str(key))
    append(root, author, {"resolves": key, "note": str(note)[:600]})


def restore(root, author, key):
    append(root, author, {"restores": str(key)})


def open_(root, tag=None):
    rows = []
    for path in sorted((Path(root) / FOLDER).glob("*.jsonl")):
        for line in path.read_text().splitlines():
            try:
                rows.append(json.loads(line))
            except ValueError:
                continue
    last = {}
    for r in sorted((r for r in rows if "resolves" in r or "restores" in r), key=lambda r: r["ts"]):
        last[r.get("resolves") or r.get("restores")] = "resolves" in r
    done = {key for key, closed in last.items() if closed}
    for move in sorted((r for r in rows if "moves" in r), key=lambda r: r["ts"]):  # a renamed node keeps its comments
        for r in rows:
            if r["ts"] <= move["ts"] and "target" in r:
                if r["target"] == move["moves"]:
                    r["target"] = move["to"]
                if "also" in r:
                    r["also"] = [move["to"] if t == move["moves"] else t for t in r["also"]]
    found = [{**r, "tags": [t.lower() for t in TAG.findall(r["text"])]} for r in rows if "id" in r and r["id"] not in done]
    return sorted((r for r in found if tag is None or tag in r["tags"]), key=lambda r: r["ts"])


LOCKS = ".harness/.locks"  # ignored by git: who is waiting and the last press of Send


def for_agent(root):
    """The owner's open #agent comments. Another agent's comment is never handed on as work."""
    return [c for c in open_(root, "agent") if c["author"] == "owner"]


def send(root):
    """The owner pressed Send: wake whoever is waiting."""
    if not for_agent(root):
        raise ValueError("no open #agent comment to send")
    folder = Path(root) / LOCKS
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "wake.json").write_text(json.dumps({"ts": time.time_ns()}))


def woken(root):
    try:
        return json.loads((Path(root) / LOCKS / "wake.json").read_text())["ts"]
    except (OSError, ValueError, KeyError):
        return 0


def wait(root, out=sys.stdout, every=1.0, limit=None):
    """Block until the next Send, print what was sent and return."""
    folder, since, start = Path(root) / LOCKS, woken(root), time.monotonic()
    folder.mkdir(parents=True, exist_ok=True)
    beat = folder / "agent-listening"
    try:
        while limit is None or time.monotonic() - start < limit:
            beat.write_text(str(time.time()))
            if woken(root) != since:
                out.write("Owner's comments sent from the runbook map:\n" + "".join(f"- {c['id']} on {', '.join([c['target'], *c.get('also', [])])}: {c['text']}\n" for c in for_agent(root)))
                return
            time.sleep(every)
    finally:
        beat.unlink(missing_ok=True)


def status(root):
    try:
        listening = time.time() - float((Path(root) / LOCKS / "agent-listening").read_text()) < 5
    except (OSError, ValueError):
        listening = False
    rows = []
    for path in (Path(root) / FOLDER).glob("*.jsonl"):
        for line in path.read_text().splitlines():
            try:
                rows.append((path.name, json.loads(line)))
            except ValueError:
                continue
    asked = {r["id"]: r["text"] for _, r in rows if "id" in r}
    done = sorted((r for name, r in rows if "resolves" in r and name.startswith("agent")), key=lambda r: -r["ts"])[:5]
    return {"listening": listening, "open": for_agent(root), "answers": [{"id": r["resolves"], "text": asked.get(r["resolves"], ""), "note": r.get("note", "")} for r in done]}


def hook(root, out=sys.stdout, event="UserPromptSubmit"):
    found = open_(root, "agent")
    if not found:
        return
    lines = [f"- {c['id']} on {c['target']} ({c['author']}): {c['text']}" for c in found]
    text = ("Open #agent comments on the runbook map. Act on them, then close each with "
            "`python3 skills/suite/determdinistic/comments.py resolve <id> \"what was done\"`:\n" + "\n".join(lines))
    out.write(json.dumps({"hookSpecificOutput": {"hookEventName": event, "additionalContext": text}}))


if __name__ == "__main__":
    root, args = Path(__file__).resolve().parents[3], sys.argv[1:]
    if args[:1] == ["hook"]:
        hook(root)
    elif args[:1] == ["wait"]:
        wait(root)
    elif args[:1] == ["resolve"] and len(args) >= 2:
        resolve(root, "agent", args[1], " ".join(args[2:]))
    else:
        for c in open_(root, args[1] if args[1:] else None):
            print(c["id"], c["target"], c["text"])
