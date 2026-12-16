"""oragate: a Stop hook that makes the translated TLDR structural. In a campus (a `guardrail.toml` above the cwd) a final
message must end with a `TLDR:` line of at most 25 words; otherwise the stop is blocked once and the reason says how to fix it.
  python3 oragate.py < hook-event.json   prints {"decision":"block","reason":...} or nothing"""
import json
import re
import sys
from pathlib import Path

TLDR = re.compile(r"^TLDR: (\S+(?: \S+){0,24})$")


def last_text(path):
    """The text of the last assistant message in a transcript jsonl, '' when there is none."""
    out = ""
    try:
        lines = Path(path).read_text().splitlines()
    except OSError:  # a new session has no transcript yet
        return out
    for line in lines:
        try:
            row = json.loads(line)
        except ValueError:
            continue
        m = row.get("message") or {}
        if row.get("type") == "assistant" and isinstance(m.get("content"), list):
            t = " ".join(b.get("text", "") for b in m["content"] if isinstance(b, dict) and b.get("type") == "text").strip()
            if t:
                out = t
    return out


def in_campus(cwd):
    p = Path(cwd).resolve()
    return any((d / "guardrail.toml").is_file() for d in [p, *p.parents])


def verdict(event):
    """The block reason, or '' when the stop may proceed."""
    if event.get("stop_hook_active") or not in_campus(event.get("cwd", ".")):
        return ""  # one reminder per stop: a model that cannot comply must not loop
    text = last_text(event.get("transcript_path", ""))
    lines = text.splitlines()
    if lines and TLDR.match(lines[-1].strip()):
        return ""
    return "End the response with a blank line, then `TLDR:` and one line of at most 25 everyday words in the owner's language (Spanish by default): the result first, then what the owner must decide. It must be the last line."


if __name__ == "__main__":
    why = verdict(json.load(sys.stdin))
    if why:
        print(json.dumps({"decision": "block", "reason": why}))
