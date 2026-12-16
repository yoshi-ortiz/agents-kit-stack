"""audit evidence: rebuild session and owner-repeat counts from raw Claude transcripts and the verbatim requirements file.

  python3 .harness/evals/audit/evidence.py <out-dir>

Reads ~/.claude/projects/*cyber-skills* and *homelab-infra* (worktrees included), assistant `usage` fields and owner turns.
It writes <out-dir>/sessions.csv and <out-dir>/summary.txt. No cooking record and no LAB summary is read.
Owner repeat (PREREG.md): the same normalised owner message (lowercased, punctuation stripped, ticket ids kept) twice in one
project, with an assistant turn between. Exact match is the pre-registered count; a looser overlap count is printed apart,
labelled not pre-registered.
"""
import csv
import json
import re
import sys
from datetime import datetime
from pathlib import Path

HOME = Path.home() / ".claude" / "projects"
ROOT = Path(__file__).absolute().parents[3]
SINCE = "2026-11-27"
NAMES = ("cyber-skills", "homelab-infra")
TAG = re.compile(r"^\s*<(bash-|command-|local-command|system-reminder|task-notification|session-mentions|ide_)", re.I)


def norm(text):
    return " ".join(re.sub(r"[^a-z0-9\- ]+", " ", text.lower()).split())


def owner_text(d):
    if d.get("type") != "user" or d.get("isSidechain"):
        return None
    c = d.get("message", {}).get("content")
    if isinstance(c, list):
        if any(b.get("type") == "tool_result" for b in c if isinstance(b, dict)):
            return None
        c = " ".join(b.get("text", "") for b in c if isinstance(b, dict) and b.get("type") == "text")
    if not isinstance(c, str) or TAG.match(c) or c.startswith("[Request interrupted") or d.get("isMeta"):
        return None
    return c.split("\n\n<system-reminder>")[0].strip() or None


def session(path):
    usage, owners, first, last, assistants = {}, [], None, None, 0
    for line in path.open(errors="replace"):
        try:
            d = json.loads(line)
        except ValueError:
            continue
        ts = d.get("timestamp")
        if ts:
            first, last = first or ts, ts
        if d.get("type") == "assistant":
            m = d.get("message", {})
            u = m.get("usage")
            if u:
                usage[m.get("id") or d.get("uuid")] = u
            assistants += 1
        t = owner_text(d)
        if t:
            owners.append((ts, t, assistants))
    inp = sum(u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0) + u.get("cache_read_input_tokens", 0) for u in usage.values())
    out = sum(u.get("output_tokens", 0) for u in usage.values())
    return {"first": first, "last": last, "calls": len(usage), "input": inp, "output": out, "owners": owners, "assistants": assistants}


def jaccard(a, b):
    a, b = set(a.split()), set(b.split())
    return len(a & b) / len(a | b) if a and b else 0.0


def repeats(msgs):
    """msgs: [(ts, text, assistants_seen)] in time order for one project. (exact, loose) repeat counts."""
    exact = loose = 0
    seen = []
    for ts, text, n in msgs:
        k = norm(text)
        if len(k.split()) < 4:
            continue
        between = [p for p in seen if p[1] < n]
        if any(p[0] == k for p in between):
            exact += 1
        elif any(jaccard(p[0], k) >= 0.6 for p in between):
            loose += 1
        seen.append((k, n))
    return exact, loose


def exact_repeats(msgs):
    seen, hits = [], []
    for ts, text, n in msgs:
        k = norm(text)
        if len(k.split()) >= 4 and any(p[0] == k and p[1] < n for p in seen):
            hits.append((ts, text, n))
        seen.append((k, n))
    return hits


def main(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    rows, per_project = [], {}
    for proj in sorted(HOME.iterdir()):
        name = next((n for n in NAMES if n in proj.name), None)
        if not name:
            continue
        for p in sorted(proj.glob("*.jsonl")):
            s = session(p)
            if not s["first"] or s["first"][:10] < SINCE:
                continue
            rows.append({"project": name, "dir": proj.name, "session": p.stem, "first": s["first"], "last": s["last"],
                         "calls": s["calls"], "input": s["input"], "output": s["output"], "owner_turns": len(s["owners"])})
            per_project.setdefault(name, []).append((s["first"], s["assistants"], s["owners"]))
    with open(out / "sessions.csv", "w", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    lines = [f"transcripts since {SINCE}: {len(rows)} sessions, generated {datetime.now().isoformat(timespec='seconds')}"]
    for name in NAMES:
        rs = [r for r in rows if r["project"] == name]
        lines.append(f"{name}: {len(rs)} sessions, {sum(r['calls'] for r in rs)} calls, input {sum(r['input'] for r in rs)}, "
                     f"output {sum(r['output'] for r in rs)}, owner turns {sum(r['owner_turns'] for r in rs)}")
    # owner repeats per project: order by time, an assistant turn separates any two sessions
    for name, sessions in per_project.items():
        offset, spaced, seen_msgs = 0, [], set()
        for _, total, owners in sorted(sessions, key=lambda x: x[0]):
            fresh = [(ts, t, n) for ts, t, n in owners if (ts, t) not in seen_msgs]   # a resumed session replays old turns
            seen_msgs.update((ts, t) for ts, t, _ in fresh)
            spaced += [(ts, t, offset + n) for ts, t, n in fresh]
            offset += total + 1   # a session boundary counts as an assistant turn between owner messages
        ex, lo = repeats(spaced)
        dump = out / f"repeats-{name}.txt"
        dump.write_text("\n".join(f"{ts}\t{t[:160]!r}" for ts, t, _ in exact_repeats(spaced)) + "\n")
        lines.append(f"owner repeats in {name} transcripts: exact {ex} (pre-registered rule), looser overlap {lo} (not pre-registered)")
    req = (ROOT / "context" / "requirements.md").read_text()
    blocks = [norm(b) for b in re.findall(r"^> (.+)$", req, re.M)]
    rcount = len(re.findall(r"^## R\d+ ", req, re.M))
    lines.append(f"requirements.md: {rcount} verbatim R blocks, exact repeated lines {len(blocks) - len(set(blocks))}")
    pits = [json.loads(l) for l in (ROOT / ".harness" / "pits.jsonl").open()]
    lines.append(f".harness/pits.jsonl: {len(pits)} rows, input {sum(r['input'] for r in pits)} (a derived ledger; compare, not trusted)")
    (out / "summary.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main(sys.argv[1])
