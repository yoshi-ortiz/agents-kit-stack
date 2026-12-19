"""replay: one command that replays the owner's logged facepalms and prints, per failure class, how many a registered gate caught, missed and let return.

  python3 replay.py --gate [GATE.py]        run the gate (default askgate.py at HEAD) on every mined real case: per class, bad blocked, good wrongly blocked
  python3 replay.py [ROOT] [--held-out]     table (fit rows by default, the 30% held out with the flag): class, total, caught, missed, returned (same input, same numbers)
caught = the facepalm carries a registered gate (`coverage.py gates`); missed = it has none; returned = it came after an earlier
facepalm of the same class that already had a gate, so that gate did not stop it. Classes come from the owner's own wordings.
Reads `.harness/facepalms/*.jsonl` only. Stdlib, no model.
"""
import re
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import facepalm  # noqa: E402

CLASSES = (
    ("no-words", r"\A\s*\Z"),
    ("stopped-tool", r"interrupted by user for tool use"),
    ("interrupted", r"Request interrupted"),
    ("session-pointer", r"session-mentions|^@\["),
    ("off-definition", r"psicotic|psychotic|behave as defined"),
    ("self-helpless", r"helples|no tool can"),
    ("voice-misread", r"voice call"),
    ("misread-target", r"chaos|CONTEXT/|\bDIR\b|root context|unslop|ubiquitous"),
    ("wrong-format", r"\bcsv\b|blockcode|render"),
    ("decides-for-owner", r"declared|decided for|split it from"),
    ("asks-decided", r"\bask|question|approval"),
    ("prose-not-delivery", r"prose|nothing is implemented|recap|under.?deliver"),
    ("wrong-role", r"goldfish|nested|nest|campus|CTO|started the|relay"),
    ("unverified-claim", r"\bUI\b|claim|advertised|enforced|without (checking|reading)|ghost|verified|hallucinat"),
    ("owner-brief", r"emoji|button|brief|poll|widget|legib"),
)


def held_out(row):
    """30% of the facepalms, fixed by a hash of their words, so classes are fit on the other 70% and scored on these."""
    return zlib.crc32(row.get("what", "").encode()) % 10 < 3


def classify(what):
    for name, pattern in CLASSES:
        if re.search(pattern, what, re.I):
            return name
    return "other"


def unique(data):
    """One mistake the hooks logged twice (typed, then the attached copy) counts once, by its words without markup."""
    seen, out = set(), []
    for r in data:
        key = re.sub(r"<!-- attach -->|^\s*>\s?|\W+", "", r.get("what", "")[:200], flags=re.M).lower()[:60]
        if not any(key.startswith(k) or k.startswith(key) for k in seen):
            seen.add(key)
            out.append(r)
    return out


def table(data, gates):
    out = {}
    seen = {}
    for r in data:
        c = classify(r.get("what", ""))
        row = out.setdefault(c, {"total": 0, "caught": 0, "missed": 0, "returned": 0})
        row["total"] += 1
        got = r.get("rule") in gates
        row["caught" if got else "missed"] += 1
        if seen.get(c):
            row["returned"] += 1
        seen[c] = seen.get(c) or got
    return out


def run_gate(cases, mod):
    """Run a gate on real cases (the owner's order, the reply, what he said next). Per class of what he said: bad cases and how many the gate blocked."""
    import cook
    stop_cases = [c for c in cases if "tool" not in c]
    out = {}
    for name, c in [(classify(c.get("said", "")), c) for c in stop_cases] + [("all", c) for c in stop_cases]:
        row = out.setdefault(name, {"bad": 0, "blocked": 0, "good": 0, "false_alarms": 0})
        hit = cook.blocks(mod, c)
        if c["bad"]:
            row["bad"] += 1
            row["blocked"] += hit
        elif name == "all":
            row["good"] += 1
            row["false_alarms"] += hit
    return out


def gate_report(gate="skills/fix/scripts/askgate.py"):
    import cook
    t = run_gate(cook.read(), cook.load(gate, "HEAD"))
    lines = [f"{'class':20} bad blocked  (gate {gate} at HEAD)"]
    lines += [f"{c:20} {v['bad']:3} {v['blocked']:7}" for c, v in sorted(t.items(), key=lambda kv: -kv[1]["bad"]) if c != "all" and v["bad"]]
    a = t.get("all", {"bad": 0, "blocked": 0, "good": 0, "false_alarms": 0})
    lines.append(f"{'all':20} {a['bad']:3} {a['blocked']:7}  good cases wrongly blocked: {a['false_alarms']} of {a['good']}")
    return "\n".join(lines)


def report(root, held=False):
    data = unique([r for r in facepalm.rows(root) if held_out(r) == held])
    t = table(data, facepalm.rules(root))
    lines = [f"{'class':20} total caught missed returned"]
    for c, v in sorted(t.items(), key=lambda kv: -kv[1]["total"]):
        lines.append(f"{c:20} {v['total']:5} {v['caught']:6} {v['missed']:6} {v['returned']:8}")
    lines.append(f"{'all':20} {sum(v['total'] for v in t.values()):5} {sum(v['caught'] for v in t.values()):6} "
                 f"{sum(v['missed'] for v in t.values()):6} {sum(v['returned'] for v in t.values()):8}")
    return "\n".join(lines)


if __name__ == "__main__":
    if "--gate" in sys.argv:
        rest = [a for a in sys.argv[1:] if not a.startswith("-")]
        print(gate_report(*rest))
        sys.exit(0)
    root = next((a for a in sys.argv[1:] if not a.startswith("-")), Path(__file__).resolve().parents[3])
    print(report(root, "--held-out" in sys.argv))
