#!/usr/bin/env python3
"""determdinistic context: test a project's leading words and index tree; exit 1 when either is broken.

    python3 context.py [--root DIR] [--json] [--tree]

Reads `[context]` from the project's guardrail.toml:

    [context]
    root = "AGENTS.md"                      # the index tree starts here
    depth = 3                               # every indexed file is reachable within this many links
    files = ["*.md", "skills/*/SKILL.md"]   # globs that must be reached from root
    words = "context/leading-words.csv"     # file,window,word,kind: each word front-loaded in its window
    cover = true                            # every indexed file declares at least one leading word
    glossary = "GLOSSARY.md"                # kind=term words must be a bold term here
    [context.max_lines]                     # glob = cap on a file's lines
    "skills/*/SKILL.md" = 60

Checks, cheapest first: every Markdown link and anchor in a reached file resolves; every indexed file is
reached within `depth`; every ```csv block parses with its header's column count; every leading word sits
in its window (and, with `cover`, every indexed file declares one) (`description`, the frontmatter description; `head:N`, the first N body lines); line caps hold.
"""
import argparse
import csv
import fnmatch
import io
import json
import re
import sys
import tomllib
from collections import deque
from pathlib import Path

LINK = re.compile(r"(?<!\!)\[[^\]]*\]\(([^)\s]+)\)")
FENCE = re.compile(r"^```(\w*)\s*$")


def settings(root):
    path = root / "guardrail.toml"
    rail = tomllib.loads(path.read_text()) if path.is_file() else {}
    ctx = rail.get("context") or {}
    return {"root": ctx.get("root", "AGENTS.md"), "depth": int(ctx.get("depth", 3)),
            "files": ctx.get("files", ["*.md"]), "words": ctx.get("words"),
            "glossary": ctx.get("glossary", "GLOSSARY.md"), "max_lines": ctx.get("max_lines", {}),
            "cover": ctx.get("cover") is True, "disregard": ctx.get("disregard", []), "curated": ctx.get("curated", [])}


def split_front(text):
    """(frontmatter dict of simple `key: value` lines, body lines)."""
    lines = text.splitlines()
    if lines[:1] != ["---"] or "---" not in lines[1:]:
        return {}, lines
    end = lines.index("---", 1)
    front = dict(l.split(":", 1) for l in lines[1:end] if ":" in l)
    return {k.strip(): v.strip().strip('"') for k, v in front.items()}, lines[end + 1:]


def slug(heading):
    text = re.sub(r"[`*_]", "", heading.strip().lower())
    return re.sub(r"\s", "-", re.sub(r"[^\w\s-]", "", text))


def anchors(text):
    return {slug(m.group(1)) for m in re.finditer(r"^#+\s+(.+)$", text, re.M)}


def outside_fences(lines):
    fenced = False
    for n, line in enumerate(lines, 1):
        if FENCE.match(line.strip()):
            fenced = not fenced
            continue
        if not fenced:
            yield n, line


def links(path, root):
    """(line, target path, anchor) for each local Markdown link outside code fences."""
    for n, line in outside_fences(path.read_text().splitlines()):
        for raw in LINK.findall(re.sub(r"`[^`]*`", "", line)):
            if re.match(r"^[a-z]+:", raw) or raw.startswith("#") and not raw[1:]:
                continue
            target, _, anchor = raw.partition("#")
            dest = (path.parent / target).resolve() if target else path.resolve()
            yield n, dest, anchor


def disregarded(path, root, cfg):
    """True for a path under a `disregard` folder: kept for curation and facepalm reading, never indexed."""
    return any(path.is_relative_to((root / d).resolve()) for d in cfg.get("disregard", []))


def walk(root, cfg):
    """(reached {path: depth}, fails) from the index root, breadth first."""
    fails, start = [], (root / cfg["root"]).resolve()
    if not start.is_file():
        return {}, [(cfg["root"], "the index root is missing")]
    reached, queue = {start: 0}, deque([start])
    while queue:
        path = queue.popleft()
        rel = path.relative_to(root)
        for n, dest, anchor in links(path, root):
            if disregarded(dest, root, cfg):
                if any(matches(rel.as_posix(), g) for g in cfg.get("curated", [])):
                    fails.append((f"{rel}:{n}", f"cites {dest.relative_to(root)}, a disregarded folder"))
                continue
            if not dest.exists():
                fails.append((f"{rel}:{n}", f"links {dest.relative_to(root) if dest.is_relative_to(root) else dest}, which does not exist"))
                continue
            if anchor and dest.suffix == ".md" and slug(anchor) not in anchors(dest.read_text()):
                fails.append((f"{rel}:{n}", f"links #{anchor} in {dest.relative_to(root)}, which has no such heading"))
            if dest.is_file() and dest.suffix == ".md" and dest.is_relative_to(root) and dest not in reached:
                reached[dest] = reached[path] + 1
                queue.append(dest)
    return reached, fails


