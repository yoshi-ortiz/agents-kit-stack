"""The one way a session calls him: the shift card (spend, line of command, tickets) and at least one button that says what it is.

  python3 adk/summon.py CAMPUS '{"item": "what it is", "question": "¿...?", "yes": "what a yes changes", "no": "what a no leaves", "recommend": "yes"}' ...

It writes summon.json and summon.html in ~/.claude/adk/state/CAMPUS and says what to call next. A summon that lacks a part of summon.schema.json is refused."""
import html
import json
import os
import re
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

import flow
import pool
import score

ADK = Path.home() / ".claude/adk"
SCHEMA = Path(__file__).with_name("summon.schema.json")
SEATS = ("babysitter", "adk cooker", "campus lead", "goldfish", "helper")
WORDS = {
    "spanish": {"title": "Tarjeta de turno", "from": "Desde la marca de las {}", "part": "Cada barra es su parte del total.", "share": "Cada barra es su parte del gasto de su cuenta.", "tank": "Tanque y gasto", "at": "del tanque de la app de escritorio, en esa marca", "stop": "Tope {} %", "spent": "{}, desde esa marca", "line": "Gasto por línea de mando", "departments": "Tickets por campus", "levers": "Tu decisión en {}", "green": "Verdes", "red": "Rojos", "blocked": "Parados",
                "yes": "Sí", "no": "No", "best": "Recomendado", "press": "Contesta con los botones del chat.", "where": "Campus", "none": "Nada desde la última marca", "desktop": "App de escritorio", "cli": "Línea de comandos", "antigravity": "Antigravity", "cost": "Gasto", "chats": "Chats", "note": "Dólares a precio de lista. Cada cuenta tiene su propio tanque.",
                "babysitter": "Babysitter", "adk cooker": "Cocinero del kit", "campus lead": "Líder de campus", "goldfish": "Goldfish", "helper": "Ayudante"},
    "": {"title": "Shift card", "from": "Since the {} mark", "part": "Each bar is its part of the total.", "share": "Each bar is its part of what its account spent.", "tank": "Tank and spend", "at": "of the desktop app's tank, at that mark", "stop": "Stop at {} %", "spent": "{}, since that mark", "line": "Spend by line of command", "departments": "Tickets by campus", "levers": "Your decision in {}", "green": "Green", "red": "Red", "blocked": "Blocked",
         "yes": "Yes", "no": "No", "best": "Recommended", "press": "Answer with the buttons in the chat.", "where": "Campus", "none": "Nothing since the last mark", "desktop": "Desktop app", "cli": "Command line", "antigravity": "Antigravity", "cost": "Spent", "chats": "Chats", "note": "US dollars at list price. Each login has its own tank.",
         "babysitter": "Babysitter", "adk cooker": "Kit cooker", "campus lead": "Campus lead", "goldfish": "Goldfish", "helper": "Helper"}}
STOP = 95  # percent of the tank: he wants work until here
KINDS = {"object": dict, "array": list, "string": str, "integer": int, "number": (int, float), "null": type(None)}


def faults(value, schema, at="summon"):
    """Where this value breaks the schema. It reads only the keywords summon.schema.json uses."""
    kinds = schema.get("type", [])
    kinds = [kinds] if isinstance(kinds, str) else kinds
    if kinds and (isinstance(value, bool) or not any(isinstance(value, KINDS[k]) for k in kinds)):
        return [f"{at} is not {' or '.join(kinds)}"]
    if "enum" in schema and value not in schema["enum"]:
        return [f"{at} is none of {', '.join(schema['enum'])}"]
    if isinstance(value, str) and len(value.strip()) < schema.get("minLength", 0):
        return [f"{at} says too little"]
    if isinstance(value, (int, float)) and value < schema.get("minimum", value):
        return [f"{at} is below {schema['minimum']}"]
    if isinstance(value, list):
        return [f"{at} has none"] * (len(value) < schema.get("minItems", 0)) + [f for i, one in enumerate(value) for f in faults(one, schema.get("items", {}), f"{at}[{i}]")]
    if isinstance(value, dict):
        known = schema.get("properties", {})
        return [f"{at} lacks {k}" for k in schema.get("required", []) if k not in value] + [f"{at} has {k}, which is not in the schema" for k in value if k not in known] + [f for k in value if k in known for f in faults(value[k], known[k], f"{at}.{k}")]
    return []


