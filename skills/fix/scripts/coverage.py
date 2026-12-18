"""coverage: every behavior the LAB defines mapped to its observable, and the unobserved ones ranked by pain.

  python3 skills/fix/scripts/coverage.py table [--root .]
      Rows come from the glossary, the babysitter role and rule tables, the AGENTS.md behavioral model and every
      python fence under skills/. `draft/coverage.csv` maps a row to `audit`, `finding`, `metric` or `none`; a row
      the csv lacks, or whose `path::symbol` evidence is not in the code, reads `none`. Exit 1 while an observer
      term is `none` (LOGIC-1, AUDIT-1).
  python3 skills/fix/scripts/coverage.py gates [--root .]
      One line per gated rule: owner role, check, hook event, and whether the hook is registered.
  python3 skills/fix/scripts/coverage.py audit
      One `audit: <gate> inconclusive ...` line per gate fence with no compiled check: the skeleton each real check replaces.
  python3 skills/fix/scripts/coverage.py rank TRANSCRIPT... [--root .] [--top N]
      Reads saved Claude Code transcripts at $0. Each frustration or pushback event is walked back to the first
      stating of the ask, costed in tokens (its burn) and attributed to the row whose words the owner turn and the
      agent moves between share most. The `none` rows print ordered by events times burn.
Stdlib only, deterministic, no model call.
"""
import csv
import glob
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import register_hooks  # noqa: E402
import watch  # noqa: E402

CSV = "draft/coverage.csv"
LABELS = ".harness/evals/coverage/labels.csv"  # hand-labeled pushback events: the ground truth the word match is checked against
OBSERVABLES = ("audit", "finding", "metric", "none")
MOVES = 3  # agent moves before the event that attribution reads; the whole run is the burn, not the evidence
SHELL = ("<bash-input>", "<bash-stdout>", "<bash-stderr>")  # a `!` command the owner ran: output, never the owner speaking
BANNED_START = ("# Interpret as instructions",)

# A behavioral rule with a tool-level check: (id, owner role, check script and arguments, hook event).
GATES = (
    ("echo-request", "LAB director", "babysitgate.py", "PreToolUse"),
    ("no-nest-order", "LAB director", "babysitgate.py", "PreToolUse"),
    ("no-card-order", "LAB director", "babysitgate.py", "PreToolUse"),
    ("ask-after-order", "every role", "askgate.py", "Stop"),
    ("no-reask-grant", "every role", "grantgate.py", "Stop"),  # L-13
    ("no-unrequested-merge", "every role", "mergegate.py", "PreToolUse"),  # facepalm b5d9410b; audit only
    ("no-staff-errands", "LAB director", "askgate.py", "Stop"),
    ("progress-is-a-tree", "every role", "askgate.py", "Stop"),
    ("tank-claim", "every role", "tankclaimgate.py", "Stop"),
    ("prose-paragraph", "every role", "prosegate.py", "Stop"),
    ("genius-under-architect", "LAB director", "railgate.py session", "PreToolUse"),
    ("lab-coaches-campus", "LAB director", "railgate.py campus-work", "PreToolUse"),
    ("cto-leads-goldfish", "Architect (CTO)", "railgate.py brief", "PreToolUse"),
    ("facepalm-loop", "LAB director", "facepalm.py stop", "Stop"),
    ("no-slop-links", "every role", "railgate.py curated", "Stop"),
    ("president-releases", "every role", "railgate.py release", "PreToolUse"),
    ("focus-before-full", "every role", "behavioral_outcomes.py hook --host claude", "Stop"),
    ("spec-rows", "Architect (CTO)", "../../suite/determdinistic/root.py", ""),  # needs [spec_rows] in the campus guardrail.toml
)


def gates(root="."):
    """[{id, role, script, event, status}]: registered only when the project settings hold the hook."""
    have = register_hooks.commands(register_hooks.read(root))
    return [{"id": i, "role": r, "script": s, "event": e, "status": "registered" if e and register_hooks.command(s) in have else "unregistered"}
            for i, r, s, e in GATES]


