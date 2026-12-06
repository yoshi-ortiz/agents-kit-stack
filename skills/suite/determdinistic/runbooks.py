#!/usr/bin/env python3
"""runbooks: compile the suite runbooks (skills/suite/*.md) into one self-contained HTML page, deterministically.

    python3 runbooks.py [--root DIR] [--write] [--check] [--json]

A runbook is a file of methods (recipys.md): each `##` heading is a method with a trigger, a mission, `python` gates,
`csv` rules, `mermaid` flow and a done line. The page lists every method with those parts parsed out, the rules as
tables and the flow as a transition table, plus what a method lacks. The same sources always give the same bytes
(no clock, no network, no script), so a stale page is a diff. `--check` exits 1 when `rail/runbooks.html` is not what
the sources compile to; `--write` rebuilds it. The root `determdinistic.py html` gate runs the check.

The page also draws the methods as a drag-and-drop node graph (Drawflow, vendored in vendor/drawflow/ and inlined): one
node per method, one edge per link from a method to another suite method.

Constraints (tested in root_test.py): byte-identical rebuilds, one file under 200 KB, no external URL, no script with a
src, only the vendored library and the graph init inline, well-formed tags, a build under 2 seconds, every `##`
method of every source present as a card and as a node.
"""
import argparse
import csv
import hashlib
import html
import io
import json
import re
import sys
import tomllib
from html.parser import HTMLParser
from pathlib import Path

SOURCES = ["skills/suite/*.md"]
OUTPUT = "rail/runbooks.html"
MAX_BYTES = 200_000
FENCE = re.compile(r"^```(\w*)\s*$")
TRIGGER = re.compile(r"^\W*Trigger\W*:?\W*(.*)$", re.I)
DONE = re.compile(r"^\W*Done when\b\W*(.*)$", re.I)
LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
EDGE = re.compile(r"^\s*(?P<a>[^\s-][^-|]*?)\s*-->\s*(?:\|(?P<l1>[^|]*)\|\s*)?(?P<b>[^:|]+?)\s*(?::\s*(?P<l2>.*))?$")
REQUIRED = ("trigger", "mission", "done")


def slug(text):
    return re.sub(r"\s+", "-", re.sub(r"[^\w\s-]", "", text.lower()).strip())


def parse(path, rel):
    """{file, title, methods: [{name, slug, line, trigger, mission, done, gates, rules, flows, links, prose}]}"""
    title, methods, cur, fence = "", [], None, None
    for number, line in enumerate(path.read_text().splitlines(), 1):
        if fence is not None:
            if FENCE.match(line) and line.strip() == "```":
                if cur is not None:
                    cur["fences"].append((fence[0], "\n".join(fence[1]), fence[2]))
                fence = None
            else:
                fence[1].append(line)
            continue
        opened = FENCE.match(line)
        if opened:
            fence = (opened.group(1).lower(), [], number)
            continue
        if line.startswith("# ") and not title:
            title = line[2:].strip()
        elif line.startswith("## "):
            cur = {"name": line[3:].strip(), "slug": slug(line[3:]), "line": number, "fences": [], "prose": []}
            methods.append(cur)
        elif cur is not None:
            cur["prose"].append(line)
    for m in methods:
        prose = [l for l in m.pop("prose")]
        m["trigger"] = next((t.group(1).strip() for l in prose if (t := TRIGGER.match(l))), "")
        m["done"] = next((d.group(1).strip() for l in prose if (d := DONE.match(l))), "")
        body = [l for l in prose if l.strip() and not TRIGGER.match(l) and not DONE.match(l) and not l.lstrip().startswith(("|", "-", "*", "#", ">"))]
        m["mission"] = body[0].strip() if body else ""
        m["links"] = sorted({(t, u) for l in prose for t, u in LINK.findall(l)})
        fences = m.pop("fences")
        m["gates"] = [(b, n) for lang, b, n in fences if lang == "python"]
        m["rules"] = [(parse_csv(b), n) for lang, b, n in fences if lang == "csv"]
        m["flows"] = [(edges(b), b, n) for lang, b, n in fences if lang == "mermaid"]
        m["prose_text"] = "\n".join(prose).strip()
        m["missing"] = [p for p in REQUIRED if not m[p]]
    return {"file": rel, "title": title or rel, "methods": methods}


