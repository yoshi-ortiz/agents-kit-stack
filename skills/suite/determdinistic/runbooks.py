#!/usr/bin/env python3
"""runbooks: compile the suite runbooks (skills/suite/*.md) into one self-contained HTML page, deterministically.

    python3 runbooks.py [--root DIR] [--write] [--check] [--json]

A runbook is a file of methods (recipys.md): each `##` heading is a method with a trigger, a mission, `python` gates,
`csv` rules and a done line. The page has a Swiss-style layout with light and dark themes, and three parts:

  Flow       the methods as a drag-and-drop node graph (Drawflow, vendored in vendor/drawflow/ and inlined): one node per
             method, one edge per link from a method to a sibling suite method; an expand button takes it to the full viewport,
             with the dashboard of counts beside it.
  Runbooks   one block per file with four collapsed sections and nothing else: expected outputs (each method's trigger
             as input, its done line as output), the markdown source beside what determdinistic extracts from it, the
             python gates, and the csv blocks as a prompt with a ready `jq` command to post it.

The same sources always give the same bytes (no clock, no network), so a stale page is a diff. `--check` exits 1 when
`rail/runbooks.html` is not what the sources compile to; `--write` rebuilds it. The root `determdinistic.py html` gate
runs the check.

Constraints (tested in root_test.py): byte-identical rebuilds, one file under 200 KB, no external URL, no script with a
src, only the vendored library and the page's own small script inline, well-formed tags, a build under 2 seconds,
every `##` method present as a node and as an outputs row, exactly four sections per runbook.
"""
import argparse
import hashlib
import html
import json
import re
import subprocess
import sys
import tomllib
from html.parser import HTMLParser
from pathlib import Path

SOURCES = ["skills/suite/*.md"]
OUTPUT = "rail/runbooks.html"
MAX_BYTES = 200_000
HERE = Path(__file__).resolve().parent
VENDOR = HERE / "vendor" / "drawflow"
FENCE = re.compile(r"^```(\w*)\s*$")
TRIGGER = re.compile(r"^\W*Trigger\W*:?\W*(.*)$", re.I)
DONE = re.compile(r"^\W*Done when\b\W*(.*)$", re.I)
LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
REQUIRED = ("trigger", "mission", "done")
HEREDOC = "RUNBOOK_CSV_EOF"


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
        m["gates"] = [(b, n) for lang, b, n in fences if lang == "python"]
        m["csvs"] = [(b, n) for lang, b, n in fences if lang == "csv"]
        m["missing"] = [p for p in REQUIRED if not m[p]]
    return {"file": rel, "slug": slug(Path(rel).stem), "title": title or rel, "raw": raw, "methods": methods}


def sources(root, globs=None):
    return sorted(p for g in (globs or SOURCES) for p in Path(root).glob(g) if p.is_file())


def esc(text):
    return html.escape(str(text), quote=True)


def audit(path):
    """What determdinistic extracts from a runbook: its heading tree with any `Label: value` fields, and its diagnostics."""
    out = subprocess.run([sys.executable, str(HERE / "determdinistic.py"), str(path)], capture_output=True, text=True)
    try:
        data = json.loads(out.stdout)
    except ValueError:
        return f"determdinistic could not read this file: {out.stderr.strip()[:200]}"
    rows = []
    for s in data.get("sections", []):
        if s.get("line") is None:
            continue
        values = "; ".join(f"{k}: {v}" for k, v in sorted((s.get("values") or {}).items()))
        rows.append(f"{'  ' * (len(s['heading']) - 1)}{s['heading'][-1]}  (line {s['line']})" + (f"  {values}" if values else ""))
    diag = [f"line {d.get('line', '?')}: {d.get('code', '')} {d.get('key', '')}".rstrip() if isinstance(d, dict) else str(d) for d in data.get("diagnostics", [])]
    return "\n".join(rows + ["", f"{len(diag)} diagnostics" + ("" if not diag else ":")] + diag)


