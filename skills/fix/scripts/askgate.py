"""askgate: count the assistant turns that end by asking on a step the owner already decided. Log only, nothing is blocked.

  python3 askgate.py < stop-event.json   Stop hook: writes ~/.claude/ask-log/<session>.json (one writer per session file)
  python3 askgate.py replay FILE...      per transcript: `<session> <turns with an ask>/<turns with a reply>`, at no model cost
A closing ask is a permission or choice phrase in the last 250 characters of a reply, before its `TLDR:` line. It cannot tell a
real fork from a decided step; it measures how often replies end asking, so compare the rate before and after a rule change.
"""
import json
import re
import sys
from pathlib import Path

LOG = Path.home() / ".claude" / "ask-log"
TAIL = 250
ASK = re.compile(r"\b(want me to|shall i|should i|would you like|do you want|say go|say the word|let me know if|is that what you meant|"
                 r"which (one|option|upgrade|do you)|a/b(/c)?\b|ok to proceed|go ahead\?)", re.I)
QUOTED = re.compile(r'```.*?```|`[^`\n]*`|"[^"\n]*"', re.S)


def asks(text):
    """The ask phrases in the tail of a reply, quotes and the TLDR line skipped."""
    body = "\n".join(l for l in text.splitlines() if not l.lstrip().startswith("TLDR:"))
    return [m.group(0) for m in ASK.finditer(QUOTED.sub(" ", body).strip()[-TAIL:])]


def replies(path):
    """The last text of each assistant turn between owner messages."""
    out, cur = [], None
    for line in Path(path).read_text(errors="ignore").splitlines():
        try:
            row = json.loads(line)
        except ValueError:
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
    record(json.load(sys.stdin))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
