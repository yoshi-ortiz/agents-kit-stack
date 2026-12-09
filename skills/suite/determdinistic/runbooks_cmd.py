"""The edit commands of the runbook editor, shared by the map (POST /cmd) and by agents (runbooks_mcp.py).

run(root, name, args, base) plans the whole new text of every file it touches, checks it, then writes all of it or none.
Every write is one undo step, in the history of the actor who made it: the page and agents never undo each other.
"""
import ast
import csv
import difflib
import io
import json
import re
import time
from pathlib import Path

import runbooks as rb

SUITE = "skills/suite"
LAYOUT_HEAD = ["kind", "key", "x", "y", "w", "h", "label", "flow"]
UNDO = "rail/.locks/undo.json"
BEHAVIORS = "context/behaviors.csv"
FENCE_OF = {"recipe": "python", "prompt": "csv", "flow": "mermaid"}


class Refused(Exception):
    pass


class Files:
    """The planned state: reads come from the plan first, so several changes to one file compose."""

    def __init__(self, root):
        self.root, self.plan = Path(root), {}

    def read(self, rel):
        if rel in self.plan:
            return self.plan[rel]
        p = self.root / rel
        return p.read_text() if p.is_file() else None

    def write(self, rel, text):
        self.plan[rel] = text

    def runbooks(self):
        names = {p.relative_to(self.root).as_posix() for p in (self.root / SUITE).glob("*.md")} | set(self.plan)
        return sorted(n for n in names if n.startswith(SUITE + "/") and n.endswith(".md") and self.read(n) is not None)

    def documents(self):
        """Everything that may link to a runbook method."""
        found = {p.relative_to(self.root).as_posix() for pat in ("*.md", "context/*.md", "skills/**/*.md") for p in self.root.glob(pat)}
        return sorted(n for n in found | set(self.plan) if n.endswith(".md") and self.read(n) is not None)


def sections(text):
    """[(slug, name, start, end)] line ranges of each `## ` method; headings inside a fence do not count."""
    lines, out, fence = text.split("\n"), [], False
    for i, line in enumerate(lines):
        if line.startswith("```"):
            fence = not fence
        elif not fence and re.match(r"^#{1,2} ", line):
            if out and out[-1][3] is None:
                out[-1][3] = i
            if line.startswith("## "):
                out.append([rb.slug(line[3:]), line[3:].strip(), i, None])
    if out and out[-1][3] is None:
        out[-1][3] = len(lines)
    return out


def find_runbook(f, key):
    rel = next((r for r in f.runbooks() if rb.slug(Path(r).stem) == key), None)
    if not rel:
        raise Refused(f"no runbook {key}")
    return rel


def find_method(f, key):
    book, _, name = key.partition("--")
    rel = find_runbook(f, book)
    hit = [s for s in sections(f.read(rel)) if s[0] == name]
    if len(hit) != 1:
        raise Refused(f"no single method {key}")
    return rel, hit[0]


def clean_name(name):
    """Anything a heading and a link can hold. The file and anchor come from the slug, which keeps only letters, digits and dashes."""
    name = " ".join(str(name).split(" ")).strip()
    if not name or len(name) > 80 or re.search(r"[\n\r\[\]`]|\.\./", name) or not rb.slug(name):
        raise Refused("a name is one line with a letter or digit, without [ ] or `")
    return name


def tidy(lines):
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).rstrip("\n") + "\n"


def links_at(doc, line):
    """[(match, target file, anchor)] for markdown links in `line`, targets resolved from the document's folder."""
    out = []
    for m in rb.LINK.finditer(line):
        path, _, anchor = m.group(2).partition("#")
        if "://" in path:
            continue
        parts = []
        for part in (Path(doc).parent / path if path else Path(doc)).parts:
            if part == "..":
                parts and parts.pop()
            else:
                parts.append(part)
        out.append((m, "/".join(parts), anchor))
    return out


def relative(doc, target, anchor):
    import os
    path = os.path.relpath(target, Path(doc).parent.as_posix() or ".")
    return f"{path}#{anchor}"