def parse_csv(body):
    try:
        return [row for row in csv.reader(io.StringIO(body)) if row]
    except csv.Error:
        return []


def edges(body):
    out = []
    for line in body.splitlines():
        m = EDGE.match(line)
        if m and not line.strip().startswith(("%%", "flowchart", "graph", "stateDiagram")):
            out.append((m["a"].strip(), (m["l1"] or m["l2"] or "").strip(), m["b"].strip()))
    return out


def sources(root, globs=None):
    return sorted(p for g in (globs or SOURCES) for p in Path(root).glob(g) if p.is_file())


def esc(text):
    return html.escape(str(text), quote=True)


CSS = """:root{--bg:#fff;--fg:#1c1f23;--mut:#5b6470;--line:#d8dde3;--card:#f6f8fa;--acc:#0b6bcb;--bad:#b42318}
@media (prefers-color-scheme:dark){:root{--bg:#14171a;--fg:#e6e9ec;--mut:#9aa4af;--line:#2d333a;--card:#1b1f24;--acc:#6cb2ff;--bad:#ff8a80}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.5 system-ui,sans-serif}
.wrap{max-width:60rem;margin:0 auto;padding:1rem}h1{font-size:1.5rem;margin:.5rem 0}h2{font-size:1.15rem;margin:0}
nav{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:.5rem 1rem;margin:1rem 0}
nav ul{margin:.25rem 0 .5rem;padding-left:1.1rem;columns:2}a{color:var(--acc)}
.card{border:1px solid var(--line);border-radius:8px;padding:.75rem 1rem;margin:1rem 0;background:var(--card)}
.part{margin:.5rem 0}.k{font-size:.75rem;text-transform:uppercase;letter-spacing:.05em;color:var(--mut)}
.bad{color:var(--bad);font-weight:600}.src{color:var(--mut);font-size:.8rem}
pre{overflow-x:auto;background:var(--bg);border:1px solid var(--line);border-radius:6px;padding:.5rem;margin:.25rem 0}
table{border-collapse:collapse;width:100%;display:block;overflow-x:auto}th,td{border:1px solid var(--line);padding:.25rem .5rem;text-align:left;vertical-align:top}
details>summary{cursor:pointer;color:var(--mut)}"""


def render_method(f, m, known):
    out = [f'<section class="card" id="{esc(f["slug"])}--{esc(m["slug"])}"><h2>{esc(m["name"])}</h2>',
           f'<div class="src">{esc(f["file"])}:{m["line"]}</div>']
    if m["missing"]:
        out.append(f'<div class="part bad">missing: {esc(", ".join(m["missing"]))}</div>')
    for key, label in (("trigger", "Trigger"), ("mission", "Mission"), ("done", "Done when")):
        if m[key]:
            out.append(f'<div class="part"><div class="k">{label}</div>{esc(m[key])}</div>')
    for body, n in m["gates"]:
        out.append(f'<div class="part"><div class="k">Gate (python, line {n})</div><pre>{esc(body)}</pre></div>')
    for rows, n in m["rules"]:
        if rows:
            head, *rest = rows
            cells = "".join(f"<tr>{''.join(f'<td>{esc(c)}</td>' for c in r)}</tr>" for r in rest)
            out.append(f'<div class="part"><div class="k">Rules (csv, line {n})</div><table><tr>'
                       f'{"".join(f"<th>{esc(c)}</th>" for c in head)}</tr>{cells}</table></div>')
    for es, body, n in m["flows"]:
        if es:
            cells = "".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td><td>{esc(l)}</td></tr>" for a, l, b in es)
            out.append(f'<div class="part"><div class="k">Flow (mermaid, line {n})</div><table><tr><th>from</th><th>to</th><th>when</th></tr>{cells}</table></div>')
        else:
            out.append(f'<div class="part"><div class="k">Flow (mermaid, line {n})</div><pre>{esc(body)}</pre></div>')
    if m["links"]:
        out.append('<div class="part"><div class="k">Links</div>' + ", ".join(
            f'<a href="#{esc(target_anchor(u, known))}">{esc(t)}</a>' if target_anchor(u, known) else esc(f"{t} ({u})") for t, u in m["links"]) + "</div>")
    if m["prose_text"]:
        out.append(f'<details><summary>Full text ({len(m["prose_text"].splitlines())} lines)</summary><pre>{esc(m["prose_text"])}</pre></details>')
    out.append("</section>")
    return "\n".join(out)


