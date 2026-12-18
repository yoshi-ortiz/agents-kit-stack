"""evidencegate: no ghost evidence. A reply that cites a file which exists nowhere is sent back.

  python3 evidencegate.py replay REPO FILE.jsonl...   how many final replies in saved transcripts cite a file REPO does not hold
Read from the owner's words, 2026-12-10: "GATE EMPTY PROMISES AND GHOST EVIDENDE PERFORMATIVE TALK". It checks only what a machine can: a cited
file with a path and an evidence suffix must exist (as written, or anywhere in the repo or its worktrees by its tail). It cannot judge whether
the file proves the claim; the peer review does that. Called by grantgate's Stop hook. Stdlib, no model.
"""
import json
import re
import sys
from pathlib import Path

SUFFIX = r"(?:json|jsonl|jpg|jpeg|png|mp4|mkv|md|py|csv|patch|sh|toml|sqlite3)"
CITED = re.compile(rf"`([^`\s]+/[^`\s]+\.{SUFFIX})(?::\d+)?`|\]\(([^)\s]+\.{SUFFIX})(?::\d+)?\)")


def campuses(root):
    """Sibling campuses (a guardrail.toml beside the folder) whose files a reply may cite by their own relative path."""
    home = Path.home() / "Development"
    found = []
    for base in (home, home / "gear"):
        try:
            entries = list(base.iterdir()) if base.is_dir() else []
        except OSError:
            continue
        found += [d for d in entries if (d / "guardrail.toml").is_file()]
    return [d for d in found if d.resolve() != Path(root).resolve()]


def ghosts(reply, root, others=None):
    """Sorted cited paths that resolve to no file here or in a sibling campus. Placeholders, globs, URLs and home paths are left alone."""
    others = campuses(root) if others is None else others
    out = set()
    for m in CITED.finditer(reply):
        p = m.group(1) or m.group(2)
        if "://" in p or p.startswith(("~", "#")) or any(c in p for c in "<>*{}$"):
            continue
        if Path(p).is_absolute():
            if not Path(p).exists():
                out.add(p)
            continue
        if any((Path(o) / p).exists() or next(Path(o).rglob(p.lstrip("./")), None) for o in others):
            continue
        if not (Path(root) / p).exists() and not next(Path(root).rglob(p.lstrip("./")), None):
            out.add(p)
    return sorted(out)


def last_reply(path):
    text = ""
    try:
        lines = Path(path).read_text(errors="ignore").splitlines()
    except OSError:  # a new session has no transcript yet; an empty path is the current folder
        return text
    for line in lines:
        try:
            row = json.loads(line)
        except ValueError:
            continue
        c = (row.get("message") or {}).get("content")
        if row.get("type") == "assistant" and isinstance(c, list) and not row.get("isSidechain"):
            t = "\n".join(x.get("text", "") for x in c if isinstance(x, dict) and x.get("type") == "text")
            text = t or text
    return text


def verdict(event):
    """The block reason, or ''."""
    if event.get("stop_hook_active"):
        return ""
    found = ghosts(last_reply(event.get("transcript_path", "")), event.get("cwd") or ".")
    if not found:
        return ""
    return "Ghost evidence: your reply cites files that do not exist: " + ", ".join(found[:5]) + ". Cite a file you can open, or say it does not exist yet."


def main(argv):
    if argv[:1] == ["replay"] and len(argv) > 2:
        total = bad = 0
        for f in argv[2:]:
            for line in Path(f).read_text(errors="ignore").splitlines():
                try:
                    row = json.loads(line)
                except ValueError:
                    continue
                msg = row.get("message") or {}
                c = msg.get("content")
                if row.get("type") == "assistant" and isinstance(c, list) and msg.get("stop_reason") == "end_turn":
                    t = "\n".join(x.get("text", "") for x in c if isinstance(x, dict) and x.get("type") == "text")
                    if t:
                        total += 1
                        g = ghosts(t, argv[1])
                        bad += bool(g)
                        for x in g:
                            print("ghost:", x)
        print(f"{bad} of {total} final replies cite a file that is not there")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