def matches(rel, glob):
    """A glob whose `*` stays inside one path segment and whose `**` crosses any number."""
    parts, pats = rel.split("/"), glob.split("/")
    if "**" not in pats:
        return len(parts) == len(pats) and all(fnmatch.fnmatchcase(a, b) for a, b in zip(parts, pats))
    i = pats.index("**")
    head, tail = pats[:i], pats[i + 1:]
    return (len(parts) >= len(head) + len(tail) and matches("/".join(parts[:len(head)]), "/".join(head)) if head else True) \
        and (matches("/".join(parts[len(parts) - len(tail):]), "/".join(tail)) if tail else True) and len(parts) >= len(head) + len(tail)


def indexed(root, globs):
    tracked = [p for p in root.rglob("*.md") if not any(part.startswith(".") for part in p.relative_to(root).parts)]
    return sorted({p.resolve() for p in tracked if any(matches(p.relative_to(root).as_posix(), g) for g in globs)})


def csv_blocks(path):
    block, start = None, 0
    for n, line in enumerate(path.read_text().splitlines(), 1):
        m = FENCE.match(line.strip())
        if m and block is None:
            block, start = ([] if m.group(1) == "csv" else False), n
        elif m:
            if block:
                yield start, block
            block = None
        elif block is not False and block is not None:
            block.append(line.strip())


def check(root):
    root = Path(root).resolve()
    cfg = settings(root)
    reached, fails = walk(root, cfg)
    wanted = [p for p in indexed(root, cfg["files"]) if not disregarded(p, root, cfg)]
    for path in wanted:
        depth = reached.get(path)
        if depth is None or depth > cfg["depth"]:
            where = "unreached" if depth is None else f"{depth} links deep"
            fails.append((str(path.relative_to(root)), f"{where} from {cfg['root']} (max {cfg['depth']})"))
    for path in sorted(reached):
        for start, rows in csv_blocks(path):
            parsed = list(csv.reader(io.StringIO("\n".join(rows)), skipinitialspace=True))
            width = len(parsed[0]) if parsed else 0
            for i, row in enumerate(parsed[1:], 1):
                if len(row) != width:
                    fails.append((f"{path.relative_to(root)}:{start + i + 1}", f"csv row has {len(row)} cells, header has {width}"))
    terms = set()
    gloss = root / cfg["glossary"]
    if gloss.is_file():
        terms = {t.lower() for t in re.findall(r"^\*\*([^*]+)\*\*", gloss.read_text(), re.M)}
    words = root / cfg["words"] if cfg["words"] else None
    rows = list(csv.DictReader(io.StringIO(words.read_text()))) if words and words.is_file() else []
    if cfg["words"] and not rows:
        fails.append((cfg["words"], "no leading words declared"))
    for row in rows:
        path = root / row["file"]
        if disregarded(path.resolve(), root, cfg):
            continue
        if not path.is_file():
            fails.append((cfg["words"], f"{row['file']} does not exist"))
            continue
        front, body = split_front(path.read_text())
        window = row["window"]
        text = front.get("description", "") if window == "description" else "\n".join(body[: int(window.split(":")[1])])
        if not re.search(rf"\b{re.escape(row['word'])}\b", text, re.I):
            fails.append((row["file"], f"leading word '{row['word']}' missing from its {window}"))
        if row.get("kind") == "term" and row["word"].lower() not in terms:
            fails.append((cfg["words"], f"'{row['word']}' is not a {cfg['glossary']} term"))
    if cfg["cover"] and rows:
        declared = {r["file"] for r in rows}
        for path in wanted:
            if str(path.relative_to(root)) not in declared:
                fails.append((str(path.relative_to(root)), "declares no leading word"))
    for pattern, cap in cfg["max_lines"].items():
        for path in indexed(root, [pattern]):
            count = len(path.read_text().splitlines())
            if count > cap:
                fails.append((str(path.relative_to(root)), f"{count} lines, cap {cap}"))
    return fails, {"reached": len(reached), "indexed": len(wanted), "words": len(rows)}, reached


def tree(root, reached):
    for path, depth in sorted(reached.items(), key=lambda kv: (kv[1], str(kv[0]))):
        print(f"{'  ' * depth}{path.relative_to(root)}")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Test leading words and the index tree; exit 1 when broken.")
    parser.add_argument("--root", default=".", help="the project root (default: the current directory)")
    parser.add_argument("--json", action="store_true", help="print the verdict as JSON")
    parser.add_argument("--tree", action="store_true", help="print the index tree, by depth")
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()
    fails, facts, reached = check(root)
    if args.json:
        print(json.dumps({"ok": not fails, **facts, "fails": [{"where": w, "what": m} for w, m in fails]}, indent=2))
        return 1 if fails else 0
    if args.tree:
        tree(root, reached)
    for where, what in fails:
        print(f"FAIL: {where}: {what}")
    print(f"{'ok' if not fails else 'broken'}: {facts['reached']} file(s) reached, "
          f"{facts['indexed']} indexed, {facts['words']} leading word(s)")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
