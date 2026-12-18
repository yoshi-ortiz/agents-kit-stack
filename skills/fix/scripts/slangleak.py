"""slangleak: read-only audit. Internal words in end-user-facing files, with the plain word to use. Prints; always exits 0.

  python3 slangleak.py [--root DIR]   scans README.md, the release files, and any .md file the glossary "Plain words" section names
The words come from the GLOSSARY.md "Plain words" table (`Internal word | [Technical word |] Plain word for the end user`). An everyday English word
(cook, shift, freeze, waste, shelf, ...) is flagged only when written in **bold** or `backticks`. Nothing is blocked or registered. Stdlib.
"""
import re
import sys
from pathlib import Path

EVERYDAY = {"cook", "shift", "freeze", "waste", "shelf", "pits", "derail", "snob", "mansion", "hangar", "eureka", "dementia", "ceo", "cto"}


def table(root):
    """({internal word: plain word}, section text) from the Plain words section of GLOSSARY.md."""
    p = Path(root) / "GLOSSARY.md"
    m = re.search(r"\*\*Plain words\*\*:\n(.*?)(?=\n###? |\n\*\*[A-Z][^*\n]*\*\*:|\Z)", p.read_text() if p.is_file() else "", re.S)
    section = m.group(1) if m else ""
    words = {}
    for line in re.findall(r"^\|(.+)\|\s*$", section, re.M):
        cells = [c.strip() for c in line.split("|")]
        if len(cells) < 2:
            continue
        a, b = cells[0], cells[-1]  # first column the internal word; last column the plain word, whatever sits between
        term = re.sub(r"\s*\(.*?\)", "", a).strip()
        if term and not set(term) <= set("-: ") and term.lower() != "internal word":
            words[term] = b
    return words, section


def files(root, section):
    root = Path(root)
    out = [root / "README.md", *sorted((root / "releases").rglob("*.md")), *sorted((root / "releases").rglob("*.txt"))]
    out += [root / n for n in re.findall(r"`([^`\s]+\.md)`", section)]
    seen = []
    for f in out:
        if f.is_file() and f not in seen:
            seen.append(f)
    return seen


def flags(text, words):
    """[(line number, internal word, plain word)]"""
    found = []
    for n, line in enumerate(text.splitlines(), 1):
        for word, plain in words.items():
            pat = re.escape(word)
            hit = re.search(rf"(?<!\w){pat}(?!\w)", line, re.I)
            if hit and word.lower() in EVERYDAY:
                hit = re.search(rf"\*\*{pat}\*\*|`{pat}`", line, re.I)
            if hit:
                found.append((n, word, plain))
    return found


def main(argv, out=print):
    root = argv[argv.index("--root") + 1] if "--root" in argv else "."
    words, section = table(root)
    count = 0
    for f in files(root, section):
        for n, word, plain in flags(f.read_text(errors="ignore"), words):
            out(f"{f.relative_to(root).as_posix()}:{n}: {word} -> {plain}")
            count += 1
    out(f"slangleak: {count} internal words in end-user files (audit; nothing blocked)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