def retarget_links(f, old_rel, old_slug, new_rel, new_slug):
    for doc in f.documents():
        lines, changed = f.read(doc).split("\n"), False
        for i, line in enumerate(lines):
            for m, target, anchor in reversed(links_at(doc, line)):
                if target == old_rel and anchor == old_slug:
                    line = line[:m.start(2)] + relative(doc, new_rel, new_slug) + line[m.end(2):]
                    changed = True
            lines[i] = line
        if changed:
            f.write(doc, "\n".join(lines))


def drop_links(f, rel, anchor=None, skip=()):
    """Remove generated `Hands to [x](…)` lines pointing at a method (or at any method of a file); refuse on any other link."""
    for doc in f.documents():
        if doc == rel and anchor is None:
            continue
        lines, keep, changed = f.read(doc).split("\n"), [], False
        for i, line in enumerate(lines):
            hit = [1 for _, t, a in links_at(doc, line) if t == rel and (anchor is None or a == anchor)]
            if hit and (doc, i) not in skip:
                if re.match(r"^Hands to \[[^\]]+\]\([^)]+\)\.\s*$", line):
                    changed = True
                    continue
                raise Refused(f"{doc} line {i + 1} links to it in a sentence; edit that line first")
            keep.append(line)
        if changed:
            f.write(doc, tidy(keep))


# commands: each takes the planned files and its arguments

def create_runbook(f, title):
    title = clean_name(title)
    rel = f"{SUITE}/{rb.slug(title)}.md"
    if f.read(rel) is not None:
        raise Refused(f"{rel} already exists")
    f.write(rel, f"# {title}\n")


def rename_runbook(f, runbook, title):
    rel, title = find_runbook(f, runbook), clean_name(title)
    lines = f.read(rel).split("\n")
    at = next((i for i, l in enumerate(lines) if l.startswith("# ")), None)
    lines[at if at is not None else 0:(at + 1) if at is not None else 0] = [f"# {title}"]
    f.write(rel, "\n".join(lines))


def delete_runbook(f, runbook):
    rel = find_runbook(f, runbook)
    drop_links(f, rel)
    for doc in f.documents():
        if doc != rel and any(t == rel for line in f.read(doc).split("\n") for _, t, _ in links_at(doc, line)):
            raise Refused(f"{doc} still links to {rel}")
    for name, *_ in sections(f.read(rel)):
        rekey(f, f"{runbook}--{name}", "")
    f.write(rel, None)
    rekey(f, "r:" + runbook, "")
    if f.read(rb.LAYOUT):
        write_layout(f, [r for r in layout_rows(f) if not (r["kind"] == "runbook" and r["key"] == runbook)])


def create_method(f, runbook, name):
    rel, name = find_runbook(f, runbook), clean_name(name)
    if any(s[0] == rb.slug(name) for s in sections(f.read(rel))):
        raise Refused(f"{runbook} already has a method named {name}")
    f.write(rel, f.read(rel).rstrip("\n") + f"\n\n## {name}\n\nTrigger:\n\nDone when\n")


def rename_method(f, method, name):
    rel, (old, _, start, _) = find_method(f, method)
    name = clean_name(name)
    new = rb.slug(name)
    if new != old and any(s[0] == new for s in sections(f.read(rel))):
        raise Refused(f"a method named {name} is already there")
    lines = f.read(rel).split("\n")
    lines[start] = f"## {name}"
    f.write(rel, "\n".join(lines))
    if new != old:
        retarget_links(f, rel, old, rel, new)
    rekey(f, method, f"{method.partition('--')[0]}--{new}")


def delete_method(f, method):
    rel, (slug, _, start, end) = find_method(f, method)
    drop_links(f, rel, slug, skip={(rel, i) for i in range(start, end)})
    _, (_, _, start, end) = find_method(f, method)
    lines = f.read(rel).split("\n")
    f.write(rel, tidy(lines[:start] + lines[end:]))
    rekey(f, method, "")