def read_rows(root):
    """The rows the sources define: [(id, kind, name)]."""
    root, out = Path(root), []
    gl = (root / "GLOSSARY.md").read_text().splitlines()
    out += [("term:" + m.group(1), "term", m.group(1)) for l in gl if (m := re.match(r"^\*\*([^*]+)\*\*:?$", l))]
    bs = (root / "skills/suite/babysitting/babysitter.md").read_text()
    for head, kind in (("## Roles", "role"), ("## Rules", "rule")):
        block = re.search(re.escape(head) + r".*?```csv\n(.*?)```", bs, re.S)
        for r in csv.DictReader(block.group(1).splitlines()) if block else []:
            name = r.get("role") or f"{r['rank']}-{r['rule']}"
            out.append((f"{kind}:{name}", kind, name))
    para = re.search(r"## Self sabotage.*?patterns, each with its detector in `fix pits`: (.*?)\.\n\n", bs, re.S)
    for pat in re.split(r";\s*(?:and\s+)?", " ".join(para.group(1).split())) if para else []:
        pat = pat.split(". ")[0]
        slug = "-".join(re.findall(r"[a-z]+", pat.lower())[:3])
        out.append((f"rule:sabotage-{slug}", "rule", f"sabotage: {pat}"))
    ag = (root / "AGENTS.md").read_text()
    sect = ag.split("## Behavioral model", 1)[-1].split("\n## ", 1)[0]
    out += [("model:" + m.group(1), "model", m.group(1)) for m in re.finditer(r"^- \*\*([^*]+?)\.\*\*", sect, re.M)]
    for f in sorted((root / "skills").rglob("*.md")):
        rel = f.relative_to(root).as_posix()
        if "bigbang/SPEC" in rel or "/vendors/" in rel or "/specs/" in rel:
            continue
        for i, m in enumerate(re.finditer(r"^```python\n(.*?)^```", f.read_text(), re.S | re.M), 1):
            out.append((f"fence:{rel}#{i}", "fence", f"{rel}#{i}"))
    return out


def prose(fence_text):
    return fence_text.lstrip().startswith(BANNED_START)


def mapping(root):
    path = Path(root) / CSV
    if not path.exists():
        return {}
    return {r["id"]: r for r in csv.DictReader(path.read_text().splitlines())}


def evidence_ok(root, evidence):
    """`path::symbol` holds when the file exists and defines the symbol (def, class or module constant); a bare path needs only the file."""
    if not evidence:
        return False
    rel, _, symbol = evidence.partition("::")
    p = Path(root) / rel
    if not p.is_file():
        return False
    return not symbol or bool(re.search(rf"^\s*(?:def|class)\s+{re.escape(symbol)}\b|^{re.escape(symbol)}\s*=", p.read_text(), re.M))


def table(root="."):
    """[{id, kind, name, scope, observable, evidence, words, note}] with every dangling claim reset to none."""
    maps, rows = mapping(root), []
    for rid, kind, name in read_rows(root):
        m = maps.get(rid, {})
        obs, ev = m.get("observable") or "none", m.get("evidence", "")
        note = m.get("note", "")
        if obs not in OBSERVABLES:
            obs, note = "none", f"bad observable {m.get('observable')!r}"
        if obs != "none" and not evidence_ok(root, ev):
            obs, note = "none", f"dangling evidence {ev}"
        rows.append({"id": rid, "kind": kind, "name": name, "scope": m.get("scope") or "other", "observable": obs,
                     "evidence": ev if obs != "none" else "", "words": m.get("words", ""), "note": note})
    return rows


def render_table(rows):
    counts = {o: sum(r["observable"] == o for r in rows) for o in OBSERVABLES}
    lines = [f"coverage: {len(rows)} rows · " + " · ".join(f"{o} {n}" for o, n in counts.items())]
    for kind in ("term", "role", "rule", "model", "fence"):
        sub = [r for r in rows if r["kind"] == kind]
        lines.append(f"{kind}: {sum(r['observable'] != 'none' for r in sub)}/{len(sub)} observed")
    bad = [r for r in rows if r["scope"] == "observer" and r["observable"] == "none"]
    for r in bad:
        lines.append(f"FAIL: observer term {r['name']} is none" + (f" ({r['note']})" if r["note"] else ""))
    stray = [r for r in rows if r["note"].startswith("dangling")]
    for r in stray:
        lines.append(f"FAIL: {r['id']}: {r['note']}")
    return lines, bool(bad or stray)


