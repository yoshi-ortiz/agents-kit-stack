"""coldproof: from saved transcripts, did a session's first 20 turns ask what .harness/resume.md 'Settled' already answers? Starts nothing live.

  python3 coldproof.py TRANSCRIPT... [--control TRANSCRIPT...] [--resume .harness/resume.md]
      caught = settled questions in the transcripts; false alarms = ones flagged in --control sessions the owner labelled legitimate.
A question is a sentence ending in `?` (or an askgate ask) that shares 2+ distinctive words with one Settled bullet. Stdlib, no model."""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import askgate  # noqa: E402

TURNS = 20
STOP = {"never", "asked", "again", "about", "their", "which", "should", "would", "there", "after", "before", "other", "these", "those", "gates", "gate"}
ROOT = Path(__file__).resolve().parents[3]


def words(text):
    return {w for w in re.findall(r"[a-z][a-z-]{4,}", text.lower()) if w not in STOP}


def settled(path=ROOT / ".harness/resume.md"):
    """[(bullet, distinctive words)] under the 'Settled' heading."""
    out, on = [], False
    for line in Path(path).read_text().splitlines():
        if line.startswith("## "):
            on = line.startswith("## Settled")
        elif on and line.startswith("- "):
            out.append((line, words(line)))
    return out


def assistant_texts(path):
    """The text of each assistant message, in order."""
    for line in Path(path).read_text(errors="ignore").splitlines():
        try:
            row = json.loads(line)
        except ValueError:
            continue
        content = (row.get("message") or {}).get("content")
        if row.get("type") == "assistant" and isinstance(content, list):
            text = "\n".join(c.get("text", "") for c in content if isinstance(c, dict) and c.get("type") == "text").strip()
            if text:
                yield text


def questions(path):
    """Questions in the first TURNS assistant turns that carry text."""
    found, turns = [], 0
    for text in assistant_texts(path):
        turns += 1
        if turns > TURNS:
            break
        found += list(dict.fromkeys(s.strip() for s in re.findall(r"[^.?!\n]*\?", text)))
    return found


def flagged(path, bullets):
    return [q for q in questions(path) if any(len(words(q) & w) >= 2 for _, w in bullets)]


def report(files, control, resume=ROOT / ".harness/resume.md"):
    bullets = settled(resume)
    return f"caught {sum(len(flagged(f, bullets)) for f in files)} false alarms {sum(len(flagged(f, bullets)) for f in control)}"


def main(argv):
    resume, control, files, mode = ROOT / ".harness/resume.md", [], [], "files"
    it = iter(argv)
    for a in it:
        if a == "--control":
            mode = "control"
        elif a == "--resume":
            resume = next(it)
        else:
            (control if mode == "control" else files).append(a)
    print(report(files, control, resume))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