def move_method(f, method, runbook, after=""):
    """Put a method into `runbook`, after the method `after` (its key), or first when `after` is empty."""
    src, (slug, _, start, end) = find_method(f, method)
    dst = find_runbook(f, runbook)
    if after == method:
        return
    if src != dst and any(s[0] == slug for s in sections(f.read(dst))):
        raise Refused(f"{runbook} already has a method with that name")
    lines = f.read(src).split("\n")
    block = lines[start:end]
    f.write(src, tidy(lines[:start] + lines[end:]))
    if src != dst:  # relative links inside the moved text keep pointing where they did
        for i, line in enumerate(block):
            for m, target, anchor in reversed(links_at(src, line)):
                if anchor:
                    line = line[:m.start(2)] + relative(dst, target, anchor) + line[m.end(2):]
            block[i] = line
    lines = f.read(dst).rstrip("\n").split("\n")
    have = sections("\n".join(lines))
    if after:
        hit = [s for s in have if s[0] == after.partition("--")[2]]
        if not hit:
            raise Refused(f"no method {after} in {runbook}")
        at = hit[0][3]
    else:
        at = have[0][2] if have else len(lines)
    f.write(dst, tidy(lines[:at] + [""] + block + [""] + lines[at:]))
    if src != dst:
        retarget_links(f, src, slug, dst, slug)
        rekey(f, method, f"{runbook}--{slug}")


def body(f, method):
    rel, (_, _, start, end) = find_method(f, method)
    lines = f.read(rel).split("\n")
    return rel, lines, start, end


def set_noul(f, method, field, value):
    if field not in ("Trigger", "Done when"):
        raise Refused("field is Trigger or Done when")
    value = str(value).strip()
    if "\n" in value or len(value) > 600:
        raise Refused("a noul is one line")
    rel, lines, start, end = body(f, method)
    pattern = rb.TRIGGER if field == "Trigger" else rb.DONE
    new = (f"Trigger: {value}" if field == "Trigger" else f"Done when {value}").rstrip()
    fence, at = False, None
    for i in range(start + 1, end):
        if lines[i].startswith("```"):
            fence = not fence
        elif not fence and pattern.match(lines[i]):
            at = i
            break
    if at is None:
        pos = start + 1 if field == "Trigger" else end
        lines[pos:pos] = ["", new, ""]
    else:
        stop = at + 1
        while stop < end and lines[stop].strip() and not lines[stop].startswith(("```", "Hands to", "Trigger", "Done when", "- ")):
            stop += 1  # a wrapped noul runs to the blank line
        lines[at:stop] = [new]
    f.write(rel, tidy(lines))


def set_section(f, method, kind, value):
    value = str(value).strip("\n")
    if len(value) > rb.MAX_VALUE:
        raise Refused("too long")
    rel, lines, start, end = body(f, method)
    if kind == "text":
        if "```" in value or re.search(r"(?m)^#{1,2} ", value):
            raise Refused("prose holds no fence and no heading")
        keep, fence, skipping, at = [], False, False, None
        for line in lines[start + 1:end]:
            if line.startswith("```"):
                fence = not fence
                keep.append(line)
                continue
            structural = fence or rb.TRIGGER.match(line) or rb.DONE.match(line) or line.startswith(("Hands to", "Helper", "- ", "|", "###", ">"))
            skipping = bool(line.strip()) and (structural and not fence or skipping and not structural)
            if structural or skipping or not line.strip():
                keep.append(line)
            elif at is None:
                at = len(keep)
        value = "\n\n".join(p for p in re.split(r"\n\s*\n", value) if not (rb.TRIGGER.match(p.split("\n")[0]) or rb.DONE.match(p.split("\n")[0]) or p.startswith(("Hands to", "Helper")))).strip()
        if at is None:
            at = next((i + 2 for i, l in enumerate(keep) if rb.TRIGGER.match(l)), 0)
        keep[at:at] = ["", value, ""]
        lines[start + 1:end] = keep
    elif kind in FENCE_OF:
        lang = FENCE_OF[kind]
        if kind == "recipe":
            try:
                ast.parse(value)
            except SyntaxError as e:
                raise Refused(f"not Python: {e.msg} (line {e.lineno})")
        if kind == "prompt" and len({len(c) for c in csv.reader(io.StringIO(value)) if c}) > 1:
            raise Refused("not a csv table: rows have different widths")
        if re.search(r"(?m)^```", value):
            raise Refused("a fence cannot hold a fence")
        opens = [i for i in range(start, end) if lines[i].strip() == "```" + lang]
        if len(opens) > 1:
            raise Refused(f"this method has {len(opens)} {lang} fences; edit the file")
        block = ["```" + lang, *value.split("\n"), "```"] if value else []
        if opens:
            close = next(i for i in range(opens[0] + 1, end) if lines[i].strip() == "```")
            lines[opens[0]:close + 1] = block
        elif block:
            at = next((i for i in range(start, end) if rb.DONE.match(lines[i])), end)
            lines[at:at] = ["", *block, ""]
    else:
        raise Refused("kind is text, recipe, prompt or flow")
    f.write(rel, tidy(lines))