def read(path):
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return {}


def last_mark():
    """The newest 10 % mark of the tank, or {}."""
    try:
        return max(map(json.loads, (ADK / "marks.jsonl").read_text().splitlines()), key=lambda r: r["ts"])
    except (OSError, ValueError, KeyError):
        return {}


def tickets(since):
    """{campus: its runs since then, green, red or blocked}: a run that stopped, that no app could take, and an open gap of the pool are blocked."""
    start, found = datetime.fromisoformat(since[:19] + "+00:00").timestamp(), {}
    for path in (ADK / "runs").glob("*/run.json"):
        run = read(path) if path.stat().st_mtime >= start else {}
        if run.get("root") in (None, "", "None") or "-look-" in path.parent.name:  # a review of a page is no ticket
            continue
        steps = run.get("steps") or [{}]
        how = "green" if run.get("code") == 0 else "blocked" if run.get("code") is None or steps[-1].get("result") in (None, "down") else "red"
        found.setdefault(run["root"], Counter())[how] += 1
    for root in {*found, *map(str, flow.registered() or ())}:
        if gaps := len(pool.waiting(root, "gap")):
            found.setdefault(root, Counter())["blocked"] += gaps
    return found


def build(campus, levers, rows=None):
    mark = last_mark()
    since = mark.get("ts") or f"{datetime.now(timezone.utc) - timedelta(hours=5):%Y-%m-%dT%H:%M:%SZ}"
    logins, line = {}, {}
    for usd, tokens, login, where, seat, what in score.shift(since) if rows is None else rows:
        whole = logins.setdefault(login, {"login": login, "usd": 0, "tokens": 0})
        whole["usd"], whole["tokens"] = round(whole["usd"] + (usd or 0), 2), whole["tokens"] + tokens
        one = line.setdefault((where, seat, login), {"campus": where, "seat": seat, "login": login, "chats": 0, "usd": 0, "tokens": 0, "work": what})  # dearest first: the piece of work that cost the most names the row
        one["usd"], one["tokens"], one["chats"], one["work"] = round(one["usd"] + (usd or 0), 2), one["tokens"] + tokens, one["chats"] + 1, one["work"] or what
    return {"campus": Path(campus).name, "tank": {"since": since, "percent": mark.get("pct"), "logins": list(logins.values())},
            "line": sorted(line.values(), key=lambda s: (s["campus"], SEATS.index(s["seat"]))),
            "departments": [{"campus": Path(root).name, "green": n["green"], "red": n["red"], "blocked": n["blocked"]} for root, n in sorted(tickets(since).items())], "levers": levers}


def words():
    from rules import language
    return WORDS.get(language(), WORDS[""])


