"""facepalm: log each owner-named mistake in its own per-session file, count across sessions, and say when a rule is learned.

  python3 facepalm.py log SESSION "what happened" [GATE]  one line in .harness/facepalms/SESSION.jsonl
  python3 facepalm.py learn SESSION GATE                   give this session's open facepalms the gate that now blocks them
  python3 facepalm.py count                                merged on read: total, per gate, breaches, mistakes with no gate yet
  python3 facepalm.py scan FOLDER                          log a campus's typed FACEPALMs and interrupts from its transcripts
  python3 facepalm.py hook                                 UserPromptSubmit: log a typed FACEPALM or an interrupt at once
  python3 facepalm.py stop                                 Stop: hold the reply once per facepalm that has no gate
A facepalm is learned when a registered gate (`coverage.py gates`) blocks it; a written rule alone does not count. The same gate
twice is a breach, not a second facepalm. Stdlib, no model.
"""
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coverage  # noqa: E402

# The ledger names a mistake by its learning id; a learning counts as learned only through the registered gate that enforces it.
LEARNED = {"L-1": "ask-after-order", "L-13": "no-reask-grant"}  # L-8 (proposalgate) has no registered hook: stays written
MIN = 10  # events before a verdict can be anything but unproven, the cooking rule's floor


def rules(root):
    """The ids of the gates registered in this checkout."""
    return {g["id"] for g in coverage.gates(root) if g["status"] == "registered"}


def log(root, session, what, rule="none", ts=None):
    folder = Path(root) / ".harness/facepalms"
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / f"{session}.jsonl").open("a") as f:  # one writer per file
        f.write(json.dumps({"what": what, "rule": rule, "ts": ts or time.strftime("%Y-%m-%d"), "session": session}) + "\n")


def rows(root):
    out = []
    for f in sorted((Path(root) / ".harness/facepalms").glob("*.jsonl")):
        for line in f.read_text().splitlines():
            try:
                r = json.loads(line)
            except ValueError:
                continue
            out.append({**r, "rule": LEARNED.get(r.get("rule"), r.get("rule"))})
    return out


def count(root):
    known, data = rules(root), rows(root)
    by_rule = {}
    for r in data:
        if r.get("rule") in known:
            by_rule[r["rule"]] = by_rule.get(r["rule"], 0) + 1
    return {"total": len(data), "by_rule": by_rule, "breaches": sorted(k for k, n in by_rule.items() if n >= 2),
            "unruled": [r for r in data if r.get("rule") not in known]}


def verdict(c):
    """(unproven | learned | repeating, why): learned needs MIN facepalms, every one with a rule, and no rule broken twice."""
    if c["total"] < MIN:
        return "unproven", f"{c['total']} of the {MIN} facepalms a verdict needs"
    if c["unruled"]:
        return "unproven", f"{len(c['unruled'])} facepalms have no rule yet"
    if c["breaches"]:
        return "repeating", "rules broken more than once: " + ", ".join(c["breaches"])
    return "learned", f"{c['total']} facepalms, each with its own rule, none repeated"


PASTED = re.compile(r"<(pasted_content|system-reminder|cross-session-message|agent-message|task-notification)\b.*?</\1[^>]*>", re.S)
# a message that only relays a peer or a task carries no words of the owner's, whatever wraps it
SLASH = re.compile(r"^\s*/[\w:-]+", re.M)  # a skill command carries pasted text, not the owner's reaction
RELAYED = re.compile(r"<(cross-session-message|agent-message|task-notification)\b")


def interrupted(transcript):
    """The owner stopped the last run: the newest user row before this prompt says so."""
    try:
        lines = Path(transcript).read_text(errors="ignore").splitlines()[-20:]
    except OSError:
        return False
    for line in reversed(lines):
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if row.get("type") == "user":
            return "[Request interrupted" in json.dumps(row.get("message"))
    return False


def hook(root, event):
    """Log a typed FACEPALM or the words after an interrupt; return the note the model reads, or ''."""
    prompt = str(event.get("prompt", ""))
    typed = "" if RELAYED.search(prompt) or SLASH.search(prompt) else PASTED.sub(" ", prompt).strip()
    stopped = event.get("stopped") or interrupted(event.get("transcript_path") or "")
    if not typed or not (stopped or re.search(r"\bFACEPALM\b(?!-)|^(?i:facepalm)\b(?![.\w-])", typed)):
        return ""
    session, what = event.get("session_id") or "unknown", ("interrupted, then: " if stopped else "") + typed[:300]
    if not any(r["session"] == session and r["what"] == what for r in rows(root)):
        log(root, session, what, ts=event.get("ts"))
    return (f"Facepalm logged for session {session}. Without asking: write a test that fails on this mistake, register a gate "
            "for it, run `python3 skills/fix/scripts/facepalm.py learn SESSION GATE`, then tell the owner once: what derailed, "
            "the gate, its test.")