def target_key(url, known):
    """The node key a link to a sibling suite runbook points at (`shots.md#cold-shot`, or `shots.md`: its first method), else
    empty: external links, links outside skills/suite and links to a method that does not exist stay text. known = [key]."""
    if url.startswith(("http:", "https:", "//", "mailto:", "../")):
        return ""
    name, _, frag = url.partition("#")
    if not name.endswith(".md"):
        return ""
    base = slug(Path(name).stem)
    key = f"{base}--{frag}" if frag else next((k for k in known if k.startswith(f"{base}--")), "")
    return key if key in known else ""


def flow_graph(files):
    """{nodes: [{key,file,label,sub,x,y,bad}], edges: [[from,to]]}: a column per runbook, a row per method, an edge per method link."""
    known = [f"{f['slug']}--{m['slug']}" for f in files for m in f["methods"]]
    nodes = [{"key": f"{f['slug']}--{m['slug']}", "file": f["slug"], "label": esc(m["name"]), "sub": esc(f"{f['file']}:{m['line']}"),
              "bad": ", ".join(m["missing"]), "x": 30 + col * 250, "y": 30 + row * 120}
             for col, f in enumerate(files) for row, m in enumerate(f["methods"])]
    edges = sorted({(f"{f['slug']}--{m['slug']}", t) for f in files for m in f["methods"] for _, u in m["links"]
                    if (t := target_key(u, known)) and t != f"{f['slug']}--{m['slug']}"})
    return {"nodes": nodes, "edges": [list(e) for e in edges]}


def csv_prompt(f):
    """(csv text of every csv block in the runbook, a `jq` command that posts it as {runbook, prompt}); ('', '') with none."""
    blocks = [b for m in f["methods"] for b, _ in m["csvs"]]
    if not blocks:
        return "", ""
    text = "\n\n".join(blocks)
    cmd = (f"jq -Rs --arg runbook '{f['file']}' '{{runbook: $runbook, prompt: .}}' <<'{HEREDOC}' "
           f"| curl -sS -X POST \"$POST_URL\" -H 'content-type: application/json' -d @-\n{text}\n{HEREDOC}")
    return text, cmd