def labels(root):
    path = Path(root) / LABELS
    if not path.exists():
        return {}
    return {(r["session"], int(r["turn"])): r for r in csv.DictReader(path.read_text().splitlines())}


# ---- the ranking: pushbacks times burn, measured on saved transcripts ----

def usage_tokens(u):
    return (u.get("input_tokens") or 0) + (u.get("cache_read_input_tokens") or 0) + (u.get("cache_creation_input_tokens") or 0) + (u.get("output_tokens") or 0)


def load(path):
    """The JSON rows of a transcript; a torn line (a session still being written) is skipped, never fatal."""
    rows = []
    try:
        text = Path(path).read_text(errors="replace")
    except OSError:
        return rows
    for line in text.splitlines():
        if line.startswith("{"):
            try:
                rows.append(json.loads(line))
            except ValueError:
                pass
    return rows


def parse(path):
    """(owner, assistant, cost) for one claude-code transcript. owner/assistant: [(turn, row index, text)];
    cost[i] is the tokens of the assistant message first seen at row i, so a streamed message counts once."""
    rows = load(path)
    owner, assistant, cost, seen = [], [], {}, set()
    for i, row in enumerate(rows):
        if row.get("type") not in ("user", "assistant") or row.get("isMeta"):
            continue
        m = row.get("message") or {}
        role = m.get("role")
        if role == "assistant" and m.get("id") not in seen and m.get("usage"):
            seen.add(m.get("id"))
            cost[i] = usage_tokens(m["usage"])
        text = watch.text_of(m.get("content") or "").strip()
        if not text or text.startswith(watch.CONTEXT + SHELL) or watch.DUMP.match(text):
            continue
        side = owner if role == "user" else assistant if role == "assistant" else None
        if side is not None:
            side.append((len(side) + 1, i, text))
    return owner, assistant, cost


def events(owner, assistant, cost):
    """[{kind, turn, start, burn, text}] for each frustration or pushback, burn from the first stating to the event."""
    plain_o = [(n, t) for n, _, t in owner]
    plain_a = [(n, t) for n, _, t in assistant]
    found = [f for f in watch.findings(plain_o, plain_a) if f["kind"] in ("frustration", "pushback")]
    idx = {n: (i, t) for n, i, t in owner}
    out = []
    for f in found:
        n = f["turn"]
        start = n - 1 if n > 1 else n
        mine = watch.words(idx[n][1])
        for m, _, t in owner:
            if m >= n:
                break
            earlier = watch.words(t)
            same = " ".join(t.lower().split()) == " ".join(idx[n][1].lower().split())
            if same or (earlier and mine and len(earlier & mine) / len(earlier | mine) >= watch.SIMILAR and watch.CORRECTION.search(t)):
                start = m
                break
        lo, hi = idx[start][0], idx[n][0]
        burn = sum(c for i, c in cost.items() if lo < i <= hi)
        moves = " ".join(t for _, i, t in [a for a in assistant if lo < a[1] < hi][-MOVES:])
        kind = "interrupt" if idx[n][1].startswith("[Request interrupted") else f["kind"]
        out.append({"kind": kind, "turn": n, "start": start, "burn": burn, "quote": " ".join(idx[n][1].split())[:110],
                    "text": " ".join([idx[start][1], idx[n][1], moves]).lower()})
    return out


def attribute(event, rows):
    """The row whose words the event text hits most; ties go to the first row in table order, no hit is None."""
    best, top = None, 0
    for r in rows:
        words = [w for w in re.split(r"[|]", r["words"].lower()) if w]
        hits = sum(1 for w in words if re.search(rf"(?<![a-z0-9]){re.escape(w)}", event["text"]))
        if hits > top:
            best, top = r, hits
    return best