STYLE = """:root{color-scheme:light dark;--bg:#f6f5f1;--ink:#1d1f1c;--soft:#5d625a;--rule:#d9d7cf;--card:#fff;--pick:#1f5fae;--bar:#2a78d6;--track:#d5d2c8;--ok:#0aac23;--wait:#fbb315;--bad:#dc3c3d}
@media(prefers-color-scheme:dark){:root{--bg:#141614;--ink:#eceee8;--soft:#a4aaa0;--rule:#3b403a;--card:#1c1f1c;--pick:#8fbcf2;--bar:#3987e5;--track:#454a43}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 -apple-system,system-ui,sans-serif;font-variant-numeric:tabular-nums}
main{max-width:1080px;margin:0 auto;padding:32px 16px 48px;display:grid;gap:16px}h1{font-size:24px;line-height:1.2;margin:0}header p{margin:4px 0 0;color:var(--soft)}
section{background:var(--card);border:1px solid var(--rule);border-radius:12px;padding:24px;min-width:0}h2{font-size:18px;line-height:1.3;margin:0 0 16px}.note{color:var(--soft);font-size:14px;margin:16px 0 0}
.lever+.lever{margin-top:24px;padding-top:24px;border-top:1px solid var(--rule)}.lever strong{display:block;font-size:34px;line-height:1.15;letter-spacing:-.02em;text-wrap:balance}.lever p{margin:12px 0 16px}
.lever dl{margin:0;display:grid;gap:12px}.lever dl div{border:1px solid var(--rule);border-radius:8px;padding:12px 16px}.lever dl .best{border-color:var(--pick);background:color-mix(in srgb,var(--pick) 8%,var(--card))}dt{font-weight:600}dd{margin:4px 0 0}dt em{background:var(--pick);color:var(--card);border-radius:4px;padding:2px 8px;font-style:normal;font-size:14px;line-height:1.3;margin-left:8px}
.kpi{display:flex;flex-wrap:wrap;align-items:baseline;gap:0 8px;margin:0}.kpi b{font-size:20px;line-height:1.2}.lead b{font-size:28px;letter-spacing:-.01em}.kpi+.note,.spend{margin-top:24px}.spend{display:grid;gap:16px}.spend b,.spend small{flex-basis:100%}.spend small{margin-top:4px;color:var(--soft);font-size:14px}
.gauge{position:relative;height:12px;margin:12px 0 8px;border-radius:4px;background:var(--track)}.gauge i{display:block;height:100%;border-radius:4px;background:var(--bar)}.gauge i.near{background:var(--wait)}.gauge i.over{background:var(--bad)}.gauge span{position:absolute;top:-4px;height:20px;border-left:2px solid var(--ink)}.stop{margin:0;padding-right:5%;text-align:right;color:var(--soft);font-size:14px}
table{width:100%;border-collapse:collapse}td,th{padding:0;text-align:left;vertical-align:top}th{padding-bottom:12px;font-size:14px;font-weight:400;color:var(--soft);vertical-align:bottom}th b{display:block;font-size:20px;line-height:1.2}th b:not(.zero){color:var(--ink)}td b{font-weight:600}td small{display:block;margin-bottom:8px;color:var(--soft);font-size:14px;text-wrap:pretty}.n{text-align:right;padding-left:16px;white-space:nowrap}.zero{color:var(--soft)}
tbody tr:first-child td{padding-top:16px}tbody tr:first-child td{border-top:1px solid var(--rule)}tbody tr+tr td{padding:4px 0 16px}.login th{padding:16px 0 12px;border-top:2px solid var(--soft);font-size:16px;color:var(--ink);font-weight:600}.login:first-child th{padding-top:0;border:0}.login small{display:block;font-size:14px;font-weight:400;color:var(--soft)}.login .n{padding-left:16px}tbody:last-child tr+tr td{padding-bottom:0}
.bars{display:flex;gap:2px;height:8px;border-radius:4px;overflow:hidden;background:var(--track)}.bars i{min-width:4px;background:var(--bar)}.bars i:last-child{border-radius:0 4px 4px 0}.bars i:only-child{border-radius:4px}.bars i+i{box-shadow:-2px 0 var(--card)}.key{display:inline-block;width:8px;height:8px;border-radius:2px;margin-right:6px}.bars .green,.key.green{background:var(--ok)}.bars .blocked,.key.blocked{background:var(--wait)}.bars .red,.key.red{background:var(--bad)}
@media(max-width:859px){.col{display:contents}.col+.col section:first-child{order:1}.col section{order:2}.col+.col section+section{order:3}}
@media(min-width:860px){main{grid-template-columns:3fr 2fr}header,.ask{grid-column:1/-1}.lever dl{grid-template-columns:1fr 1fr}.col{display:grid;gap:16px;align-content:start}}"""


