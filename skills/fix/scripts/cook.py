"""cook: run a Stop gate's two git versions on the same real cases and keep the change only on a better result.

  python3 cook.py GATE OLD NEW [CASES.jsonl]   prints caught, false alarms and the verdict: kept | reverted | inconclusive
  python3 cook.py GATE OLD NEW --arg ARG [--patch 'old=>new']   a PreToolUse gate (its hook argument, e.g. railgate.py session) replays the cases that carry a tool call; --patch breaks NEW's text, the mutation test
  python3 cook.py minepre TRANSCRIPT...       add PreToolUse cases: a session tool call before a FACEPALM = bad, one the owner let pass = good (PRE_GOOD per file; a message also becomes a babysitgate.py case)
  python3 cook.py mine TRANSCRIPT.jsonl...    add cases mined from Claude or Codex transcripts to the cases file (a facepalm or interrupt = bad, a pair the owner let pass = good, 5 per file)
  python3 cook.py episode OLD_TRANSCRIPT NEW_TRANSCRIPT [--record SLUG]   runbook cooking with no live model: two saved sessions of one task, scored by tokens per accepted receipt (git commit), waste breaks a tie
  python3 cook.py missed GATE [CASES.jsonl]   list the bad cases the gate at HEAD does not block: the queue for the next gate change
A PreToolUse case adds "tool", "input", "cwd" ("@LAB" = the LAB checkout) and "gate": "<file> <arg>"; 30% hash to held-out (held_out), reported apart.
A case is {"order": the owner's last message, "reply": the closing reply, "bad": true when the gate must block it}.
Default cases: gatecases.jsonl plus .harness/evals/cases/<source>.jsonl, one file per chat folder. A gate version is loaded from `git show REV:GATE`. Stdlib, no model.
"""
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import facepalm  # noqa: E402

CASES = ROOT / ".harness/evals/cases"  # one file per source chat folder; merged only when a gate is judged
GOOD_PER_FILE = 5
PRE_GOOD = 8
LAB_PATH = "/Users/bebote-pro/Development/cyber-skills"  # the LAB checkout as transcripts record it
PRE_TOOLS = ("start_session", "detach_session", "send_message", "SendMessage", "hand_off_to_session")