CSS = """:root{--paper:#fff;--ink:#000;--mid:#595959;--hair:#d0d0d0;--acc:#d6001c;--wash:#f2f2f2}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){--paper:#000;--ink:#fff;--mid:#a6a6a6;--hair:#3a3a3a;--acc:#ff4338;--wash:#161616}}
:root[data-theme=dark]{--paper:#000;--ink:#fff;--mid:#a6a6a6;--hair:#3a3a3a;--acc:#ff4338;--wash:#161616}
*{box-sizing:border-box}html{background:var(--paper)}
body{margin:0;background:var(--paper);color:var(--ink);font:1rem/1.45 "Helvetica Neue",Helvetica,"Nimbus Sans",Arial,sans-serif}
.wrap{max-width:76rem;margin:0 auto;padding:1.5rem 1rem 4rem;display:grid;grid-template-columns:repeat(12,1fr);column-gap:1rem}
.wrap>*{grid-column:1/-1}h1{font-size:clamp(2.75rem,10vw,7.5rem);line-height:.9;letter-spacing:-.045em;font-weight:700;margin:1rem 0 .75rem}
h2{font-size:1.5rem;line-height:1.1;letter-spacing:-.02em;font-weight:700;margin:0}
p{margin:0;max-width:44rem}a{color:inherit;text-decoration-thickness:1px;text-underline-offset:.2em}a:hover{color:var(--acc)}
:focus-visible{outline:3px solid var(--acc);outline-offset:2px}
.bar{display:flex;justify-content:space-between;align-items:flex-start;gap:1rem;border-top:6px solid var(--ink);padding-top:.5rem}
.bar p{color:var(--mid)}button{font:inherit;color:var(--ink);background:var(--paper);border:2px solid var(--ink);padding:.35rem .8rem;cursor:pointer}
button:hover{background:var(--ink);color:var(--paper)}
#flowbox{margin:2rem 0 3rem;border-top:2px solid var(--ink);background:var(--paper)}
.tools{display:flex;justify-content:space-between;align-items:center;padding:.6rem 0;gap:1rem}
.stage{display:grid;grid-template-columns:minmax(0,3fr) minmax(0,2fr);gap:1.5rem}
#flow{height:30rem;border:1px solid var(--ink);background:radial-gradient(var(--hair) 1px,transparent 1px) 0 0/24px 24px,var(--paper)}
#dash{align-self:start;font-variant-numeric:tabular-nums;min-width:0}#dash table{font-size:.8125rem}#dash th,#dash td{padding-right:.4rem}
#flowbox.full{padding:1rem;overflow:auto;margin:0}
#flowbox.full{position:fixed;inset:0;z-index:20}
#flowbox.full #flow{height:calc(100vh - 6rem)}
.totals{display:grid;grid-template-columns:repeat(2,1fr);gap:0 1rem;margin:0 0 1rem}
.totals div{border-top:1px solid var(--ink);padding:.4rem 0 .6rem}.totals b{display:block;font-size:2.4rem;line-height:1;letter-spacing:-.04em}
.totals span,.src{color:var(--mid);font-size:.8125rem}
table{border-collapse:collapse;width:100%}th,td{text-align:left;vertical-align:top;padding:.35rem .6rem .35rem 0;border-top:1px solid var(--hair)}
th{font-weight:700;border-top:1px solid var(--ink)}td.n{text-align:right;padding-right:.2rem}
.bad{color:var(--acc);font-weight:700}
.rb{display:grid;grid-template-columns:repeat(12,1fr);column-gap:1rem;border-top:6px solid var(--ink);padding:.6rem 0 2rem}
.rb>header{grid-column:1/4}.rb>.secs{grid-column:4/-1}
.rb header .src{display:block;margin-top:.25rem;overflow-wrap:anywhere}
details.sec{border-top:1px solid var(--ink)}details.sec:last-child{border-bottom:1px solid var(--ink)}
details.sec>summary{cursor:pointer;list-style:none;font-weight:700;padding:.55rem 0;display:flex;justify-content:space-between}
details.sec>summary::-webkit-details-marker{display:none}
details.sec>summary::after{content:"+";font-weight:400}details.sec[open]>summary::after{content:"\\2212"}
details.sec>.body{padding:0 0 1rem}
pre{overflow-x:auto;margin:.25rem 0 .75rem;padding:.6rem;background:var(--wash);border-left:3px solid var(--ink);font:.8125rem/1.45 ui-monospace,Menlo,Consolas,monospace;white-space:pre}
.tabs>input{position:absolute;opacity:0;pointer-events:none}
.tabs>label{display:inline-block;padding:.25rem .8rem .25rem 0;margin-right:.4rem;cursor:pointer;color:var(--mid);font-weight:700}
.tabs>input:checked+label{color:var(--ink);box-shadow:inset 0 -3px var(--acc)}
.tabs>input:focus-visible+label{outline:3px solid var(--acc)}
.tabs .pane{display:none}
.tabs>input.t1:checked~.p1,.tabs>input.t2:checked~.p2{display:block}
@media (max-width:60rem){.stage{grid-template-columns:1fr}}
@media (max-width:48rem){.rb>header,.rb>.secs{grid-column:1/-1}.rb>header{margin-bottom:1rem}.bar{flex-direction:column}}
@media (prefers-reduced-motion:reduce){*{scroll-behavior:auto!important}}"""