def rank(rows, paths, labeled=None):
    labeled = labeled or {}
    aside = {}
    per, unattributed, total, interrupts = {}, [0, 0], [0, 0], [0, 0]
    counted = set()
    for p in paths:
        owner, assistant, cost = parse(p)
        for e in events(owner, assistant, cost):
            key = (e["quote"], e["burn"])
            if key in counted:  # a resumed or forked session replays its parent's rows: one event, counted once
                continue
            counted.add(key)
            total[0] += 1
            total[1] += e["burn"]
            if e["kind"] == "interrupt":  # an Esc during a run is not an ask restated: counted, never ranked
                interrupts[0] += 1
                interrupts[1] += e["burn"]
                continue
            lab = labeled.get((Path(p).stem[:8], e["turn"]))
            if lab and lab["class"] in ("environment", "not-an-ask"):  # a physical defect or no ask: reported, never prompted around
                a = aside.setdefault(lab["class"], [0, 0])
                a[0] += 1
                a[1] += e["burn"]
                continue
            r = next((x for x in rows if x["id"] == lab["row"]), None) if lab else attribute(e, rows)
            if r is None:
                unattributed[0] += 1
                unattributed[1] += e["burn"]
                continue
            d = per.setdefault(r["id"], {"row": r, "events": 0, "burn": 0, "sessions": set(), "samples": []})
            d["samples"].append((e["burn"], e["kind"], Path(p).stem[:8], e["quote"]))
            d["events"] += 1
            d["burn"] += e["burn"]
            d["sessions"].add(Path(p).stem[:8])
    return per, unattributed, total, interrupts, aside


def render_rank(per, unattributed, total, interrupts, aside, top=10, show=False):
    scored = sorted(per.values(), key=lambda d: (-d["burn"], d["row"]["id"]))  # events times mean burn is the total burn
    lines = [f"rank: {total[0] - interrupts[0]} asks restated, {total[1] - interrupts[1]:,} tokens burned · {interrupts[0]} interrupts ({interrupts[1]:,} tokens) set aside · unattributed {unattributed[0]} events, {unattributed[1]:,} tokens"]
    for cls, (n, burn) in sorted(aside.items()):
        lines.append(f"set aside: {n} {cls} events ({burn:,} tokens)" + (" — an environment defect: stop and report it, never prompt around it" if cls == "environment" else ""))
    lines.append("none rows, events times burn:")
    n = 0
    for d in scored:
        if d["row"]["observable"] != "none":
            continue
        n += 1
        if n > top:
            break
        lines.append(f"  {n}. {d['row']['id']} · {d['events']} events × {d['burn'] // d['events']:,} mean burn = {d['burn']:,} tokens · {len(d['sessions'])} sessions")
        if show:
            for burn, kind, sid, quote in sorted(d["samples"], reverse=True)[:3]:
                lines.append(f"       {kind} {sid} {burn:,}: {quote}")
    covered = [d for d in scored if d["row"]["observable"] != "none"]
    lines.append(f"covered rows that still drew pushback: {sum(d['events'] for d in covered)} events, {sum(d['burn'] for d in covered):,} tokens")
    for d in covered[:5]:
        lines.append(f"  {d['row']['id']} ({d['row']['observable']}) · {d['events']} events, {d['burn']:,} tokens")
    return lines


def main(argv, out=print):
    root, args, top, show = ".", [], 10, False
    it = iter(argv[1:])
    for a in it:
        if a == "--root":
            root = next(it)
        elif a == "--show":
            show = True
        elif a == "--top":
            top = int(next(it))
        else:
            args.append(a)
    if argv[:1] == ["gates"]:
        for g in gates(root):
            out(f"{g['id']} · {g['role']} · {g['script']} · {g['event'] or 'no hook'} · {g['status']}")
        return 0
    rows = table(root)
    if argv[:1] == ["table"]:
        lines, failed = render_table(rows)
        for l in lines:
            out(l)
        return 1 if failed else 0
    if argv[:1] == ["audit"]:  # a skeleton per prose gate: it prints its line, and the line says nothing was checked
        for r in rows:
            if r["kind"] == "fence" and r["observable"] == "none":
                out(f"audit: {r['id'].removeprefix('fence:')} inconclusive no compiled check yet; prose gate")
        return 0
    if argv[:1] == ["rank"]:
        paths = [p for a in args for p in sorted(glob.glob(a))]
        if not paths:
            out("rank: FAIL: no transcript matched")
            return 1
        for l in render_rank(*rank(rows, paths, labels(root)), top=top, show=show):
            out(l)
        return 0
    out("usage: coverage.py table|gates|rank [TRANSCRIPT...] [--root DIR] [--top N]")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
