"""gate audit: seeded fixtures and recorded-call replay for each gate. Committed before any result exists.

  python3 .harness/evals/audit/gate_audit.py <out-dir>

Fixed rules (PREREG.md "Gate audit rules"), written here before the first run:
  seeded      a fixture in fixtures.json carries the expected verdict. `deny` is rc 2 for a hook, rc 1 or 2 for a CLI.
              A miss is expect=deny, got allow. A false fire is expect=allow, got deny.
  replay      every recorded tool call a gate's matcher selects is rebuilt as a hook payload (transcript prefix, cwd) and
              run through the gate's own entry in a throwaway HOME. A deny on a call the transcript shows was executed is a
              `would-deny`. A would-deny is a FALSE deny when the call's tool_result is not an error and the next owner
              message (if any) holds none of: wtf, broken, stuck, stall, wrong, again. Otherwise it is `unjudged`.
  live        tool_results that start with a gate's refusal text are the denies the installed gate actually made.
  tank        the replay HOME holds the last reading in ~/.claude/tank-ledger.jsonl before the call; with none, the call is
              counted apart as `no reading`.
  tokens      never estimated: `not measurable` (no paired episode exists).
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).absolute().parents[3]
SCRIPTS = ROOT / "skills" / "fix" / "scripts"
FIXTURES = Path(__file__).absolute().parent / "fixtures.json"
HOME = Path.home() / ".claude" / "projects"
SINCE = "2026-11-27"
NAMES = ("cyber-skills", "homelab-infra")
COMPLAINT = re.compile(r"\b(wtf|broken|stuck|stall\w*|wrong|again)\b", re.I)
REFUSAL = {"railgate": "rail gate:", "receiptgate": "receipt gate:", "tankgate": "tank gate:"}
MATCH = {  # gate entry -> (args, tool-name regex) as installed in ~/.claude/settings.json
    ("railgate", "brief"): r"mcp__ccd_turn__wrap_up$",
    ("railgate", "session"): r"(start_session|detach_session|send_message|SendMessage)$",
    ("receiptgate", "brief"): r"mcp__ccd_turn__wrap_up$",
    ("receiptgate", "delivery"): r"(SendMessage|mcp__ccd_session_mgmt__send_message)$",
    ("receiptgate", "attach"): r"SendUserFile$",
    ("tankgate", "gate"): r"(mcp__ccd_session__start_session|^Agent)$",
}
CAMPUS_TOML = 'base = "main"\n[loop]\nnotes = "NOTES.md"\n'


def run(gate, args, payload, env_extra=None, cwd=None, home=None):
    env = {**os.environ, "HOME": str(home), **(env_extra or {})} if home else {**os.environ, **(env_extra or {})}
    p = subprocess.run([sys.executable, str(SCRIPTS / f"{gate}.py"), *args], input=json.dumps(payload) if payload is not None else None,
                       capture_output=True, text=True, cwd=cwd or ROOT, env=env, timeout=60)
    return p.returncode, (p.stderr or p.stdout).strip().splitlines()[:1]


def fired(gate, rc):
    return rc in (1, 2) if gate in ("dementia_gate", "versiongate") else rc == 2


def seeded(out):
    rows = []
    for c in json.loads(FIXTURES.read_text()):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp / ".claude").mkdir()
            camp = tmp / "campus"
            camp.mkdir()
            spec = c.get("campus")
            if spec is not None or c["gate"] in ("receiptgate",):
                (camp / "guardrail.toml").write_text(CAMPUS_TOML)
                (camp / "NOTES.md").write_text("owner briefs are in Spanish\n" if (spec or {}).get("spanish") else "plain notes\n")
                img = (spec or {}).get("receipt_image")
                if img:
                    (camp / img).parent.mkdir(parents=True, exist_ok=True)
                    (camp / img).write_bytes(b"png")
            env = {}
            if "tree" in c:
                (tmp / "tree.json").write_text(json.dumps(c["tree"]))
                env["TREE_FILE"] = str(tmp / "tree.json")
            else:
                env["TREE_FILE"] = str(tmp / "no-tree.json")
            if "tank" in c:
                (tmp / ".claude" / "tank.json").write_text(json.dumps({"plan": "?", **c["tank"], "ts": time.time(), "asked": 0, "alerted": {}}))
                env["TANK_FILE"] = str(tmp / ".claude" / "tank.json")
            elif c["gate"] == "tankgate":
                env["TANK_FILE"] = str(tmp / ".claude" / "tank.json")
            args = list(c["args"])
            if "@msg" in args:
                (tmp / "msg").write_text(c["msg"] + "\n")
                args[args.index("@msg")] = str(tmp / "msg")
            if "@bare" in args:
                bare = tmp / "bare"
                bare.mkdir()
                args[args.index("@bare")] = str(bare)
            repo = tmp / "repo"
            if c["gate"] == "versiongate":
                repo.mkdir()
                subprocess.run(["git", "init", "-q", "-b", "main"], cwd=repo)
            inp = dict(c.get("input") or {})
            if inp.get("cwd") == "@campus":
                inp["cwd"] = str(camp)
            payload = {"hook_event_name": "PreToolUse", "tool_name": c.get("tool", ""), "tool_input": inp, "cwd": str(camp),
                       "transcript_path": str(tmp / "t.jsonl")} if "input" in c else None
            if payload:
                (tmp / "t.jsonl").write_text("")
            rc, msg = run(c["gate"], args, payload, env, cwd=repo if repo.exists() else camp, home=tmp)
            got = "deny" if fired(c["gate"], rc) else "allow"
            rows.append({"id": c["id"], "gate": c["gate"], "antipattern": c["antipattern"], "expect": c["expect"], "got": got, "rc": rc,
                         "outcome": "ok" if got == c["expect"] else ("MISS" if c["expect"] == "deny" else "FALSE-FIRE"), "first_line": " ".join(msg)[:140]})
    (out / "seeded.json").write_text(json.dumps(rows, indent=1))
    return rows


def transcripts():
    for proj in sorted(HOME.iterdir()):
        name = next((n for n in NAMES if n in proj.name), None)
        if name:
            for p in sorted(proj.glob("*.jsonl")):
                yield name, p


def tank_readings():
    p = Path.home() / ".claude" / "tank-ledger.jsonl"
    rows = [json.loads(l) for l in p.open()] if p.exists() else []
    return sorted(rows, key=lambda r: r["ts"])


def iso(ts):
    from datetime import datetime
    return datetime.fromisoformat(ts.replace("Z", "+00:00")).timestamp()


def replay(out):
    readings = tank_readings()
    stat = {}   # (gate, mode) -> counters
    live = {g: 0 for g in REFUSAL}
    detail = []
    for name, path in transcripts():
        lines = path.read_text(errors="replace").splitlines()
        rows = []
        for l in lines:
            try:
                rows.append(json.loads(l))
            except ValueError:
                rows.append({})
        if not any(r.get("timestamp", "")[:10] >= SINCE for r in rows[:3]):
            continue
        results = {}
        owner_after = {}
        for i, r in enumerate(rows):
            c = (r.get("message") or {}).get("content")
            for part in c if isinstance(c, list) else []:
                if part.get("type") == "tool_result":
                    text = part.get("content")
                    text = " ".join(x.get("text", "") for x in text if isinstance(x, dict)) if isinstance(text, list) else str(text or "")
                    results[part.get("tool_use_id")] = (bool(part.get("is_error")), text)
                    for g, pre in REFUSAL.items():
                        if text.startswith(pre):
                            live[g] += 1
        for i, r in enumerate(rows):
            if r.get("type") != "assistant":
                continue
            for part in (r.get("message") or {}).get("content") or []:
                if part.get("type") != "tool_use":
                    continue
                for (gate, mode), rx in MATCH.items():
                    if not re.search(rx, part.get("name", "")):
                        continue
                    err, text = results.get(part.get("id"), (None, ""))
                    if err is None or any(text.startswith(p) for p in REFUSAL.values()):
                        continue   # never answered, or the live gate already refused it: not an executed call
                    with tempfile.TemporaryDirectory() as tmp:
                        tmp = Path(tmp)
                        (tmp / ".claude").mkdir()
                        pre = tmp / "t.jsonl"
                        pre.write_text("\n".join(lines[: i + 1]) + "\n")
                        env = {"TREE_FILE": str(tmp / "no-tree.json"), "TANK_FILE": str(tmp / ".claude" / "tank.json")}
                        bucket = ""
                        if gate == "tankgate":
                            ts = iso(r.get("timestamp", "1970-01-01T00:00:00Z"))
                            prior = [x for x in readings if x["ts"] <= ts]
                            if prior:
                                x = prior[-1]
                                (tmp / ".claude" / "tank.json").write_text(json.dumps({"plan": "?", "five": x["five"], "week": x["week"], "ts": ts, "asked": 0, "alerted": {}}))
                            else:
                                bucket = "no reading"
                        payload = {"hook_event_name": "PreToolUse", "tool_name": part["name"], "tool_input": part.get("input") or {},
                                   "cwd": r.get("cwd") or str(ROOT), "transcript_path": str(pre), "tool_use_id": part.get("id")}
                        rc, msg = run(gate, [mode], payload, env, cwd=r.get("cwd") if r.get("cwd") and Path(r["cwd"]).is_dir() else ROOT, home=tmp)
                    s = stat.setdefault(f"{gate} {mode}", {"calls": 0, "would_deny": 0, "false_deny": 0, "unjudged": 0, "no_reading": 0})
                    s["calls"] += 1
                    if bucket == "no reading":
                        s["no_reading"] += 1
                        continue
                    if rc == 2:
                        s["would_deny"] += 1
                        nxt = next((x for x in rows[i + 1:] if x.get("type") == "user" and isinstance((x.get("message") or {}).get("content"), str)), None)
                        said = (nxt or {}).get("message", {}).get("content", "") if nxt else ""
                        if not err and not COMPLAINT.search(said):
                            s["false_deny"] += 1
                        else:
                            s["unjudged"] += 1
                        detail.append({"project": name, "session": path.stem, "gate": f"{gate} {mode}", "tool": part["name"], "judged_false": (not err and not COMPLAINT.search(said)), "line": " ".join(msg)[:160]})
    (out / "replay.json").write_text(json.dumps({"counters": stat, "live_denies_in_transcripts": live, "tokens_saved": "not measurable"}, indent=1))
    (out / "replay-denies.jsonl").write_text("\n".join(json.dumps(d) for d in detail) + "\n")
    return stat, live


def drift(out):
    """session-level: the CLI verdict versus the Claude hook entry, on every recorded campus session."""
    res = {"sessions": 0, "cli_deny": 0, "claude_hook_deny": 0, "rows": []}
    for name, path in transcripts():
        root = Path.home() / "Development" / name
        if not any(l.strip() for l in path.read_text(errors="replace").splitlines()[:1]):
            continue
        p = subprocess.run([sys.executable, str(SCRIPTS / "drift_gate.py"), str(path), "--root", str(root)], capture_output=True, text=True, timeout=120)
        h = subprocess.run([sys.executable, str(SCRIPTS / "drift_gate.py"), "--claude-hook", "--root", str(root)], input="{}", capture_output=True, text=True, timeout=60)
        res["sessions"] += 1
        res["cli_deny"] += p.returncode == 1
        res["claude_hook_deny"] += h.returncode == 2
        if p.returncode == 1:
            res["rows"].append({"project": name, "session": path.stem, "verdict": p.stdout.strip()[:160]})
    (out / "drift.json").write_text(json.dumps(res, indent=1))
    return res


def versiongate_history(out):
    """every commit on main: subject and files through versiongate --commit-msg in a scratch repo with the same paths staged."""
    log = subprocess.run(["git", "log", "--reverse", "--format=%h%x1f%s%x1f%ct", "main"], cwd=ROOT, capture_output=True, text=True).stdout.splitlines()
    since = subprocess.run(["git", "log", "-1", "--format=%ct", "d669039"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    rows = []
    for l in log:
        sha, subject, ct = l.split("\x1f")
        files = subprocess.run(["git", "show", "--name-only", "--format=", sha], cwd=ROOT, capture_output=True, text=True).stdout.split()
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            subprocess.run(["git", "init", "-q", "-b", "main"], cwd=tmp)
            for f in files:
                (tmp / f).parent.mkdir(parents=True, exist_ok=True)
                (tmp / f).write_text("x")
            subprocess.run(["git", "add", "-A"], cwd=tmp)
            (tmp / "m").write_text(subject + "\n")
            rc, msg = run("versiongate", ["--commit-msg", str(tmp / "m")], None, cwd=tmp)
        rows.append({"sha": sha, "after_gate": int(ct) >= int(since), "denied": rc != 0, "subject": subject[:90], "why": " ".join(msg)[:110]})
    (out / "versiongate-history.json").write_text(json.dumps(rows, indent=1))
    return rows


def main(out, only=None):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    s = seeded(out)
    if only == "seeded":
        print(f"seeded: {sum(r['outcome']=='ok' for r in s)}/{len(s)} as expected; misses {[r['id'] for r in s if r['outcome']=='MISS']}; false fires {[r['id'] for r in s if r['outcome']=='FALSE-FIRE']}")
        return
    print(f"seeded: {sum(r['outcome']=='ok' for r in s)}/{len(s)} as expected; misses {[r['id'] for r in s if r['outcome']=='MISS']}; false fires {[r['id'] for r in s if r['outcome']=='FALSE-FIRE']}")
    h = versiongate_history(out)
    post = [r for r in h if r["after_gate"]]
    print(f"versiongate history: {len(h)} commits, denied {sum(r['denied'] for r in h)}; after the gate landed {len(post)} commits, denied {sum(r['denied'] for r in post)}")
    d = drift(out)
    print(f"drift: {d['sessions']} sessions, CLI deny {d['cli_deny']}, Claude hook deny {d['claude_hook_deny']}")
    stat, live = replay(out)
    print("replay:", json.dumps(stat))
    print("live refusals seen in transcripts:", json.dumps(live))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