def link(f, method, to):
    if method == to:
        raise Refused("a method does not hand off to itself")
    trel, (tslug, tname, _, _) = find_method(f, to)
    rel, lines, start, end = body(f, method)
    if any(t == trel and a == tslug for i in range(start, end) for _, t, a in links_at(rel, lines[i])):
        return
    at = max(i for i in range(start, end) if lines[i].strip()) + 1
    lines[at:at] = ["", f"Hands to [{tname}]({relative(rel, trel, tslug)})."]
    f.write(rel, tidy(lines))


def unlink(f, method, to):
    trel, (tslug, _, _, _) = find_method(f, to)
    rel, lines, start, end = body(f, method)
    hits = [i for i in range(start, end) if any(t == trel and a == tslug for _, t, a in links_at(rel, lines[i]))]
    if not hits:
        raise Refused("no such hand-off")
    if not all(lines[i].startswith(("Hands to", "Helper")) for i in hits):
        raise Refused("the hand-off is written inside a sentence; edit that line")
    for i in reversed(hits):
        parts = [m for m, t, a in links_at(rel, lines[i]) if not (t == trel and a == tslug)]
        if parts:
            lines[i] = "Hands to " + ", ".join(p.group(0) for p in parts) + "."
        else:
            del lines[i]
    f.write(rel, tidy(lines))


def retarget(f, method, old, to):
    unlink(f, method, old)
    link(f, method, to)


def place(f, items):
    """Layout only: where cards sit and which zone they belong to. x None forgets the position."""
    text = f.read(rb.LAYOUT) or ",".join(LAYOUT_HEAD) + "\n"
    rows = list(csv.DictReader(io.StringIO(text)))
    for it in items:
        key = it["runbook"]
        find_runbook(f, key)
        row = next((r for r in rows if r["key"] == key and r["kind"] == "runbook"), None)
        if it.get("x") is None:
            rows = [r for r in rows if r["key"] != key or r["kind"] != "runbook" or r.get("flow") == "yes"]
            continue
        if row is None:
            row = dict.fromkeys(LAYOUT_HEAD, "") | {"kind": "runbook", "key": key}
            rows.append(row)
        row["x"], row["y"] = int(it["x"]), int(it["y"])
    write_layout(f, rows)


def layout_rows(f):
    return list(csv.DictReader(io.StringIO(f.read(rb.LAYOUT) or ",".join(LAYOUT_HEAD) + "\n")))


def write_layout(f, rows):
    out = io.StringIO()
    w = csv.DictWriter(out, LAYOUT_HEAD, lineterminator="\n", extrasaction="ignore")
    w.writeheader()
    w.writerows(rows)
    f.write(rb.LAYOUT, out.getvalue())


def put_shape(f, id, kind, x, y, w=0, h=0, label=""):
    """A drawing on the board: a section rectangle, a sticky note or an ink stroke. Never part of a runbook."""
    label = str(label)
    if kind not in ("section", "note", "ink") or not re.match(r"^[\w-]{1,40}$", str(id)):
        raise Refused("kind is section, note or ink")
    if "\n" in label or "\r" in label or len(label) > (6000 if kind == "ink" else 200):
        raise Refused("a label is one short line")
    if kind == "ink" and not re.match(r"^-?\d+( -?\d+)+$", label):
        raise Refused("ink is a list of numbers")
    rows = [r for r in layout_rows(f) if not (r["key"] == id and r["kind"] not in ("runbook", "card"))]
    rows.append({"kind": kind, "key": id, "x": int(x), "y": int(y), "w": int(w), "h": int(h), "label": label, "flow": ""})
    write_layout(f, rows)