def plain(title):
    """The name of a chat without its emojis or the ids of other chats, at most 70 letters."""
    return " ".join(re.sub(r"\b[0-9a-f]{8}-[0-9a-f-]+|[^\w\s.,:;()/$%&'\"¿?¡!+-]", "", title).split())[:70]


def page(card, w):
    """The card as one HTML file: the decision first, then what it cost, who worked and what came of it."""
    e = lambda text: html.escape(str(text))
    choice = lambda v, k: f"<div{' class=best' if v['recommend'] == k else ''}><dt>{w[k]}{' <em>' + w['best'] + '</em>' if v['recommend'] == k else ''}</dt><dd>{e(v[k])}</dd></div>"
    levers = "".join(f"<div class=lever><strong>{e(v['question'])}</strong><p>{e(v['item'])}</p><dl>{choice(v, 'yes')}{choice(v, 'no')}</dl></div>" for v in card["levers"])
    none = f"<p class=note>{w['none']}</p>"
    unit = lambda x: "tokens" if x["login"] == "antigravity" else "usd"  # its transcript holds tokens and no price: $0.00 would be false
    money = lambda x: f"{x['tokens'] / 1e6:,.1f}\u00a0M tokens" if unit(x) == "tokens" else f"${x['usd']:,.2f}"
    wide = lambda n, most: f"width:{100 * n / most:.1f}%"
    spend = "".join(f"<div class=kpi><b>{money(x)}</b><small>{w['spent'].format(w[x['login']])}</small></div>" for x in card["tank"]["logins"])
    spent = {x["login"]: x[unit(x)] or 1 for x in card["tank"]["logins"]}  # a bar is the part of its own total: two logins are never added
    bar = lambda s: f"<div class=bars aria-hidden=true>{f'<i style={wide(s[unit(s)], spent[s['login']])}></i>' if s[unit(s)] else ''}</div>"
    row = lambda s: f"<tbody><tr><td><b>{w[s['seat']]}</b>, {e(s['campus'])}</td><td class=n>{s['chats']}</td><td class=n>{money(s)}</td></tr><tr><td colspan=3>{f'<small>{e(plain(s['work']))}</small>' if s['work'] else ''}{bar(s)}</td></tr></tbody>"
    line = ""  # one group for each login, under its own total
    for x in sorted(card["tank"]["logins"], key=lambda x: (-x["usd"], -x["tokens"])):
        mine = sorted((s for s in card["line"] if s["login"] == x["login"]), key=lambda s: (-s["usd"], -s["tokens"]))
        line += f"<tbody class=login><tr><th>{w[x['login']]}</th><th class=n>{sum(s['chats'] for s in mine)}<small>{w['chats']}</small></th><th class=n>{money(x)}<small>{w['cost']}</small></th></tr></tbody>{''.join(map(row, mine))}"
    states = "green", "blocked", "red"  # green and red never touch: some eyes do not tell them apart
    count = {k: sum(d[k] for d in card["departments"]) for k in states}
    done = "".join(f"<tbody><tr><td><b>{e(d['campus'])}</b></td>{''.join(f'<td class=\"n{'' if d[k] else ' zero'}\">{d[k]}</td>' for k in states)}</tr>"
                   f"<tr><td colspan=4><div class=bars aria-hidden=true>{''.join(f'<i class={k} style={wide(d[k], sum(count.values()))}></i>' for k in states if d[k])}</div></td></tr></tbody>" for d in card["departments"])
    total = "".join(f"<th class=n><b{'' if count[k] else ' class=zero'}>{count[k]}</b><span class='key {k}'></span>{w[k]}</th>" for k in states)
    full = card["tank"]["percent"]
    at = f"{datetime.fromisoformat(card['tank']['since'][:19] + '+00:00').astimezone():%H:%M}"
    gauge = f"<div class='kpi lead'><b>{round(full)} %</b> {w['at']}</div><div class=gauge><i class={'over' if full >= STOP else 'near' if full >= STOP - 10 else 'far'} style={wide(min(full, 100), 100)}></i><span style=left:{STOP}%></span></div><p class=stop>{w['stop'].format(STOP)}</p>" if full is not None else ""
    return (f"<!doctype html><html lang={'es' if w is WORDS['spanish'] else 'en'}><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><title>{w['title']}</title><style>{STYLE}</style><main>"
            f"<header><h1>{w['title']}</h1><p>{w['from'].format(at)}</p></header><section class=ask><h2>{w['levers'].format(e(card['campus']))}</h2>{levers}<p class=note>{w['press']}</p></section><div class=col>"
            f"<section><h2>{w['line']}</h2>" + (f"<table>{line}</table><p class=note>{w['share']}</p>" if line else none) + "</section></div>"
            f"<div class=col><section><h2>{w['tank']}</h2>{gauge}<div class=spend>{spend}</div>{'' if spend else none}<p class=note>{w['note']}</p></section>"
            f"<section><h2>{w['departments']}</h2>" + (f"<table><thead><tr><th>{w['where']}</th>{total}</tr></thead>{done}</table><p class=note>{w['part']}</p>" if done else none) + "</section></div></main></html>\n")