def target_anchor(url, known):
    """The in-page key a link to a sibling suite runbook points at (`shots.md#cold-shot` or `shots.md`: its first method), else
    empty: external links, links outside skills/suite and links to a method that does not exist stay text. known = {key}."""
    if url.startswith(("http:", "https:", "//", "mailto:", "../")):
        return ""
    name, _, frag = url.partition("#")
    if not name.endswith(".md"):
        return ""
    base = slug(Path(name).stem)
    key = f"{base}--{frag}" if frag else next((k for k in known if k.startswith(f"{base}--")), "")
    return key if key in known else ""


VENDOR = Path(__file__).resolve().parent / "vendor" / "drawflow"
INIT = """const g=JSON.parse(document.getElementById('flow-data').textContent);
const editor=new Drawflow(document.getElementById('flow'));editor.start();
const id={};g.nodes.forEach(n=>{id[n.key]=editor.addNode(n.key,1,1,n.x,n.y,n.bad?'bad':'',{},
'<a href="#'+n.key+'">'+n.label+'</a><div class="src">'+n.sub+'</div>');});
g.edges.forEach(([a,b])=>editor.addConnection(id[a],id[b],'output_1','input_1'));"""


def flow_graph(files):
    """{nodes: [{key,label,sub,x,y,bad}], edges: [[from,to]]}: a column per runbook, a row per method, an edge per method link."""
    keys = [f"{f['slug']}--{m['slug']}" for f in files for m in f["methods"]]
    nodes = [{"key": f"{f['slug']}--{m['slug']}", "label": esc(m["name"]), "sub": esc(f"{f['file']}:{m['line']}"),
              "x": 40 + col * 260, "y": 40 + row * 110, "bad": bool(m["missing"])}
             for col, f in enumerate(files) for row, m in enumerate(f["methods"])]
    edges = sorted({(f"{f['slug']}--{m['slug']}", t) for f in files for m in f["methods"] for _, u in m["links"]
                    if (t := target_anchor(u, keys)) and t != f"{f['slug']}--{m['slug']}"})
    return {"nodes": nodes, "edges": [list(e) for e in edges]}


def graph_nodes(files):
    return [m for f in files for m in f["methods"]]


FLOW_CSS = """#flow{height:28rem;border:1px solid var(--line);border-radius:8px;background:var(--card);margin:.5rem 0 1rem}
.drawflow .drawflow-node{background:var(--bg);color:var(--fg);border:1px solid var(--line);width:200px;padding:6px 10px}
.drawflow .drawflow-node.bad{border-color:var(--bad)}.drawflow .drawflow-node a{font-weight:600}
.drawflow .connection .main-path{stroke:var(--acc)}"""


