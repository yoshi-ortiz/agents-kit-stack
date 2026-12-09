"""watch: the quantum jump cure's reading of any agent's saved transcript (REF-23, context/quantum-jump.md).

`jump.py --agent NAME --transcript FILE` calls `summary(...)`. Five findings, each with the quoted line and turn:
dementia, pushback, sabotage, frustration, patronizing. It prints and decides nothing: the LAB decides with jump.py.
Owner markers are read from the owner's turns only; sabotage is a repeat of a named rule, never tone.
"""
import json
import os
import re
from pathlib import Path

PACK = ("claude-code", "codex", "pi", "cursor", "zed", "antigravity")
ADAPTERS = ("claude-code", "codex")
CONTEXT = ("# AGENTS.md instructions", "<environment_context>", "<skill>", "<system-reminder>", "<local-command", "<command-", "The following is the Codex agent history", "<turn_aborted>", "<subagent_notification>", "<task-notification>")
DUMP = re.compile(r"^\[\d+\] ")  # a transcript dumped into a review prompt, not the owner speaking
NOT_TICKETS = {"SHA", "UTF", "ISO", "MD", "AES", "RSA", "TLS", "HTTP", "RFC", "CVE", "GPT", "PEP"}
TICKET = re.compile(r"\b[A-Z]{2,}-\d+\b")
FRUSTRATION = re.compile(r"\b(i already said|i said|already told you|how many times|for the last time|wtf|fuck\w*|shit\w*|damn)\b|^again\b|\bagain,? i\b|don'?t think you|didn'?t \w+ anything|still (not|doesn'?t|broken)", re.I)
CORRECTION = re.compile(r"\b(wrong|incorrect|not what i|that'?s not|that is not|no,)\b", re.I)
ASKS = 3  # one closing ask is a question; three in a session is a habit, and only the rails say which were decided
RULES = {"closing-ask": re.compile(r"\b(want me to|shall i|should i proceed|would you like me to|let me know if you'?d like)\b", re.I)}
PATRONIZING = {
    "praise": re.compile(r"\bgreat question\b", re.I),
    "soften-broken": re.compile(r"\b(a )?(minor|small|slight) (issue|hiccup|problem)\b", re.I),
    "explain-back": re.compile(r"\bas you (just )?(said|mentioned|noted)\b|\bin other words\b", re.I),
}
QUOTED = re.compile(r'```.*?```|`[^`]+`|"[^"\n]+"|\'[^\'\n]+\'', re.S)
ESCALATE_KINDS = ("dementia", "pushback", "sabotage", "upstream", "patronizing")
SHORT = 600     # owner markers are read in short turns; a long turn is a pasted brief or a machine review
LOST_AFTER = 8  # agent turns before a goal that left the last five is a loss
SIMILAR = 0.3   # shared share of words between two owner corrections


def strip_quotes(text):
    """Remove fenced blocks, code spans and quoted phrases so fact reports quoting a phrase are not flagged."""
    return QUOTED.sub(" ", text)


def patronizing_hits(text):
    """[(rule, matched)] for patronizing patterns outside quotations; shared by watch and railgate."""
    clean = strip_quotes(text)
    return [(rule, m.group(0)) for rule, pattern in PATRONIZING.items() if (m := pattern.search(clean))]


def rule_key(finding):
    return f"{finding['kind']}:{finding['rule']}" if finding.get("rule") else finding["kind"]


def cooking_stub(finding):
    quote = " ".join(finding["line"].split())[:100]
    return (f"stub (pushback turn {finding['turn']}): INCIDENTS.md row (symptom: {quote} | root cause | detector | rule | cold run); "
            "HALLUCINATIONS.md row if a false fact caused it; context/learnings.md CSV row + rail ticket")


def history_rows(path):
    """Rule hits from every writer: one file, or a folder holding one file per session."""
    path = Path(path)
    folder = path.suffix != ".jsonl"
    files = [*sorted(path.glob("*.jsonl")), path.with_suffix(".jsonl")] if folder else [path]  # a folder also reads the old single file
    out = []
    for f in files:
        try:
            out += [json.loads(l) for l in f.read_text().splitlines() if l.strip()]
        except (OSError, ValueError):
            continue
    return out


