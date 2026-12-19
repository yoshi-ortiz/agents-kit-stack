"""askgate: count the assistant turns that end by asking, and block one that asks right after the owner gave the order.

  python3 askgate.py < stop-event.json   Stop hook: writes ~/.claude/ask-log/<session>.json (one writer per session file)
  python3 askgate.py replay FILE...      per transcript: `<session> <turns with an ask>/<turns with a reply>`, at no model cost
A closing ask is a permission or choice phrase in the last 250 characters of a reply, before its `TLDR:` line. It cannot tell a
real fork from a decided step; it measures how often replies end asking, so compare the rate before and after a rule change.
The Stop hook blocks once when the owner's last message is an order and the reply ends in a question, unless the question
names an outward or irreversible step (push, deploy, merge, delete, publish, send, spend, install, reboot).
"""
import json
import re
import sys
from pathlib import Path

LOG = Path.home() / ".claude" / "ask-log"
TAIL = 250
ASK = re.compile(r"\b(want me to|shall i|should i|would you like|do you want|say go|say the word|let me know if|is that what you meant|"
                 r"which (one|option|upgrade|do you)|a/b(/c)?\b|ok to proceed|go ahead\?|yes or no|"
                 r"say\b[^.\n]{0,15}\band i'?ll|say if you want|tell me if you want)", re.I)
QUOTED = re.compile(r'```.*?```|`[^`\n]*`|"[^"\n]*"|«[^»\n]*»', re.S)


def asks(text):
    """The ask phrases in the tail of a reply, quotes and the TLDR line skipped."""
    body = "\n".join(l for l in text.splitlines() if not l.lstrip().startswith("TLDR:"))
    return [m.group(0) for m in ASK.finditer(QUOTED.sub(" ", body).strip()[-TAIL:])]

ORDER = re.compile(r"^\W*(?:please[, ]+|yes[,. ]+|ok[,. ]+)*(?:fix|edit|build|implement|apply|heal|do|go|spawn|deliver|commit|approve|run)\b"
                   r"|^\W*sounds good\b"
                   r"|\bfacepalm\b.{0,80}\bfix\b|\bplease\b.{0,40}\b(?:auto[- ]?heal|fix|implement|build)\b", re.I | re.S)
MISSED = re.compile(r"\b(?:why )?(?:didn'?t|did not|doesn'?t|does not|isn'?t|wasn'?t)\b[^?]{0,40}\b(?:catch|detect|flag|block|check)\b", re.I)
OUTWARD = re.compile(r"\b(push|deploy|merge|delete|publish|send|spend|install|reboot)\b", re.I)


AGY_REQ = re.compile(r"<USER_REQUEST>\s*(.*?)\s*</USER_REQUEST>", re.S)


def _agy_user(row):
    if row.get("type") != "USER_INPUT":
        return ""
    raw = str(row.get("content") or "")
    m = AGY_REQ.search(raw)
    return (m.group(1) if m else raw).strip()


def owner_order(path):
    """The owner's last typed message when it is an order, else ''."""
    last = ""
    for line in Path(path).read_text(errors="ignore").splitlines():
        try:
            row = json.loads(line)
        except ValueError:
            continue
        agy = _agy_user(row)
        if agy:
            last = agy
            continue
        if row.get("type") != "user" or row.get("isMeta") or row.get("isSidechain"):
            continue
        content = (row.get("message") or {}).get("content")
        text = content if isinstance(content, str) else " ".join(c.get("text", "") for c in content or [] if isinstance(c, dict) and c.get("type") == "text")
        if text.lstrip().startswith("<pasted_content"):  # an order the owner pasted is still his order
            text = re.sub(r"</?pasted_content[^>]*>", "", text)
        if text.strip() and not text.lstrip().startswith("<"):
            last = text.strip()
    if MISSED.search(last):  # "didn't X catch this?" is a complaint, so the fix is already ordered
        return last
    return "" if last.endswith("?") or not ORDER.search(last) else last


STAFF = re.compile(r"\b(escr[ií]bele|d[ií]selo|dile t[uú]|cont[eé]stale|abre la tarjeta|message the (?:campus|cto|archi|ceo) session|open the card|type go in)\b", re.I)


NAG = re.compile(r"\b(you owe|still owe|still need your (?:approval|yes)|waiting (?:for|on) your (?:approval|yes)|(?:sigues|sigue) debiendo|me debes|necesito tu (?:aprobaci[oó]n|permiso)|esperando tu (?:aprobaci[oó]n|permiso))\b", re.I)  # owner-nag: a status report that hands the owner a debt


PROGRESS = re.compile(r"^\W*(?:please[, ]+)?(?:(?:draw|brief|show|give)\b[^.\n]{0,30}\bprogress|(?:dame|dibuja|muestra)\b[^.\n]{0,30}\bavance)\b", re.I | re.M)   # an order, not talk about briefs