def compile_html(root, globs=None):
    files = [parse(p, p.relative_to(root).as_posix()) for p in sources(root, globs)]
    for f in files:
        f["slug"] = slug(Path(f["file"]).stem)
    digest = hashlib.sha256()
    for p in sources(root, globs):
        digest.update(p.relative_to(root).as_posix().encode() + b"\0" + p.read_bytes() + b"\0")
    total = sum(len(f["methods"]) for f in files)
    bad = sum(1 for f in files for m in f["methods"] if m["missing"])
    nav = "".join(
        f'<li><a href="#{esc(f["slug"])}">{esc(f["title"])}</a> <span class="src">{esc(f["file"])}</span><ul>'
        + "".join(f'<li><a href="#{esc(f["slug"])}--{esc(m["slug"])}">{esc(m["name"])}</a></li>' for m in f["methods"]) + "</ul></li>"
        for f in files)
    graph = json.dumps(flow_graph(files), sort_keys=True).replace("</", "<\\/")
    drawflow_js, drawflow_css = (VENDOR / "drawflow.min.js").read_text(), (VENDOR / "drawflow.min.css").read_text()
    known = [f"{f['slug']}--{m['slug']}" for f in files for m in f["methods"]]
    body = "".join(f'<h1 id="{esc(f["slug"])}">{esc(f["title"])}</h1>' + "".join(render_method(f, m, known) for m in f["methods"]) for f in files)
    return ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
            "<title>Suite runbooks</title><style>" + CSS + drawflow_css + FLOW_CSS + "</style></head><body><div class=\"wrap\">"
            "<h1>Suite runbooks</h1>"
            f'<p class="src">Compiled from {len(files)} files by skills/suite/determdinistic/runbooks.py. Source hash {digest.hexdigest()[:12]}. '
            f'{total} methods, {bad} missing a trigger, mission or done line. Do not edit: rebuild with '
            "<code>python3 skills/suite/determdinistic/runbooks.py --write</code>.</p>"
            f"<nav><ul>{nav}</ul></nav>"
            f'<h2>Flow</h2><p class="src">{len(graph_nodes(files))} methods, {len(flow_graph(files)["edges"])} links between them. Drag nodes; the layout is not saved.</p>'
            f'<div id="flow"></div><script type="application/json" id="flow-data">{graph}</script>'
            f"<script>{drawflow_js}</script><script>{INIT}</script>{body}</div></body></html>\n")


class Balance(HTMLParser):
    VOID = {"meta", "br", "hr", "img", "input", "link"}

    def __init__(self):
        super().__init__()
        self.stack, self.problems = [], []

    def handle_starttag(self, tag, attrs):
        if tag not in self.VOID:
            self.stack.append(tag)
        for k, v in attrs:
            if k in ("src", "href") and v and re.match(r"(https?:)?//", v):
                self.problems.append(f"external {k} {v}")
        if tag in ("iframe", "object", "embed"):
            self.problems.append(f"<{tag}> is not allowed")
        if tag == "script" and any(k == "src" for k, _ in attrs):
            self.problems.append("<script src> is not allowed: scripts are inline")

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        if not self.stack or self.stack[-1] != tag:
            self.problems.append(f"unbalanced </{tag}>")
        else:
            self.stack.pop()


def problems(text):
    """Why a page breaks the constraints: size, external URL, script, unbalanced tags."""
    p = Balance()
    p.feed(text)
    found = list(p.problems) + ([f"unclosed <{t}>" for t in p.stack])
    if len(text.encode()) > MAX_BYTES:
        found.append(f"{len(text.encode())} bytes is over {MAX_BYTES}")
    return found


def settings(root):
    path = Path(root) / "guardrail.toml"
    cfg = (tomllib.loads(path.read_text()).get("context") or {}) if path.is_file() else {}
    return cfg.get("runbooks_src", SOURCES), cfg.get("runbooks_html", OUTPUT)


def check(root):
    """[(where, what)]: the page is missing, stale or breaks a constraint. No sources means nothing to compile."""
    root = Path(root)
    globs, out = settings(root)
    if not sources(root, globs):
        return []
    want = compile_html(root, globs)
    path = root / out
    fix = "python3 skills/suite/determdinistic/runbooks.py --write"
    if not path.is_file():
        return [(out, f"missing: run `{fix}`")]
    fails = [(out, f"stale: the runbooks compile to a different page; run `{fix}`")] if path.read_text() != want else []
    return fails + [(out, p) for p in problems(want)]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--root", default=str(Path(__file__).resolve().parents[3]))
    ap.add_argument("--write", action="store_true", help="rebuild the page")
    ap.add_argument("--check", action="store_true", help="exit 1 when the page is stale or breaks a constraint")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    root = Path(a.root).resolve()
    globs, out = settings(root)
    if a.write:
        text = compile_html(root, globs)
        (root / out).parent.mkdir(parents=True, exist_ok=True)
        (root / out).write_text(text)
        print(f"wrote {out}: {len(text.encode())} bytes")
        found = problems(text)
        for p in found:
            print(f"FAIL: {out}: {p}")
        return 1 if found else 0
    fails = check(root)
    if a.json:
        print(json.dumps([{"where": w, "what": m} for w, m in fails]))
    for w, m in fails:
        print(f"FAIL: {w}: {m}")
    print("ok: runbooks" if not fails else f"broken: runbooks · {len(fails)} problem(s)")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