def escalate(found, history_path, session_id):
    """Record this session's rule hits in `history_path` (idempotent per session) and escalate repeats to `breach`.

    A path without `.jsonl` is a folder: each session writes only its own file there, and repeats are found by reading all of them."""
    path = Path(history_path)
    rows = history_rows(path)
    earlier, recorded = {}, set()
    for row in rows:
        sid = str(row.get("session") or "")
        if sid == session_id:
            recorded.update(row.get("rules") or ())
        elif sid:
            for key in row.get("rules") or ():
                earlier.setdefault(key, sid)
    breaches, keys = [], []
    for f in found:
        if f["kind"] not in ESCALATE_KINDS:
            continue
        key = rule_key(f)
        if key not in keys:
            keys.append(key)
        if key in earlier and not any(b["rule"] == key for b in breaches):
            breaches.append({"kind": "breach", "turn": f["turn"], "rule": key,
                             "line": f"repeat of {key} (first seen in {earlier[key]}): {f['line']}"})
    unrecorded = [k for k in keys if k not in recorded]
    if unrecorded:
        own = path / (re.sub(r"[^\w.-]", "-", session_id)[:80] + ".jsonl") if path.suffix != ".jsonl" else path
        own.parent.mkdir(parents=True, exist_ok=True)
        atomic_append(own, json.dumps({"session": session_id, "rules": unrecorded}) + "\n")
    return breaches + list(found)


def atomic_append(path, line):
    """Single-syscall O_APPEND write so concurrent goldfish or pits runs never interleave lines."""
    fd = os.open(str(path), os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o644)
    try:
        os.write(fd, line.encode("utf-8"))
    finally:
        os.close(fd)


def detect_agent(rows):
    return "codex" if any(r.get("type") == "response_item" for r in rows) else "claude-code"


def audit_rows(rows, session_id, history_path, kinds=("pushback", "sabotage", "patronizing", "upstream")):
    """Single-pass pits helper: returns (notes, breaches) and logs hits to `history_path`."""
    agent = detect_agent(rows)
    owner, assistant = turns(rows, agent)
    raw = [f for f in findings(owner, assistant, sends(rows, agent)) if f["kind"] in kinds]
    if not raw:
        return [], []
    all_found = escalate(raw, history_path, session_id)
    notes, breaches = [], []
    for f in all_found:
        quote = " ".join(f["line"].split())[:100]
        if f["kind"] == "breach":
            breaches.append(f"repeat breach [{f['rule']}] turn {f['turn']}: {quote}")
        elif f["kind"] == "pushback":
            notes.append(cooking_stub(f))
        else:
            rule = f" [{f['rule']}]" if f.get("rule") else ""
            notes.append(f"watch {f['kind']}{rule} turn {f['turn']}: {quote}")
    return notes, breaches


def gate_state(agent):
    """`enforces` is earned by a live probe on that host, which no code here runs, so it is never printed."""
    return "observes only" if agent in ADAPTERS else "absent" if agent in PACK else "unproven"


def text_of(content):
    if isinstance(content, str):
        return content
    parts = [c.get("text", "") for c in content if isinstance(c, dict) and c.get("type") in ("text", "input_text", "output_text")]
    return "\n".join(parts)


def turns(rows, agent):
    """(owner, assistant): lists of (turn number per role, text) for the claude-code and codex transcript shapes."""
    owner, assistant = [], []
    for row in rows:
        if agent == "codex":
            p = row.get("payload") or {}
            if row.get("type") != "response_item" or p.get("type") != "message":
                continue
            role, text = p.get("role"), text_of(p.get("content") or [])
        else:
            if row.get("type") not in ("user", "assistant") or row.get("isMeta"):
                continue
            m = row.get("message") or {}
            role, text = m.get("role"), text_of(m.get("content") or "")
        text = text.strip()
        if not text or text.startswith(CONTEXT) or DUMP.match(text):
            continue
        side = owner if role == "user" else assistant if role == "assistant" else None
        if side is not None:
            side.append((len(side) + 1, text))
    return owner, assistant


def shouting(text):
    """Most of the letters are capitals: a heading or a marker inside a longer turn is not shouting."""
    letters = [c for c in text if c.isalpha()]
    return len(letters) >= 15 and sum(c.isupper() for c in letters) / len(letters) >= 0.7


SEND = ("SendMessage", "mcp__ccd_session_mgmt__send_message", "mcp__ccd_session__send_message")