FLOW_CSS = """.drawflow .drawflow-node{background:var(--paper);color:var(--ink);border:1px solid var(--ink);border-radius:0;width:210px;padding:8px 10px;box-shadow:none}
.drawflow .drawflow-node:hover{border-color:var(--acc);box-shadow:none}.drawflow .drawflow-node.selected{background:var(--wash);border:2px solid var(--acc);box-shadow:none}
.drawflow .drawflow-node.bad{border-left:6px solid var(--acc)}
.drawflow .drawflow-node a{font-weight:700;text-decoration:none}.drawflow .drawflow-node .src{margin-top:.2rem}
.drawflow .drawflow-node .input,.drawflow .drawflow-node .output{background:var(--paper);border:2px solid var(--ink);width:18px;height:18px}
.drawflow .drawflow-node .input:hover,.drawflow .drawflow-node .output:hover{background:var(--acc)}
.drawflow .connection .main-path{stroke:var(--ink);stroke-width:4px}.drawflow .connection .main-path:hover,.drawflow .connection .main-path.selected{stroke:var(--acc)}
.drawflow .drawflow-node.multi{background:var(--wash);border:2px solid var(--acc)}
.drawflow-delete{background:var(--ink);color:var(--paper);border-color:var(--paper)}
#marq{position:absolute;display:none;z-index:5;pointer-events:none;border:1px solid var(--acc);background:color-mix(in srgb,var(--acc) 14%,transparent)}
#flowbox:focus{outline:none}#flow{position:relative}
button:disabled{opacity:.4;cursor:not-allowed}button:disabled:hover{background:var(--paper);color:var(--ink)}
.hint{margin:0 0 .5rem}"""

