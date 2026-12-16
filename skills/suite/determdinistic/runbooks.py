#!/usr/bin/env python3
"""runbooks: read the suite runbooks (SOURCES) and write them safely. The editor (editor.py), its commands
(runbooks_cmd.py) and the agent server (runbooks_mcp.py) share this. Run it to open the editor.
"""
import contextlib
import csv
import fcntl
import hashlib
import importlib.util
import io
import os
import re
import sys
import threading
from pathlib import Path

SOURCES = ["skills/suite/babysitting/[!p]*.md", "skills/suite/babysitting/personalities.md", "skills/suite/fat/*.md",
           "skills/suite/domain-snob/*.md", "skills/sketch/project.md", "skills/build/implement.md",
           "skills/ship/ship-and-land.md", "skills/check/observe.md", "skills/fix/facepalms.md", "skills/fix/fix-helper.md",
           "skills/kit/kit-helper.md"]
HERE = Path(__file__).resolve().parent
VENDOR = HERE / "vendor" / "blockly"
FENCE = re.compile(r"^```(\w*)\s*$")
TRIGGER = re.compile(r"^\W*Trigger\W*:?\W*(.*)$", re.I)
DONE = re.compile(r"^\W*Done when\b\W*(.*)$", re.I)
LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
REQUIRED = ("trigger", "mission", "done")


def _determdinistic():
    spec = importlib.util.spec_from_file_location("determdinistic_fields", HERE / "determdinistic.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def method_fields(raw):
    """{method heading line: {key: value}}: the `- Key: value` bullets determdinistic reads under each heading, in file order."""
    found = _determdinistic().audit(raw)[0]  # (report, normalized text)
    return {s["line"]: {k: " ".join(str(v).split()) for k, v in (s.get("values") or {}).items()} for s in found["sections"] if s.get("line")}


def slug(text):
    return re.sub(r"\s+", "-", re.sub(r"[^\w\s-]", "", text.lower()).strip())


def parse(path, rel):
    """{file, slug, title, raw, methods: [{name, slug, line, trigger, mission, done, gates, csvs, links, missing}]}"""
    raw = path.read_text()
    title, methods, cur, fence = "", [], None, None
    for number, line in enumerate(raw.splitlines(), 1):
        if fence is not None:
            if line.strip() == "```":
                if cur is not None:
                    cur["fences"].append((fence[0], "\n".join(fence[1]), fence[2]))
                fence = None
            else:
                fence[1].append(line)
            continue
        opened = FENCE.match(line)
        if opened:
            fence = (opened.group(1).lower(), [], number)
        elif line.startswith("# ") and not title:
            title = line[2:].strip()
        elif line.startswith("## "):
            cur = {"name": line[3:].strip(), "slug": slug(line[3:]), "line": number, "fences": [], "prose": []}
            methods.append(cur)
        elif cur is not None:
            cur["prose"].append(line)
    for m in methods:
        prose, fences = m.pop("prose"), m.pop("fences")
        m["trigger"] = next((t.group(1).strip() for l in prose if (t := TRIGGER.match(l))), "")
        m["done"] = next((d.group(1).strip() for l in prose if (d := DONE.match(l))), "")
        body = [l for l in prose if l.strip() and not TRIGGER.match(l) and not DONE.match(l) and not l.lstrip().startswith(("|", "-", "*", "#", ">"))]
        m["mission"] = body[0].strip() if body else ""
        m["links"] = sorted({(t, u) for l in prose for t, u in LINK.findall(l)})
        m["words"] = sum(len(l.split()) for l in prose)
        m["prose_text"] = "\n".join(prose).strip()
        m["gates"] = [(b, n) for lang, b, n in fences if lang == "python"]
        m["csvs"] = [(b, n) for lang, b, n in fences if lang == "csv"]
        m["flows"] = [(b, n) for lang, b, n in fences if lang == "mermaid"]
        m["missing"] = [p for p in REQUIRED if not m[p]]
    fields = method_fields(raw)
    for m in methods:
        m["fields"] = fields.get(m["line"], {})
    return {"file": rel, "slug": slug(Path(rel).stem), "title": title or rel, "raw": raw, "methods": methods}


def sources(root, globs=None):
    return sorted(p for g in (globs or SOURCES) for p in Path(root).glob(g) if p.is_file())


def target_key(url, known):
    """The node key a link to a sibling suite runbook points at (`shots.md#cold-shot`, or `shots.md`: its first method), else
    empty: external links, links outside the runbooks and links to a method that does not exist stay text. known = [key]."""
    if url.startswith(("http:", "https:", "//", "mailto:")):
        return ""
    name, _, frag = url.partition("#")
    if not name.endswith(".md"):
        return ""
    base = slug(Path(name).stem)
    key = f"{base}--{frag}" if frag else next((k for k in known if k.startswith(f"{base}--")), "")
    return key if key in known else ""
MAX_VALUE = 8000
LAYOUT = ".harness/runbooks.layout.csv"


def read_layout(root):
    """Where each runbook sits, and which runbooks are the loop (`flow`), declared in .harness/runbooks.layout.csv. The hand-offs between
    the loop runbooks are drawn as arrows; nothing else is painted. Rows with a bad kind or a non-number place are skipped."""
    path = Path(root) / LAYOUT
    out = {"pos": {}, "flow": [], "shapes": [], "cards": {}, "colors": {}, "styles": {}}
    styles = Path(root) / ".harness/styles.csv"
    if styles.is_file():
        out["styles"] = {r["name"]: r["value"] for r in csv.DictReader(io.StringIO(styles.read_text()))}
    if not path.is_file():
        return out
    for r in csv.DictReader(io.StringIO(path.read_text())):
        if r.get("kind") == "color" and r.get("key"):
            out["colors"][r["key"]] = r.get("label") or ""
            continue
        try:
            x, y = int(r["x"]), int(r["y"])
            if r["kind"] in ("section", "note", "ink") and r["key"]:
                out["shapes"].append({"id": r["key"], "kind": r["kind"], "x": x, "y": y, "w": int(r["w"] or 0), "h": int(r["h"] or 0), "label": r["label"] or ""})
            elif r["kind"] == "card" and r["key"]:
                out["cards"][r["key"]] = [x, y]
            elif r["kind"] == "runbook" and r["key"]:
                out["pos"][r["key"]] = [x, y]
                if r["flow"] == "yes":
                    out["flow"].append(r["key"])
        except (TypeError, ValueError, KeyError):
            continue
    return out


def atomic_write(path, text):
    """Write beside the file, then rename over it: a reader or a crash sees the old text or the new, never half."""
    tmp = Path(f"{path}.{os.getpid()}.{threading.get_ident()}.tmp")  # two threads share a pid
    tmp.write_text(text)
    os.replace(tmp, path)


def rev(path):
    """The content hash a writer reads and sends back; a write on any other hash is stale."""
    try:
        return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:12]
    except OSError:
        return ""


@contextlib.contextmanager
def locked(root, rels):
    """One lock per runbook file, taken in name order: edits to different runbooks never wait for each other."""
    with contextlib.ExitStack() as stack:
        for rel in sorted(rels):
            lock = Path(root) / ".harness" / ".locks" / (rel.replace("/", "__") + ".lock")
            lock.parent.mkdir(parents=True, exist_ok=True)
            f = stack.enter_context(open(lock, "w"))
            fcntl.flock(f, fcntl.LOCK_EX)
        yield


if __name__ == "__main__":
    sys.path.insert(0, str(HERE))
    import editor

    editor.main([a for a in sys.argv[1:] if a != "--serve"])
