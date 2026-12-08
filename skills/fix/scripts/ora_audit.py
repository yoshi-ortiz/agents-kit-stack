"""ora_audit: did each `/ora` in saved transcripts translate the last message once and close with a TLDR?

  python3 skills/fix/scripts/ora_audit.py TRANSCRIPT... [--since YYYY-MM-DD]
One line per `/ora` run: `audit: ora pass|fail <session> <evidence>`. The checks are the ones the owner set: the run's final
message is the only text it sent, it ran no tool, it asked nothing, every bullet is `- <emoji>`, and its last line is `TLDR:`
of at most 25 words. Stdlib, no model.
"""
import glob
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import coverage  # noqa: E402

BULLET = re.compile(r"^- [^\x00-\x7f]\S* \S")  # `- `, an emoji (non-ASCII), then text


def runs(path):
    """[(timestamp, texts, tool calls)] for each `/ora` the owner typed."""
    rows, out = coverage.load(path), []
    for i, row in enumerate(rows):
        c = (row.get("message") or {}).get("content")
        text = c if isinstance(c, str) else " ".join(b.get("text", "") for b in c if isinstance(b, dict)) if isinstance(c, list) else ""
        if row.get("type") != "user" or "<command-name>/ora</command-name>" not in text:
            continue
        texts, tools = [], 0
        for r in rows[i + 1:]:
            m = r.get("message") or {}
            blocks = m.get("content") if isinstance(m.get("content"), list) else []
            if r.get("type") == "user" and not r.get("isMeta") and (isinstance(m.get("content"), str) or any(b.get("type") == "text" for b in blocks if isinstance(b, dict))):
                break
            if r.get("type") == "assistant":
                texts += [b["text"].strip() for b in blocks if isinstance(b, dict) and b.get("type") == "text" and b["text"].strip()]
                tools += sum(1 for b in blocks if isinstance(b, dict) and b.get("type") == "tool_use")
        if texts:
            out.append((row.get("timestamp", ""), texts, tools))
    return out


def judge(texts, tools):
    """[problem] for one run; empty means it passed."""
    last = texts[-1].splitlines()
    problems = []
    if len(texts) > 1:
        problems.append(f"{len(texts)} messages, not one")
    if tools:
        problems.append(f"{tools} tool call(s), a translation needs none")
    if not last or not last[-1].startswith("TLDR:"):
        problems.append("no closing `TLDR:` line")
    elif len(last[-1].split()) > 26:
        problems.append("TLDR longer than 25 words")
    if any(l.startswith("- ") and not BULLET.match(l) for l in last):
        problems.append("a bullet without its emoji")
    if "?" in texts[-1].split("TLDR:")[0] and re.search(r"\b(which|what) language\b", texts[-1], re.I):
        problems.append("asked which language")
    return problems


def main(argv, out=print):
    since = argv[argv.index("--since") + 1] if "--since" in argv else ""
    paths = [p for a in argv if not a.startswith("--") and a != since for p in sorted(glob.glob(a))]
    seen, failed, total = set(), 0, 0
    for p in paths:
        for stamp, texts, tools in runs(p):
            if stamp[:10] < since or (stamp, texts[-1]) in seen:
                continue
            seen.add((stamp, texts[-1]))
            total += 1
            bad = judge(texts, tools)
            failed += bool(bad)
            out(f"audit: ora {'fail' if bad else 'pass'} {Path(p).stem[:8]} {stamp[:10]} " + ("; ".join(bad) or "once, no tools, TLDR closes"))
    out(f"ora: {total - failed} of {total} runs pass")
    return int(bool(failed))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
