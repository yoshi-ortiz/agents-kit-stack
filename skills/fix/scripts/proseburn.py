"""proseburn: did a changed runbook lose prose lines and gain a gate or a csv? (audit; reads two git revisions)

  python3 proseburn.py OLD_REV NEW_REV PATH.md   prints: audit: prose-burn yes|no prose A->B, gates-and-csv C->D PATH.md
A prose line is a non-blank line outside a code fence that is not a heading, a list item, a table row, a `Trigger:` line or a
`Done when` line. Shorter prose alone is not a burn; a gate added beside all the old prose is not one either. Stdlib.
"""
import re
import subprocess
import sys

FENCE = re.compile(r"^```(\w*)[^\n]*\n.*?^```", re.S | re.M)
KEPT = re.compile(r"^\s*(#|[-*|>]|\d+\.|Trigger:|Done when)")


def measure(text):
    """(prose lines, gate and csv fences)."""
    gates = sum(m.group(1) in ("python", "csv") for m in FENCE.finditer(text))
    prose = sum(1 for l in FENCE.sub("", text).splitlines() if l.strip() and not KEPT.match(l))
    return prose, gates


def burn(old, new):
    (p0, g0), (p1, g1) = measure(old), measure(new)
    return {"burned": p1 < p0 and g1 > g0, "prose": (p0, p1), "gates": (g0, g1)}


def main(argv, out=print):
    if len(argv) != 3:
        out("usage: proseburn.py OLD_REV NEW_REV PATH.md")
        return 2
    texts = []
    for rev in argv[:2]:
        r = subprocess.run(["git", "show", f"{rev}:{argv[2]}"], capture_output=True, text=True)
        if r.returncode:
            out(f"audit: prose-burn unread {rev}:{argv[2]}")
            return 0
        texts.append(r.stdout)
    b = burn(*texts)
    out(f"audit: prose-burn {'yes' if b['burned'] else 'no'} prose {b['prose'][0]}->{b['prose'][1]}, gates-and-csv {b['gates'][0]}->{b['gates'][1]} {argv[2]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