def scan(root, folder):
    """Log the facepalms and interrupts of every transcript in folder (a campus's ~/.claude/projects directory)."""
    for path in sorted(Path(folder).glob("*.jsonl")):
        stopped = False
        for line in path.read_text(errors="ignore").splitlines():
            try:
                row = json.loads(line)
            except ValueError:
                continue
            if row.get("type") != "user" or row.get("isMeta") or row.get("isSidechain"):
                continue
            content = (row.get("message") or {}).get("content")
            text = content if isinstance(content, str) else " ".join(c.get("text", "") for c in content or [] if isinstance(c, dict) and c.get("type") == "text")
            if "[Request interrupted" in text:
                stopped = True
            elif text.strip() and not text.lstrip().startswith(("<command", "<local", "<cross-session", "<system")):
                hook(root, {"session_id": path.stem, "prompt": text, "stopped": stopped, "ts": str(row.get("timestamp", ""))[:10]})
                stopped = False


def stop(root, event):
    """The reason to hold this Stop, once per open facepalm count, or ''."""
    session = event.get("session_id")
    known = rules(root)
    open_ = sum(r["session"] == session and r.get("rule") not in known for r in rows(root))
    mark = Path(root) / ".harness/facepalms" / f"{session}.asked"
    if event.get("stop_hook_active") or not open_ or (mark.is_file() and int(mark.read_text() or 0) >= open_):
        return ""
    mark.write_text(str(open_))
    return (f"{open_} facepalm(s) of this session have no gate. Add a failing test and a registered gate, then `facepalm.py learn "
            f"{session} GATE`. If a tool cannot block it, say so to the owner in one line.")


def learn(root, session, gate):
    path = Path(root) / ".harness/facepalms" / f"{session}.jsonl"
    if gate not in rules(root) or not path.is_file():
        return 1
    known, out = rules(root), []
    for line in path.read_text().splitlines():
        row = json.loads(line)
        out.append(json.dumps(row if row.get("rule") in known else {**row, "rule": gate}))
    path.write_text("\n".join(out) + "\n")
    return 0


def incidents(root="."):
    """Dated INCIDENTS.md table rows: [{date, title, symptom, root_cause, repair, status}]."""
    path = Path(root) / "INCIDENTS.md"
    if not path.is_file():
        return []
    out, cur_date, cur_title = [], "", ""
    for line in path.read_text(errors="replace").splitlines():
        head = re.match(r"^##\s+(\d{4}-\d{2}-\d{2}):\s*(.+?)\s*$", line)
        if head:
            cur_date, cur_title = head.group(1), head.group(2)
            continue
        if cur_date and line.startswith("|") and not re.match(r"^\|\s*(#|---)", line):
            cols = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cols) >= 5:
                out.append({"date": cur_date, "title": cur_title, "symptom": cols[1], "root_cause": cols[2], "repair": cols[3], "status": cols[4]})
    return out


def hallucinations(root="."):
    """Dated HALLUCINATIONS.md ## Log rows: [{date, claim, truth_source, rail}]."""
    path = Path(root) / "HALLUCINATIONS.md"
    if not path.is_file():
        return []
    out, in_log = [], False
    for line in path.read_text(errors="replace").splitlines():
        if line.startswith("## "):
            in_log = line.strip() == "## Log"
            continue
        if in_log and line.startswith("|") and not re.match(r"^\|\s*(?:Date\s*\||---)", line):
            cols = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cols) >= 4 and re.match(r"^\d{4}-\d{2}-\d{2}$", cols[0]):
                out.append({"date": cols[0], "claim": cols[1], "truth_source": cols[2], "rail": cols[3]})
    return out


def main(argv, root=Path(__file__).resolve().parents[3]):
    if argv[:1] == ["log"] and len(argv) >= 3:
        log(root, argv[1], argv[2], argv[3] if len(argv) > 3 else "none")
        return 0
    if argv[:1] == ["scan"] and len(argv) == 2:
        scan(root, argv[1])
        return 0
    if argv[:1] == ["learn"] and len(argv) == 3:
        return learn(root, argv[1], argv[2])
    if argv[:1] in (["hook"], ["stop"]):
        try:
            event = json.load(sys.stdin)
            why = hook(root, event) if argv[0] == "hook" else stop(root, event)
        except Exception:
            return 0  # a read error never holds the owner's prompt
        if why:
            print(why if argv[0] == "hook" else json.dumps({"decision": "block", "reason": why}))
        return 0
    c = count(root)
    print(json.dumps({**c, "unruled": [r["what"] for r in c["unruled"]]}, indent=1))
    print("verdict:", *verdict(c))
    return 1 if c["breaches"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