INIT = """const q=s=>document.querySelector(s);
const g=JSON.parse(q('#flow-data').textContent);
const editor=new Drawflow(q('#flow'));editor.start();
const id={};g.nodes.forEach(n=>{id[n.key]=editor.addNode(n.key,1,1,n.x,n.y,n.bad?'bad':'',{},
'<a href="#'+n.file+'">'+n.label+'</a><div class="src">'+n.sub+'</div>'+(n.bad?'<div class="src bad">missing: '+n.bad+'</div>':''));});
g.edges.forEach(([a,b])=>editor.addConnection(id[a],id[b],'output_1','input_1'));
const box=q('#flowbox'),fs=q('#fs');
const expand=on=>{box.classList.toggle('full',on);document.body.style.overflow=on?'hidden':'';
fs.textContent=on?'Close':'Expand';fs.setAttribute('aria-pressed',on);fs.setAttribute('aria-label',on?'Close the expanded flow':'Expand the flow to the full viewport')};
fs.onclick=()=>expand(!box.classList.contains('full'));
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&box.classList.contains('full'))expand(false)});
const flow=q('#flow'),marq=document.createElement('div');marq.id='marq';flow.appendChild(marq);
editor.zoom_min=0.2;editor.zoom_max=2.5;box.tabIndex=-1;editor.precanvas.style.transformOrigin='0 0';editor.force_first_input=true;
const sel=new Set(),delBtn=q('#del');let space=false,over=false,mq=null,drag=null;
const view=()=>{editor.precanvas.style.transform='translate('+editor.canvas_x+'px,'+editor.canvas_y+'px) scale('+editor.zoom+')'};
const zoomAt=(f,cx,cy)=>{const z=Math.min(editor.zoom_max,Math.max(editor.zoom_min,editor.zoom*f)),r=z/editor.zoom,b=flow.getBoundingClientRect(),x=cx-b.left,y=cy-b.top;
editor.canvas_x=x-(x-editor.canvas_x)*r;editor.canvas_y=y-(y-editor.canvas_y)*r;editor.zoom=z;editor.zoom_last_value=z;view()};
const refresh=()=>{delBtn.disabled=!(sel.size||editor.node_selected||editor.connection_selected)};
const setSel=els=>{sel.forEach(n=>n.classList.remove('multi'));sel.clear();els.forEach(n=>{sel.add(n);n.classList.add('multi')});refresh()};
const clearNative=()=>{if(editor.node_selected){editor.node_selected.classList.remove('selected');editor.node_selected=null;editor.dispatch('nodeUnselected',true)}
if(editor.connection_selected){editor.connection_selected.classList.remove('selected');editor.removeReouteConnectionSelected();editor.connection_selected=null;
const d=flow.querySelector('.drawflow-delete');if(d)d.remove()}};
const removeSelected=()=>{if(sel.size){[...sel].forEach(n=>editor.removeNodeId(n.id));setSel([])}
else if(editor.connection_selected){editor.removeConnection();clearNative()}
else if(editor.node_selected){editor.removeNodeId(editor.node_selected.id);editor.node_selected=null}refresh()};
delBtn.onclick=removeSelected;
editor.on('nodeSelected',refresh);editor.on('connectionSelected',refresh);editor.on('nodeUnselected',refresh);editor.on('connectionUnselected',refresh);
editor.on('nodeRemoved',refresh);editor.on('connectionRemoved',refresh);
flow.addEventListener('wheel',e=>{if(e.ctrlKey){e.preventDefault();e.stopImmediatePropagation();zoomAt(Math.exp(-e.deltaY*0.01),e.clientX,e.clientY)}
else if(box.classList.contains('full')){e.preventDefault();e.stopImmediatePropagation();editor.canvas_x-=e.deltaX;editor.canvas_y-=e.deltaY;view()}},{passive:false,capture:true});
let gs=1;flow.addEventListener('gesturestart',e=>{e.preventDefault();gs=1});
flow.addEventListener('gesturechange',e=>{e.preventDefault();zoomAt(e.scale/gs,e.clientX,e.clientY);gs=e.scale});
flow.addEventListener('mousedown',e=>{if(e.button!==0||space)return;
const n=e.target.closest('.drawflow-node');
if(!n){if(e.target!==flow&&e.target!==editor.precanvas)return;e.stopImmediatePropagation();clearNative();
const b=flow.getBoundingClientRect();mq={x:e.clientX,y:e.clientY,b,add:e.shiftKey,base:e.shiftKey?[...sel]:[]};if(!e.shiftKey)setSel([]);return}
if(e.target.closest('.input,.output,a,input,textarea,button'))return;
if(e.shiftKey){e.stopImmediatePropagation();setSel(sel.has(n)?[...sel].filter(x=>x!==n):[...sel,n]);return}
if(sel.size>1&&sel.has(n)){e.stopImmediatePropagation();drag={x:e.clientX,y:e.clientY,s:[...sel].map(el=>[el,el.offsetLeft,el.offsetTop])};return}
if(!sel.has(n))setSel([])},true);
document.addEventListener('mousemove',e=>{if(mq){const l=Math.min(mq.x,e.clientX),t=Math.min(mq.y,e.clientY),w=Math.abs(e.clientX-mq.x),h=Math.abs(e.clientY-mq.y);
Object.assign(marq.style,{display:'block',left:l-mq.b.left+'px',top:t-mq.b.top+'px',width:w+'px',height:h+'px'});mq.r=[l,t,l+w,t+h]}
if(drag){const k=editor.zoom;drag.s.forEach(([el,x,y])=>{el.style.left=x+(e.clientX-drag.x)/k+'px';el.style.top=y+(e.clientY-drag.y)/k+'px';editor.updateConnectionNodes(el.id)})}});
document.addEventListener('mouseup',()=>{if(mq){marq.style.display='none';if(mq.r){const [l,t,r2,b2]=mq.r,hit=[...flow.querySelectorAll('.drawflow-node')].filter(n=>{const c=n.getBoundingClientRect();return c.left<r2&&c.right>l&&c.top<b2&&c.bottom>t});
setSel([...new Set([...mq.base,...hit])])}mq=null}
if(drag){drag.s.forEach(([el])=>{const id=el.id.slice(5),d=editor.drawflow.drawflow[editor.module].data[id];d.pos_x=el.offsetLeft;d.pos_y=el.offsetTop;editor.dispatch('nodeMoved',id)});drag=null}});
box.addEventListener('mouseenter',()=>over=true);box.addEventListener('mouseleave',()=>over=false);
box.addEventListener('mousedown',()=>box.focus({preventScroll:true}));
document.addEventListener('keydown',e=>{const t=e.target.tagName;if(t==='INPUT'||t==='TEXTAREA')return;
if(e.code==='Space'&&(over||box.contains(document.activeElement))){space=true;e.preventDefault();flow.style.cursor='grab'}
if(!box.contains(document.activeElement))return;
if(e.key==='Delete'||e.key==='Backspace'){e.preventDefault();removeSelected()}
if((e.metaKey||e.ctrlKey)&&e.key==='a'){e.preventDefault();setSel([...flow.querySelectorAll('.drawflow-node')])}
if(e.key==='Escape'&&(sel.size||editor.node_selected||editor.connection_selected)){e.stopImmediatePropagation();setSel([]);clearNative();refresh()}},true);
document.addEventListener('keyup',e=>{if(e.code==='Space'){space=false;flow.style.cursor=''}});
const modes=['auto','light','dark'],th=q('#theme');let mode='auto';
try{mode=modes.includes(localStorage.getItem('runbooks-theme'))?localStorage.getItem('runbooks-theme'):'auto'}catch(e){}
const apply=()=>{if(mode==='auto')delete document.documentElement.dataset.theme;else document.documentElement.dataset.theme=mode;
th.textContent='Theme: '+mode};apply();
th.onclick=()=>{mode=modes[(modes.indexOf(mode)+1)%3];try{localStorage.setItem('runbooks-theme',mode)}catch(e){}apply()};
document.querySelectorAll('[data-copy]').forEach(b=>b.onclick=()=>{const t=q('#'+b.dataset.copy).textContent;
const done=()=>{b.textContent='Copied'};(navigator.clipboard?navigator.clipboard.writeText(t).then(done,()=>{}):Promise.resolve()).catch(()=>{})});
document.querySelectorAll('a[href^="#"]').forEach(a=>a.addEventListener('click',()=>{const t=document.getElementById(a.getAttribute('href').slice(1));
if(t){expand(false);const d=t.querySelector('details');if(d)d.open=true}}));"""