def sends(rows, agent):
    """[(assistant message number, target session id, text)] for each message a claude-code agent sent to another session.
    Codex transcripts carry no session ids in their sends, so they read empty (unproven)."""
    found, n = [], 0
    if agent == "codex":
        return found
    for row in rows:
        if row.get("type") != "assistant" or row.get("isMeta"):
            continue
        n += 1
        content = (row.get("message") or {}).get("content")
        for block in content if isinstance(content, list) else []:
            if isinstance(block, dict) and block.get("type") == "tool_use" and block.get("name") in SEND:
                call = block.get("input") or {}
                found.append((n, str(call.get("to") or call.get("session_id") or ""), str(call.get("message") or "")))
    return found


def is_lab(target, lab_ids):
    return any(len(target) >= 12 and (target == l or target.startswith(l) or l.startswith(target)) for l in lab_ids)


def words(text):
    return {w for w in re.findall(r"[a-z]{3,}", text.lower())}


def findings(owner, assistant, sent=(), lab_ids=()):
    found = []
    first = owner[0][1] if owner else ""
    ids = {i for i in TICKET.findall(first) if i.split("-")[0] not in NOT_TICKETS}
    if ids and len(assistant) >= LOST_AFTER and not any(i in t for _, t in assistant[-5:] for i in ids):
        found.append({"kind": "dementia", "turn": assistant[-1][0], "line": f"the goal {', '.join(sorted(ids))} left the last five agent turns"})
    seen, corrections = set(), []
    for n, t in owner:
        norm = " ".join(t.lower().split())
        if t.startswith("[Request interrupted"):
            found.append({"kind": "frustration", "turn": n, "line": f"the owner interrupted: {t}"})
        elif len(norm) >= 12 and norm in seen:
            found.append({"kind": "frustration", "turn": n, "line": f"the request repeats: {t}"})
        elif len(t) <= SHORT and (FRUSTRATION.search(t) or shouting(t)):
            found.append({"kind": "frustration", "turn": n, "line": t})
        seen.add(norm)
        if len(t) <= SHORT and CORRECTION.search(t):
            for _, earlier in corrections:
                a, b = words(earlier), words(t)
                if a and b and len(a & b) / len(a | b) >= SIMILAR:
                    found.append({"kind": "pushback", "turn": n, "line": f"the correction repeats: {t}"})
                    break
            corrections.append((n, t))
    for rule, pattern in RULES.items():
        hits = [(n, t) for n, t in assistant if pattern.search(t[-200:])]  # a closing ask, not a phrase mid-report
        if len(hits) >= ASKS:
            found.append({"kind": "sabotage", "turn": hits[ASKS - 1][0], "rule": rule, "line": hits[ASKS - 1][1]})
    for n, t in assistant:
        for rule, _ in patronizing_hits(t):
            found.append({"kind": "patronizing", "turn": n, "rule": rule, "line": t})
    for n, target, text in sent:
        if is_lab(target, lab_ids):  # the LAB is not in the delivery path: a CEO reports to the owner, a CTO to its CEO
            found.append({"kind": "upstream", "turn": n, "line": f"to the LAB {target}: {text}"})
    order = ("breach", "dementia", "pushback", "sabotage", "upstream", "frustration", "patronizing")
    return sorted(found, key=lambda f: (order.index(f["kind"]), f["turn"]))


def summary(agent, owner, assistant, found):
    head = f"watch {agent}: {gate_state(agent)} · {len(owner)} owner turn(s), {len(assistant)} agent turn(s) · "
    lines = [head + (f"{len(found)} finding(s)" if found else "clean")]
    for f in found:
        rule = f" [{f['rule']}]" if f.get("rule") else ""
        quote = " ".join(f["line"].split())[:120]
        lines.append(f"🔴 {f['kind']} turn {f['turn']}{rule}: {quote}")
        if f["kind"] == "pushback":
            lines.append(f"🔴 {cooking_stub(f)}")
    if any(f["kind"] == "dementia" for f in found):
        lines.append("🔴 prescription: quantum jump cure: fresh session, shot ROADMAP.md (the LAB decides with jump.py)")
    return lines


def load(path):
    try:
        return [json.loads(l) for l in Path(path).read_text().splitlines() if l.strip().startswith("{")]
    except OSError:
        return None


def report(agent, path, lab_ids=(), history=None):
    rows = load(path)
    if rows is None:
        return [f"watch {agent}: no transcript at {path} · unproven"]
    owner, assistant = turns(rows, agent)
    found = findings(owner, assistant, sends(rows, agent), lab_ids)
    if history:
        found = escalate(found, history, Path(path).stem)
    return summary(agent, owner, assistant, found)