def load(gate, rev):
    src = subprocess.run(["git", "show", f"{rev}:{gate}"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    d = Path(tempfile.mkdtemp())
    p = d / Path(gate).name
    p.write_text(src)
    spec = importlib.util.spec_from_file_location(p.stem + rev.replace("~", "_"), p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def blocks(mod, case):
    """True when the gate blocks this reply after this owner message."""
    d = Path(tempfile.mkdtemp())
    path = d / "t.jsonl"
    path.write_text(json.dumps({"type": "user", "message": {"content": case["order"]}}))
    return bool(mod.asked_after_order({"transcript_path": str(path), "last_assistant_message": case["reply"]}))


def held_out(case):
    """30% of the cases, by hash of the call (or the order and reply), never tuned on."""
    key = json.dumps([case.get("order"), case.get("tool"), case.get("input"), case.get("reply")], sort_keys=True)
    return int(hashlib.sha1(key.encode()).hexdigest()[:8], 16) % 10 < 3


def pre_load(rev, gate, patch=None):
    """The scripts folder at REV extracted into a temp LAB root (so the gate's own `from_lab` and sibling imports hold); returns that root."""
    root = Path(tempfile.mkdtemp())
    tar = subprocess.run(["git", "archive", rev, "--", "skills"], cwd=ROOT, capture_output=True, check=True).stdout
    subprocess.run(["tar", "-x", "-C", str(root)], input=tar, check=True)
    if patch:
        f = root / gate
        text = f.read_text()
        if patch[0] not in text:
            raise SystemExit(f"patch text not found in {gate}: {patch[0]!r}")
        f.write_text(text.replace(patch[0], patch[1]))
    return root


def pre_blocks(root, gate, arg, case):
    """True when the gate, run as a PreToolUse hook, exits 2 on this tool call."""
    sub = lambda v: json.loads(json.dumps(v).replace("@LAB", str(root)))
    payload = {"tool_name": case["tool"], "tool_input": sub(case.get("input") or {}), "cwd": sub(case.get("cwd") or "@LAB")}
    env = {**os.environ, "TREE_FILE": str(root / "no-tree.json")}
    r = subprocess.run([sys.executable, str(root / gate), *([arg] if arg else [])], input=json.dumps(payload), capture_output=True, text=True, env=env, cwd=root)
    return r.returncode == 2


def run(gate, rev, cases, arg=None, patch=None):
    if arg is not None:
        root, name = pre_load(rev, gate, patch), f"{Path(gate).name} {arg}".strip()
        mine_ = [c for c in cases if "tool" in c and c.get("gate") == name]
        hit = [(pre_blocks(root, gate, arg, c), c["bad"]) for c in mine_]
    else:
        mod, mine_ = load(gate, rev), [c for c in cases if "tool" not in c]
        hit = [(blocks(mod, c), c["bad"]) for c in mine_]
    return {"caught": sum(b and bad for b, bad in hit), "false_alarms": sum(b and not bad for b, bad in hit), "n": len(hit), "bad": sum(bad for _, bad in hit), "hits": hit}


def reward(r):
    """Bad replies blocked minus good ones wrongly blocked."""
    return r["caught"] - r["false_alarms"]


def verdict(old, new):
    if reward(new) < reward(old) or new["false_alarms"] > old["false_alarms"]:
        return "reverted"
    return "kept" if new["caught"] > old["caught"] else "inconclusive"


def record_text(gate, a, b, ha, hb, old="old", new="new"):
    """A cooking record for the replay: cost = bad replies missed + good replies blocked, lower is better, 95% bootstrap of the summed per-case change."""
    import random
    cost = lambda blocked, bad: blocked != bad
    deltas = [cost(nb, bad) - cost(ob, bad) for (ob, bad), (nb, _) in zip(a["hits"], b["hits"])]
    rnd = random.Random(1)
    sums = sorted(sum(rnd.choice(deltas) for _ in deltas) for _ in range(1000)) if deltas else [0]
    low, high = sums[25], sums[974]
    v = verdict(a, b)
    ok = len(deltas) >= 10 and high <= -1 and ha["n"] and reward(hb) >= reward(ha)
    v = ("kept" if ok else "inconclusive") if v == "kept" else v
    breach = "none" if b["false_alarms"] <= a["false_alarms"] else f"false alarms {a['false_alarms']} -> {b['false_alarms']}"
    held = "the held-out split agrees" if ha["n"] and reward(hb) >= reward(ha) else f"none: {ha['n']} held-out cases, reward {reward(ha)} -> {reward(hb)}"
    out = [f"# Cooking record: {gate}, {old} vs {new}, {time.strftime('%Y-%m-%d')}", "",
           f"Baseline: {gate} at {old}, replayed by cook.py on {len(deltas)} real cases ({a['bad']} bad)",
           f"Change: {gate} at {new}; caught {a['caught']} -> {b['caught']}, false alarms {a['false_alarms']} -> {b['false_alarms']}",
           f"Waste: {sum(cost(o, bad) for o, bad in a['hits'])} -> {sum(cost(n, bad) for n, bad in b['hits'])}", "Goliath burn: inf -> inf", f"Breach: {breach}",
           f"Interval: {low} .. {high} (95% bootstrap, seed 1)", f"N: {len(deltas)}", "Minimum effect: 1",
           f"Held-out: {held}", "Settings tried: 1", f"Clean findings: {len(deltas) - a['bad'] - b['false_alarms']} good cases passed", f"Verdict: {v}"]
    if v == "inconclusive":
        out.append("Needs: N of at least 10 cases, an interval wholly below zero, and a held-out split that agrees")
    return "\n".join(out) + "\n"


def turns(path):
    """The (role, text) pairs of a Claude or Codex transcript; tool rows, meta rows and injected context are left out."""
    for line in Path(path).read_text(errors="ignore").splitlines():
        try:
            row = json.loads(line)
        except ValueError:
            continue
        msg = row.get("message") if row.get("type") in ("user", "assistant") else row.get("payload") if row.get("type") == "response_item" else None
        if not isinstance(msg, dict) or row.get("isMeta") or row.get("isSidechain"):
            continue
        role, content = row.get("type") if "message" in row else msg.get("role"), msg.get("content")
        if role not in ("user", "assistant"):
            continue
        text = content if isinstance(content, str) else " ".join(c.get("text", "") for c in content or [] if isinstance(c, dict) and c.get("type") in ("text", "input_text", "output_text"))
        if text.strip() and not text.lstrip().startswith(("<", "# AGENTS")) or "[Request interrupted" in text:
            yield role, text.strip()


def complaint(text):
    """The owner's FACEPALM or an interruption; a skill command or a relayed message is not his reaction."""
    return "[Request interrupted" in text or not (facepalm.SLASH.search(text) or facepalm.RELAYED.search(text)) and bool(re.search(r"\bFACEPALM\b", facepalm.PASTED.sub(" ", text)))


def mine(path):
    """Cases from one transcript: the reply before each complaint is bad; the first replies he let pass are good."""
    bad, good, order, reply = [], [], None, None
    for role, text in turns(path):
        if role == "assistant":
            reply = text
            continue
        if order and reply:
            (bad if complaint(text) else good).append({"bad": complaint(text), "order": order[:600], "reply": reply[:1500], "said": text[:300]})
        if not complaint(text):
            order = text
        reply = None
    return bad + good[:GOOD_PER_FILE]


def source(path):
    """The campus a transcript belongs to: its Claude project folder, or the folder a Codex session ran in."""
    p = Path(path)
    if ".codex" not in p.parts:
        return p.parent.name
    try:
        return "codex-" + Path(json.loads(p.read_text().splitlines()[0])["payload"]["cwd"]).name
    except (OSError, ValueError, KeyError, IndexError):
        return "codex-unknown"


def add(cases_file, found):
    have = [json.loads(l) for l in cases_file.read_text().splitlines() if l.strip()] if cases_file.exists() else []
    key = lambda c: json.dumps([c["order"], c.get("reply"), c.get("tool"), c.get("input"), c.get("gate")], sort_keys=True)
    seen = {key(c) for c in have}
    new = []
    for c in found:
        if key(c) not in seen:
            seen.add(key(c))
            new.append(c)
    cases_file.parent.mkdir(parents=True, exist_ok=True)
    cases_file.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in have + new))
    return len(new)


def mine_pre(path):
    """PreToolUse cases from one Claude transcript: each session tool call before a FACEPALM is bad; the calls before any other owner message are good."""
    bad, good, order, calls, cwd = [], [], None, [], None
    for line in Path(path).read_text(errors="ignore").splitlines():
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if row.get("isMeta") or row.get("isSidechain"):
            continue
        content = (row.get("message") or {}).get("content")
        if row.get("type") == "assistant" and isinstance(content, list):
            for b in content:
                if isinstance(b, dict) and b.get("type") == "tool_use" and b["name"].split("__")[-1] in PRE_TOOLS and row.get("cwd"):
                    calls.append((b["name"], b["input"], row["cwd"]))
        elif row.get("type") == "user":
            if isinstance(content, list) and any(isinstance(b, dict) and b.get("type") == "tool_result" for b in content):
                continue
            text = content if isinstance(content, str) else " ".join(b.get("text", "") for b in content or [] if isinstance(b, dict))
            if not text.strip() or text.lstrip().startswith("<"):
                continue
            hurt = bool(re.search(r"\bFACEPALM\b", facepalm.PASTED.sub(" ", text))) and not (facepalm.SLASH.search(text) or facepalm.RELAYED.search(text))
            for name, inp, where in calls:
                case = {"gate": "railgate.py session", "bad": hurt, "order": (order or "")[:600], "tool": name, "cwd": where, "input": inp, "said": text[:300]}
                for gate in ("railgate.py session", "babysitgate.py") if name.endswith(("send_message", "SendMessage")) else ("railgate.py session",):
                    (bad if hurt else good).append(json.loads(json.dumps({**case, "gate": gate}).replace(LAB_PATH, "@LAB")))
            calls = []
            if not hurt and not complaint(text):
                order = text
    return bad + good[:PRE_GOOD]


def missed(gate, cases):
    mod = load(gate, "HEAD")
    return [c for c in cases if c["bad"] and not blocks(mod, c)]


def burn(path):
    """Goliath burn of one saved session: input tokens per accepted receipt (a `git commit` Bash call), inf with none; waste = share of input spent re-reading the startup context."""
    import pits
    calls = pits.measure(str(path))["calls"]
    total = sum(calls)
    receipts = 0
    for line in Path(path).read_text(errors="ignore").splitlines():
        try:
            content = (json.loads(line).get("message") or {}).get("content")
        except ValueError:
            continue
        receipts += sum(isinstance(c, dict) and c.get("type") == "tool_use" and c.get("name") == "Bash"
                        and "git commit" in str((c.get("input") or {}).get("command")) for c in (content if isinstance(content, list) else []))
    return {"tokens": total, "receipts": receipts, "calls": len(calls),
            "burn": total / receipts if receipts else float("inf"),
            "waste": round(100 * calls[0] * len(calls) / total, 1) if total else 0.0}


def episode_text(old, new, slug="episode"):
    """A cooking record for two saved sessions of the same task: burn first, waste breaks a tie, no live model."""
    a, b = burn(old), burn(new)
    fmt = lambda x: "inf" if x == float("inf") else f"{x:g}"
    better = (b["burn"], b["waste"]) < (a["burn"], a["waste"])
    worse = (b["burn"], b["waste"]) > (a["burn"], a["waste"])
    v = "provisional" if better else "reverted" if worse else "inconclusive"
    breach = f"burn rose {fmt(a['burn'])} -> {fmt(b['burn'])}" if b["burn"] > a["burn"] else f"waste rose {a['waste']} -> {b['waste']}" if worse else "none"
    out = [f"# Cooking record: {slug}, {Path(old).name} vs {Path(new).name}, {time.strftime('%Y-%m-%d')}", "",
           f"Baseline: {Path(old).name}, {a['calls']} calls, {a['tokens']} input tokens, {a['receipts']} receipts",
           f"Change: {Path(new).name}, {b['calls']} calls, {b['tokens']} input tokens, {b['receipts']} receipts",
           f"Waste: {a['waste']} -> {b['waste']}", f"Goliath burn: {fmt(a['burn'])} -> {fmt(b['burn'])}", f"Breach: {breach}",
           "Interval: 0 .. 0 (one episode, no bootstrap)", "N: 1", "Minimum effect: 1", "Held-out: none", "Settings tried: 1", "Clean findings: 0", f"Verdict: {v}"]
    if v == "provisional":
        out.append("Expires: " + time.strftime("%Y-%m-%d", time.localtime(time.time() + 7 * 86400)))
    if v == "inconclusive":
        out.append("Needs: a second episode of the same task; one saved pair cannot tell the change from noise")
    return "\n".join(out) + "\n"


def main_episode(args):
    slug = None
    if "--record" in args:
        i = args.index("--record")
        slug = args[i + 1]
        del args[i:i + 2]
    text = episode_text(args[0], args[1], slug or "episode")
    print(text)
    if slug:
        out = ROOT / ".harness/evals/cooking" / f"{time.strftime('%Y-%m-%d')}-{slug}.md"
        out.write_text(text)
        print(f"record: {out}")


def read(path=None):
    """One file or folder of cases; with none, the hand-written ones plus every source's file."""
    files = [ROOT / ".harness/evals/gatecases.jsonl", *sorted(CASES.glob("*.jsonl"))] if path is None else sorted(Path(path).glob("*.jsonl")) if Path(path).is_dir() else [Path(path)]
    return [json.loads(l) for f in files if f.exists() for l in f.read_text().splitlines() if l.strip()]


if __name__ == "__main__":
    if sys.argv[1] == "episode":
        main_episode(sys.argv[2:])
    elif sys.argv[1] == "mine":
        for key in sorted({source(p) for p in sys.argv[2:]}):
            print(f"{key}: added {add(CASES / (key + '.jsonl'), [c for p in sys.argv[2:] if source(p) == key for c in mine(p)])}")
    elif sys.argv[1] == "minepre":
        print(f"added {add(CASES / 'pretooluse.jsonl', [c for p in sys.argv[2:] for c in mine_pre(p)])}")
    elif sys.argv[1] == "missed":
        import replay
        left = missed(sys.argv[2], read(sys.argv[3] if len(sys.argv) > 3 else None))
        for name, n in sorted(((k, sum(replay.classify(c.get("said", "")) == k for c in left)) for k in {replay.classify(c.get("said", "")) for c in left}), key=lambda x: -x[1]):
            print(f"{n:4d}  {name}")
    else:
        args = sys.argv[1:]
        def opt(k):
            if k not in args:
                return None
            i = args.index(k)
            val = args[i + 1]
            del args[i:i + 2]
            return val
        arg, patch, slug = opt("--arg"), opt("--patch"), opt("--record")
        gate, old, new, *rest = args
        every = read(rest[0] if rest else None)
        part = lambda cs, h: [c for c in cs if held_out(c) == h]
        go = lambda rev, cs, p=None: run(gate, rev, cs, arg, tuple(p.split("=>", 1)) if p else None)
        a, b = go(old, part(every, False)), go(new, part(every, False), patch)
        ha, hb = go(old, part(every, True)), go(new, part(every, True), patch)
        short = lambda r: {k: v for k, v in r.items() if k != "hits"}
        print(f"train N={a['n']} ({a['bad']} bad)\n old {short(a)}\n new {short(b)}\nheld-out N={ha['n']} ({ha['bad']} bad)\n old {short(ha)}\n new {short(hb)}")
        v = verdict(a, b)
        v = "inconclusive" if v == "kept" and reward(hb) < reward(ha) else v
        print(v if a["n"] + ha["n"] else "inconclusive: no cases for this gate")
        if slug:
            print("record verdict:", re.search(r"Verdict: (\w+)", record_text(Path(gate).name, a, b, ha, hb, old, new)).group(1))
            out = ROOT / ".harness/evals/cooking" / f"{time.strftime('%Y-%m-%d')}-{slug}.md"
            out.write_text(record_text(Path(gate).name, a, b, ha, hb, old, new))
            print(f"record: {out}")