def section(title, body, open_=False):
    return f'<details class="sec"{" open" if open_ else ""}><summary>{esc(title)}</summary><div class="body">{body}</div></details>'


def render_runbook(f):
    rows = "".join(
        f'<tr data-method="{esc(f["slug"])}--{esc(m["slug"])}"><td>{esc(m["name"])}'
        + (f'<div class="bad">missing: {esc(", ".join(m["missing"]))}</div>' if m["missing"] else "")
        + f'</td><td>{esc(m["trigger"]) or "not stated"}</td><td>{esc(m["done"]) or "not stated"}</td></tr>' for m in f["methods"])
    outputs = (f'<table><tr><th>Method</th><th>Input: when it loads</th><th>Expected output: done when</th></tr>{rows}</table>'
               if f["methods"] else "<p>This runbook has no <code>##</code> methods, so no inputs or outputs are declared.</p>")
    s = esc(f["slug"])
    prose = (f'<div class="tabs"><input class="t1" type="radio" name="t-{s}" id="t-{s}-1" checked><label for="t-{s}-1">Markdown</label>'
             f'<input class="t2" type="radio" name="t-{s}" id="t-{s}-2"><label for="t-{s}-2">deterMDinistic</label>'
             f'<div class="pane p1"><pre>{esc(f["raw"])}</pre></div><div class="pane p2"><pre>{esc(audit_text(f))}</pre></div></div>')
    gates = [(m["name"], n, b) for m in f["methods"] for b, n in m["gates"]]
    python = "".join(f'<div class="src">{esc(name)}, line {n}</div><pre>{esc(b)}</pre>' for name, n, b in gates) \
        or "<p>No python gates in this runbook.</p>"
    text, cmd = csv_prompt(f)
    csv = (f'<div class="src">Prompt</div><pre>{esc(text)}</pre><div class="src">Post it with jq</div><pre id="cmd-{s}">{esc(cmd)}</pre>'
           f'<button type="button" data-copy="cmd-{s}">Copy command</button>') if text else "<p>No csv blocks in this runbook.</p>"
    return (f'<section class="rb" id="{s}"><header><h2>{esc(f["title"])}</h2><span class="src">{esc(f["file"])}</span></header><div class="secs">'
            + section("Expected outputs", outputs) + section("Markdown | deterMDinistic", prose)
            + section("Python recipe", python) + section("CSV prompt", csv) + "</div></section>")


def audit_text(f):
    return f["audit"]