def last_typed(path):
    """The owner's last typed message, order or not."""
    last = ""
    for line in Path(path).read_text(errors="ignore").splitlines():
        try:
            row = json.loads(line)
        except ValueError:
            continue
        agy = _agy_user(row)
        if agy:
            last = agy
            continue
        content = (row.get("message") or {}).get("content")
        text = content if isinstance(content, str) else " ".join(c.get("text", "") for c in content or [] if isinstance(c, dict) and c.get("type") == "text")
        if row.get("type") == "user" and not row.get("isMeta") and not row.get("isSidechain") and text.strip() and not text.lstrip().startswith("<"):
            last = text
    return last


def asked_after_order(event):
    """The reason to block a Stop, or ''. Blocks once: a second stop passes."""
    if event.get("stop_hook_active"):
        return ""
    try:
        order, texts = owner_order(event.get("transcript_path", "")), replies(event.get("transcript_path", ""))
    except OSError:
        return ""
    reply = event.get("last_assistant_message") or (texts[-1] if texts else "")
    if STAFF.search(QUOTED.sub(" ", reply)):
        return ("You are the next line of command: do not hand the owner your staff work (writing to, answering or opening cards for a "
                "campus session). Direct the staff yourself, or report the limit in one line with no errand")
    if NAG.search(QUOTED.sub(" ", reply)):
        return ("Do not tell the owner what he owes: a parked item is one line naming the decision that changes your work, "
                "and everything that needs no approval goes on without him. Do that work now, then report")
    try:
        typed = last_typed(event.get("transcript_path", ""))
    except OSError:
        typed = ""
    if PROGRESS.search(typed):
        tree, table = "\u2514\u2500\u2500" in reply, bool(re.search(r"(?m)^\s*\|[ :|-]*-{3}[ :|-]*\|", reply))
        if tree == table:
            return ("A progress brief is one short view: the codebase tree (keep its `#` comments, emojis only mark priority "
                    "and focus) or a spec progress table, not both")
    body = "\n".join(l for l in reply.splitlines() if not l.lstrip().startswith("TLDR:"))
    body = QUOTED.sub(" ", body).strip()
    question = re.split(r"(?<=[.!?])\s+", body)[-1] if body.endswith("?") else ""
    if not order or not question or OUTWARD.search(question):
        return ""
    return f'The owner already ordered it ("{order[:60]}"). Do not end on a question: do the step, then report the result.'


def replies(path):
    """The last text of each assistant turn between owner messages."""
    out, cur = [], None
    for line in Path(path).read_text(errors="ignore").splitlines():
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if row.get("type") == "USER_INPUT":
            cur = None
            continue
        if row.get("type") == "PLANNER_RESPONSE" and str(row.get("content") or "").strip():
            if cur is None:
                cur = []
                out.append(cur)
            cur[:] = [str(row["content"])]
            continue
        content = (row.get("message") or {}).get("content")
        if row.get("type") == "user" and (isinstance(content, str) or any(c.get("type") == "text" for c in content or [] if isinstance(c, dict))):
            cur = None
        elif row.get("type") == "assistant":
            for c in content if isinstance(content, list) else []:
                if c.get("type") == "text" and c.get("text", "").strip():
                    if cur is None:
                        cur = []
                        out.append(cur)
                    cur[:] = [c["text"]]
    return [r[0] for r in out]


def counts(path, seen=None):
    """(replies that end asking, replies) for a transcript; a reply already in `seen` was counted in an earlier file and is skipped."""
    texts = [t for t in replies(path) if seen is None or t not in seen]
    if seen is not None:
        seen.update(texts)
    return sum(bool(asks(t)) for t in texts), len(texts)


def replay(files):
    seen = set()  # a resumed or forked session repeats its parent's history: each reply counts once, in the oldest file
    return {Path(f).stem: counts(f, seen) for f in sorted(files, key=lambda f: Path(f).stat().st_mtime)}


def record(event, log=LOG):
    """Rewrite this session's own file; two sessions never share one."""
    try:
        n, total = counts(event.get("transcript_path", ""))
    except OSError:
        return
    sid = event.get("session_id") or Path(event.get("transcript_path", "x")).stem
    Path(log).mkdir(parents=True, exist_ok=True)
    (Path(log) / f"{sid}.json").write_text(json.dumps({"asks": n, "replies": total}))


def main(argv):
    if argv[:1] == ["replay"]:
        asked = total = 0
        for sid, (n, t) in replay(argv[1:]).items():
            print(f"{sid[:8]} {n}/{t}")
            asked, total = asked + n, total + t
        print(f"total {asked}/{total}" + (f" = {100 * asked // total}%" if total else ""))
        return 0
    event = json.load(sys.stdin)
    record(event)
    why = asked_after_order(event)
    if why:
        print(json.dumps({"decision": "block", "reason": why}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