def delete_shape(f, id):
    rows = layout_rows(f)
    keep = [r for r in rows if not (r["key"] == id and r["kind"] != "runbook")]
    if len(keep) == len(rows):
        raise Refused("no such shape")
    write_layout(f, [r for r in keep if not (r["kind"] == "color" and r["key"] == "shape:" + id)])


def behavior_rows(f):
    text = f.read(BEHAVIORS)
    reader = csv.DictReader(io.StringIO(text or ""))
    return list(reader), reader.fieldnames


def write_behaviors(f, rows, head):
    out = io.StringIO()
    w = csv.DictWriter(out, head, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    f.write(BEHAVIORS, out.getvalue())


MOVES = "context/comments/moves.jsonl"


def rekey(f, old, new):
    """The one place that follows a key: what pointed at `old` now points at `new`, or is dropped when `new` is empty.
    Keys: a method `book--method`, a card heading, `block:id`, `domain:craft`, `r:runbook`, `shape:id`."""
    if old == new:
        return
    short = old.removeprefix("block:")
    for table, column in (("behaviors", "method"), ("blocks", "to")):
        text = f.read(f"context/{table}.csv")
        if not text:
            continue
        reader = csv.DictReader(io.StringIO(text))
        rows, changed = list(reader), False
        for r in rows:
            have = (r.get(column) or "").split()
            if short in have:
                r[column], changed = " ".join(x for x in (new.removeprefix("block:") if t == short else t for t in have) if x), True
        if changed:
            write_table(f, table, rows, reader.fieldnames)
    if f.read(rb.LAYOUT):
        keys = {("card", old): new, ("color", old): new, ("color", "card:" + old): new and "card:" + new}
        rows = layout_rows(f)
        if any((r["kind"], r["key"]) in keys for r in rows):
            write_layout(f, [r if (r["kind"], r["key"]) not in keys else {**r, "key": keys[r["kind"], r["key"]]} for r in rows
                             if (r["kind"], r["key"]) not in keys or keys[r["kind"], r["key"]]])
    root = f.root / "context/comments"
    if new and root.is_dir() and any(old in p.read_text() for p in root.glob("*.jsonl")):  # comments are append-only: record the move
        f.write(MOVES, (f.read(MOVES) or "") + json.dumps({"moves": old, "to": new, "ts": time.time()}) + "\n")


def set_behavior(f, id, field, value):
    """The rule's words and its edge to a method. Evidence (sensor, log) is not editable here: it is what proves the rule."""
    value = str(value).strip()
    if field not in ("outcome", "when", "then", "method"):
        raise Refused("field is outcome, when, then or method")
    if "\n" in value or len(value) > 200 or (field != "method" and not value):
        raise Refused("one short line")
    if field == "method" and value:
        find_method(f, value)
    rows, head = behavior_rows(f)
    row = next((r for r in rows if r["id"] == id), None)
    if row is None:
        raise Refused(f"no editable behavior {id}")
    row[field] = value
    write_behaviors(f, rows, head)


# the graph's tables: the column that names a row, and the columns a person or agent may write
TABLES = {"behaviors": ("id", ("outcome", "when", "then", "method")), "domains": ("craft", ("sector", "craft", "convention", "manifests")),
          "team": ("role", ("label", "under", "place", "rules")), "blocks": ("id", ("name", "kind", "text", "to"))}
BLOCKS = ("entity", "noul", "spec", "gate")


def table_rows(f, table):
    if table not in TABLES:
        raise Refused("table is behaviors, domains, team or blocks")
    reader = csv.DictReader(io.StringIO(f.read(f"context/{table}.csv") or ""))
    return list(reader), reader.fieldnames


def write_table(f, table, rows, head):
    out = io.StringIO()
    w = csv.DictWriter(out, head, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    f.write(f"context/{table}.csv", out.getvalue())


def one_line(value):
    value = str(value).strip()
    if "\n" in value or "\r" in value or len(value) > 200:
        raise Refused("one short line")
    return value


def edit_row(f, table, key, field, value):
    if table == "behaviors":
        return set_behavior(f, key, field, value)
    rows, head = table_rows(f, table)
    name, editable = TABLES[table]
    row = next((r for r in rows if r[name] == key), None)
    if row is None or field not in editable:
        raise Refused("no such row or field")
    value = one_line(value)
    if field == name and (not value or any(r[name] == value for r in rows if r is not row)):
        raise Refused("that name is empty or taken")
    row[field] = value
    if field not in head:
        head = [head[0], field, *head[1:]]
    write_table(f, table, rows, head)
    if table == "domains" and field == "craft":
        rekey(f, "domain:" + key, "domain:" + value)
    if table == "domains" and field == "sector":
        drop_empty_groups(f)


def drop_empty_groups(f):
    """A heading nothing belongs to leaves no home line, place or color behind; a new one gets its home line."""
    import behaviors
    used, homes = set(behaviors.KIT_GROUPS), {}
    for table, column in (("behaviors", "group"), ("domains", "sector")):
        used |= {r[column] for r in csv.DictReader(io.StringIO(f.read(f"context/{table}.csv") or ""))}
    reader = csv.DictReader(io.StringIO(f.read("context/architecture.csv") or ""))
    rows = list(reader)
    if not rows:
        return
    homes = {r["group"]: r["home"] for r in rows}
    gone = [r["group"] for r in rows if r["group"] != "Team" and r["group"] not in used]
    domains = {r["sector"] for r in csv.DictReader(io.StringIO(f.read("context/domains.csv") or ""))}
    new = [{"group": g, "home": next((homes[s] for s in domains if s in homes), "Kit") if g in domains else "Fix"} for g in sorted(used - set(homes))]
    if gone or new:
        write_table(f, "architecture", [r for r in rows if r["group"] not in gone] + new, reader.fieldnames)
    for g in gone:
        rekey(f, g, "")
        rekey(f, "card:" + g, "")


def add_row(f, table, key, group=""):
    rows, head = table_rows(f, table)
    name, _ = TABLES[table]
    key = one_line(key)
    if not head or not key or any(r[name] == key for r in rows):
        raise Refused("that name is empty or taken")
    row = dict.fromkeys(head, "") | {name: key}
    if table == "behaviors":
        row |= {"group": group or "Behavioral learning", "outcome": key.replace("-", "_"), "when": "when_this", "then": "do_that"}
    if table == "domains":
        row["sector"] = group or "Research"
    if table == "team":
        row |= {"under": "CTO", "place": "main"}
    write_table(f, table, rows + [row], head)


def delete_row(f, table, key):
    rows, head = table_rows(f, table)
    keep = [r for r in rows if r[TABLES[table][0]] != key]
    if len(keep) == len(rows):
        raise Refused("no such row")
    write_table(f, table, keep, head)
    if table == "blocks":  # its wires, place and color go with it
        rekey(f, "block:" + key, "")
    else:
        drop_empty_groups(f)


def add_block(f, id, kind, x, y):
    """An empty flow block and where it was dropped, as one undo step."""
    rows, head = table_rows(f, "blocks")
    if kind not in BLOCKS or not re.match(r"^[\w-]{1,40}$", str(id)) or any(r["id"] == id for r in rows):
        raise Refused("a block is an entity, noul, spec or gate")
    write_table(f, "blocks", rows + [{"id": id, "kind": kind, "name": f"New {kind}", "text": "", "to": ""}], head or ["id", "kind", "name", "text", "to"])
    place_card(f, "block:" + id, x, y)


def wire(f, id, to):
    """Connect a block to a block or a method; wiring the same pair again removes it."""
    rows, head = table_rows(f, "blocks")
    row = next((r for r in rows if r["id"] == id), None)
    if row is None or id == to:
        raise Refused("no such block")
    if "--" in to:
        find_method(f, to)
    elif not any(r["id"] == to for r in rows):
        raise Refused("a block connects to a block or a method")
    have = row["to"].split()
    row["to"] = " ".join([t for t in have if t != to] if to in have else have + [to])
    write_table(f, "blocks", rows, head)


STYLES = "rail/styles.csv"
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")


def style_rows(f):
    return list(csv.DictReader(io.StringIO(f.read(STYLES) or "")))


def set_color(f, target, value):
    """A style name, a free #rrggbb, or empty for none. Board only."""
    target, value = one_line(target), one_line(value)
    if value and not HEX.match(value) and not any(r["name"] == value for r in style_rows(f)):
        raise Refused("a color is a style name or #rrggbb")
    rows = [r for r in layout_rows(f) if not (r["kind"] == "color" and r["key"] == target)]
    if value:
        rows.append({"kind": "color", "key": target, "label": value})
    write_layout(f, rows)


def set_style(f, name, value):
    if not re.match(r"^[\w -]{1,30}$", str(name)) or not HEX.match(str(value)):
        raise Refused("a style is a short name and #rrggbb")
    rows = [r for r in style_rows(f) if r["name"] != name]
    at = next((i for i, r in enumerate(style_rows(f)) if r["name"] == name), len(rows))
    rows.insert(at, {"name": name, "value": value.lower()})
    out = io.StringIO()
    w = csv.DictWriter(out, ["name", "value"], lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    f.write(STYLES, out.getvalue())


def prune(f):
    """Drop board rows that point at nothing (left by older deletes)."""
    import refs
    gone = [d for d in refs.dangling(f.root) if d.startswith(("position of ", "color of "))]
    keys = {("card" if d.startswith("position") else "color", d.split(" of ", 1)[1]) for d in gone}
    write_layout(f, [r for r in layout_rows(f) if (r["kind"], r["key"]) not in keys])


def apply_cast(f, cast):
    """Rename the team from one column of context/casts.csv. Identities, rules and gates do not change."""
    names = {r["role"]: r.get(cast) for r in csv.DictReader(io.StringIO(f.read("context/casts.csv") or ""))}
    rows, head = table_rows(f, "team")
    if not names or all(v is None for v in names.values()):
        raise Refused("no such cast")
    write_table(f, "team", [{**r, "label": names.get(r["role"]) or ""} for r in rows], head)


def arrange(f, sections=(), runbooks=(), cards=(), shapes=()):
    """A whole new arrangement of the board, as one undo step."""
    for s in sections:
        resize_section(f, s["id"], s["x"], s["y"], s["w"], s["h"])
    if runbooks:
        place(f, list(runbooks))
    for c in cards:
        place_card(f, c["card"], c["x"], c.get("y", 0))
    for s in shapes:
        put_shape(f, **s)


def batch(f, steps):
    """Several commands planned together: all of them or none, and one Undo."""
    if not steps or len(steps) > 200:
        raise Refused("a batch is 1 to 200 commands")
    for name, args in steps:
        if name == "batch" or name not in COMMANDS:
            raise Refused(f"unknown command {name}")
        COMMANDS[name](f, **args)


def section_row(f, id):
    row = next((r for r in layout_rows(f) if r["kind"] == "section" and r["key"] == id), None)
    if row is None:
        raise Refused("no such section")
    return row


def resize_section(f, id, x, y, w, h, pins=()):
    """A new box for a section, and the places of the cards it held, so they do not shift: one undo step."""
    put_shape(f, id, "section", x, y, w, h, section_row(f, id)["label"])
    for p in pins:
        place_card(f, p["card"], p["x"], p["y"])


def rename_section(f, id, label):
    """A section's name is also the home its cards look for."""
    row, label = section_row(f, id), one_line(label)
    if not label:
        raise Refused("a section needs a name")
    put_shape(f, id, "section", row["x"], row["y"], row["w"], row["h"], label)
    reader = csv.DictReader(io.StringIO(f.read("context/architecture.csv") or ""))
    rows = list(reader)
    if any(r["home"] == row["label"] for r in rows):
        write_table(f, "architecture", [{**r, "home": label} if r["home"] == row["label"] else r for r in rows], reader.fieldnames)


def rename_group(f, group, name):
    """A card heading: the sector of its crafts or the group of its behaviors, and its home line. The `Fix pits: ` prefix stays."""
    name = one_line(name)
    if not name:
        raise Refused("a heading needs a name")
    new = group[:group.index(": ") + 2] + name if ": " in group else name
    found = False
    for table, column in (("behaviors", "group"), ("domains", "sector"), ("architecture", "group")):
        reader = csv.DictReader(io.StringIO(f.read(f"context/{table}.csv") or ""))
        rows = list(reader)
        if any(r[column] == group for r in rows):
            found = True
            write_table(f, table, [{**r, column: new} if r[column] == group else r for r in rows], reader.fieldnames)
    if not found:
        raise Refused("no such heading")
    rekey(f, group, new)


def place_card(f, card, x, y=0):
    """Board only: where a derived card sits. x None puts it back in its computed place."""
    card = one_line(card)
    rows = [r for r in layout_rows(f) if not (r["kind"] == "card" and r["key"] == card)]
    if x is not None:
        rows.append({"kind": "card", "key": card, "x": int(x), "y": int(y)})
    write_layout(f, rows)


COMMANDS = {c.__name__: c for c in (create_runbook, rename_runbook, delete_runbook, create_method, rename_method, delete_method,
                                    move_method, set_noul, set_section, link, unlink, retarget, place, put_shape, delete_shape, set_behavior, edit_row, add_row, delete_row, place_card, rename_group, add_block, wire, resize_section, rename_section, set_color, set_style, prune, apply_cast, arrange, batch)}


def undo_file(root, actor):
    return Path(root) / (UNDO if actor == "owner" else UNDO.replace(".json", f"-{actor}.json"))


def history(root, actor="owner"):
    try:
        return json.loads(undo_file(root, actor).read_text())
    except (OSError, ValueError):
        return {"undo": [], "redo": []}


def commit(root, changes):
    for rel, (_, new) in changes.items():
        path = Path(root) / rel
        if new is None:
            path.unlink(missing_ok=True)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            rb.atomic_write(path, new)


def plan(root, name, args, h):
    """{rel: (text now, text after)} for one command, without writing."""
    f = Files(root)
    if name in ("undo", "redo"):
        if not h[name]:
            raise Refused(f"nothing to {name}")
        step = h[name][-1]
        changes = {rel: (now, then) for rel, (then, now) in step.items()} if name == "undo" else {rel: tuple(v) for rel, v in step.items()}
        if any(f.read(rel) != expected for rel, (expected, _) in changes.items()):
            raise Refused("stale: the file changed since that step")
        return changes
    if name not in COMMANDS:
        raise Refused(f"unknown command {name}")
    try:
        COMMANDS[name](f, **args)
    except (TypeError, KeyError, ValueError, StopIteration) as e:
        raise Refused(f"bad arguments: {e}")
    disk = Files(root)
    return {rel: (disk.read(rel), new) for rel, new in f.plan.items() if disk.read(rel) != new}


def run(root, name, args=None, base=None, actor="owner"):
    """{ok, reason, diff, undo, redo}. `base` maps a file to the rev the caller read; a touched file on another rev refuses.

    Only the files an edit touches are locked, so edits to different runbooks never wait for each other.
    """
    root, args = Path(root), args or {}
    try:
        for _ in range(5):
            changes = plan(root, name, args, history(root, actor))
            with rb.locked(root, changes):
                now = Files(root)
                if any(now.read(rel) != old for rel, (old, _) in changes.items()):
                    continue  # another writer got there between the plan and the lock: plan again on what is there now
                if any(rel in changes and rb.rev(root / rel) != want for rel, want in (base or {}).items()):
                    raise Refused("stale: reread")
                commit(root, changes)
                with rb.locked(root, [f"undo-history-{actor}"]):  # two tabs are one actor
                    h = history(root, actor)
                    if name in ("undo", "redo"):
                        h["redo" if name == "undo" else "undo"].append(h[name].pop())
                    elif changes:
                        h["undo"] = (h["undo"] + [changes])[-50:]
                        h["redo"] = []
                    undo_file(root, actor).parent.mkdir(parents=True, exist_ok=True)
                    rb.atomic_write(undo_file(root, actor), json.dumps(h))
            break
        else:
            raise Refused("busy: try again")
    except Refused as e:
        h = history(root, actor)
        return {"ok": False, "reason": str(e), "diff": "", "undo": len(h["undo"]), "redo": len(h["redo"])}
    diff = "".join("".join(difflib.unified_diff((old or "").splitlines(True), (new or "").splitlines(True), rel, rel))
                   for rel, (old, new) in changes.items())
    return {"ok": True, "reason": "", "diff": diff, "undo": len(h["undo"]), "redo": len(h["redo"])}