def dashboard(files, graph):
    total = lambda k: sum(len(m[k]) for f in files for m in f["methods"])
    methods = sum(len(f["methods"]) for f in files)
    bad = sum(1 for f in files for m in f["methods"] if m["missing"])
    outbound = {}
    for a, _ in graph["edges"]:
        outbound[a.split("--")[0]] = outbound.get(a.split("--")[0], 0) + 1
    rows = "".join(
        f'<tr><td><a href="#{esc(f["slug"])}">{esc(f["title"])}</a></td><td class="n">{len(f["methods"])}</td>'
        f'<td class="n">{sum(1 for m in f["methods"] if m["missing"])}</td><td class="n">{sum(len(m["gates"]) for m in f["methods"])}</td>'
        f'<td class="n">{sum(len(m["csvs"]) for m in f["methods"])}</td><td class="n">{outbound.get(f["slug"], 0)}</td></tr>' for f in files)
    stat = lambda n, label: f"<div><b>{n}</b><span>{label}</span></div>"
    return ('<aside id="dash" aria-label="Dashboard"><div class="totals">' + stat(len(files), "runbooks") + stat(methods, "methods")
            + stat(len(graph["edges"]), "links between methods") + stat(bad, "methods missing a part") + "</div>"
            "<table><tr><th>Runbook</th><th class=\"n\">Methods</th><th class=\"n\">Missing</th><th class=\"n\">Python</th><th class=\"n\">CSV</th><th class=\"n\">Links</th></tr>"
            f"{rows}</table><p class=\"src\">{total('gates')} python gates and {total('csvs')} csv blocks in all.</p></aside>")


def compile_html(root, globs=None):
    paths = sources(root, globs)
    files = []
    for p in paths:
        f = parse(p, p.relative_to(root).as_posix())
        f["audit"] = audit(p)
        files.append(f)
    digest = hashlib.sha256()
    for p in paths:
        digest.update(p.relative_to(root).as_posix().encode() + b"\0" + p.read_bytes() + b"\0")
    graph = flow_graph(files)
    methods = len(graph["nodes"])
    bad = sum(1 for f in files for m in f["methods"] if m["missing"])
    data = json.dumps(graph, sort_keys=True).replace("</", "<\\/")
    lib_js, lib_css = (VENDOR / "drawflow.min.js").read_text(), (VENDOR / "drawflow.min.css").read_text()
    return ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
            "<title>Prompts ontology: Suite runbooks</title><style>" + CSS + lib_css + FLOW_CSS + "</style></head><body><div class=\"wrap\">"
            "<div class=\"bar\"><div><h1>Prompts ontology: Suite runbooks</h1>"
            f"<p>{methods} methods in {len(files)} runbooks, {bad} missing a trigger, mission or done line. "
            f"Compiled from skills/suite by runbooks.py, source hash {digest.hexdigest()[:12]}. Rebuild with "
            "<code>python3 skills/suite/determdinistic/runbooks.py --write</code>; do not edit this file.</p></div>"
            '<button type="button" id="theme">Theme: auto</button></div>'
            '<div id="flowbox"><div class="tools"><h2>Flow</h2><div><button type="button" id="del" disabled>Delete selected</button> <button type="button" id="fs" aria-pressed="false" aria-label="Expand the flow to the full viewport">Expand</button></div></div>'
            '<p class="src hint">Drag on the canvas to select. Space and drag pans. Shift-click adds to the selection. Click a link, then Delete, removes it. Pinch zooms; two fingers scroll in the expanded view. Edits are not saved yet.</p>'
            f'<div class="stage"><div id="flow" role="img" aria-label="Graph of {methods} runbook methods and {len(graph["edges"])} links"></div>{dashboard(files, graph)}</div></div>'
            + "".join(render_runbook(f) for f in files)
            + f'<script type="application/json" id="flow-data">{data}</script><script>{lib_js}</script><script>{INIT}</script></div></body></html>\n')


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
    """Why a page breaks the constraints: size, external URL, script src, unbalanced tags."""
    p = Balance()
    p.feed(text)
    found = list(p.problems) + [f"unclosed <{t}>" for t in p.stack]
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
    ap.add_argument("--root", default=str(HERE.parents[2]))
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