def own(path):
    """This file is a card exactly as this module draws it: its design was judged once, and only its figures change."""
    path = Path(path)
    card = read(path.with_suffix(".json")) if path.name == "summon.html" else {}
    try:
        return bool(card) and not faults(card, read(SCHEMA)) and path.read_text() == page(card, words())
    except (OSError, KeyError, TypeError):
        return False


def questions(card, w):
    """The same levers as the input of AskUserQuestion, the recommended option first."""
    return {"questions": [{"header": w["levers"][:12], "question": f"{v['item'].strip().rstrip('.')}. {v['question']}", "multiSelect": False,
                           "options": sorted(({"label": w[k] + (f" ({w['best']})" if v["recommend"] == k else ""), "description": v[k]} for k in ("yes", "no")), key=lambda o: "(" not in o["label"])} for v in card["levers"]]}


def host(env=os.environ):
    """`wizard` where the host draws MCP Apps, `maybe` in the Claude desktop app, where the tool list says it, and `page` where it draws none."""
    return "wizard" if not env.get("CLAUDECODE") else "maybe" if env.get("CLAUDE_CODE_ENTRYPOINT") == "claude-desktop" else "page"


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    root = Path(argv[0]).expanduser().resolve()
    try:
        levers = [json.loads(one) for one in argv[1:]]
    except ValueError as broken:
        print(f"refused: a lever is not JSON: {broken}")
        return 2
    if wrong := [f for i, one in enumerate(levers) for f in faults(one, read(SCHEMA)["properties"]["levers"]["items"], f"lever {i + 1}")]:
        print("refused: " + "; ".join(wrong))
        return 2
    card, w, folder = build(root, levers), words(), ADK / "state" / root.name
    if wrong := faults(card, read(SCHEMA)):
        print("refused: " + "; ".join(wrong))
        return 1
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "summon.json").write_text(json.dumps(card, ensure_ascii=False, indent=1) + "\n")
    (folder / "summon.html").write_text(page(card, w))
    proposal, brief = read(folder / "shift.json").get("proposal"), read(folder / "brief.json").get("briefUri")
    wizard = json.dumps({"campus": str(root), "briefUri": brief, "proposal": proposal}, ensure_ascii=False) if proposal and brief else ""
    how, shown = host(), f"show him {folder / 'summon.html'} (SendUserFile, or a link)"
    if wizard and how != "page":
        print(f"1. {'Call' if how == 'wizard' else 'If open_wizard is in your tools, call'} open_wizard with {wizard}" + ("" if how == "wizard" else f"; if not, {shown}."))
    else:
        print(f"1. {shown[0].upper()}{shown[1:]}.")
    print(f"2. Call {'ask_question' if how == 'wizard' else 'AskUserQuestion'} with {json.dumps(questions(card, w), ensure_ascii=False)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
