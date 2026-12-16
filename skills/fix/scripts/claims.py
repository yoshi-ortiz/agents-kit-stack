"""claims: the claim ledger. One row per promise the docs make, the falsifier that could break it and its verdict.

`draft/claims.csv` owns every claim. A `contract` row holds only the contract's name (declared once in contracts.py);
its falsifier is the tests that contract's check names. The verdict is computed here from the falsifier's real exit
code and a committed raw output file, never typed by hand (.harness/evals/audit/PREREG.md).

  claims.py seed                    add or refresh the contract rows from contracts.CONTRACTS
  claims.py run [--out <dir>]       run every runnable falsifier, write raw output, fill last_run, result and verdict
  claims.py check [<doc>...]        fail on a stale verdict, a backed row with no raw file, or an uncited claim word
  claims.py probe <name>            run one named probe and print its raw result (exit code is the verdict)
"""
import csv
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).absolute().parents[3]
sys.path.insert(0, str(Path(__file__).absolute().parent))
import contracts  # noqa: E402

CSV = ROOT / "draft" / "claims.csv"
FIELDS = ["id", "claim", "source", "kind", "falsifier", "last_run", "result", "verdict"]
KINDS = ("contract", "measure", "goal")
VERDICTS = ("backed", "provisional", "unfalsifiable", "refuted")
DOCS = ["GOAL.md", "SPEC.md", "AGENTS.md", "GLOSSARY.md", "skills/*/SKILL.md"]
STRICT = re.compile(r"\b(cured|dementia cure)\b", re.I)    # an uncited use fails
DEFINED = re.compile(r"\b(live|kept)\b", re.I)             # glossary-defined words: counted, not failed
CITE = re.compile(r"claim:([A-Z]+-?\d+)")
SAFE_CMD = ("python3 -m unittest", "python3 determdinistic.py", "python3 skills/fix/scripts/dementia_gate.py",
            "python3 skills/kit/packages.py", "test ", "grep ", "git log", "git rev-list")


def load(path=CSV):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def save(rows, path=CSV):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows({k: r.get(k, "") for k in FIELDS} for r in rows)


def seed(rows):
    """Contract rows follow contracts.CONTRACTS in order; every other row is kept as written."""
    old = {r["falsifier"]: r for r in rows if r["kind"] == "contract"}
    other = [r for r in rows if r["kind"] != "contract"]
    made = []
    for i, c in enumerate(contracts.CONTRACTS, 1):
        r = old.get(c.name) or dict.fromkeys(FIELDS, "")
        r.update(id=f"C-{i:02d}", claim=c.name, source="draft/contracts.md", kind="contract", falsifier=c.name)
        made.append(r)
    return made + other


def test_files():
    found = {}
    for p in sorted((ROOT / "skills").rglob("*_test.py")) + sorted((ROOT / ".harness").rglob("*_test.py")):
        for name in re.findall(r"def (test\w+)\(", p.read_text()):
            found.setdefault(name, p.relative_to(ROOT).as_posix())
    return found


def resolve(row, tests=None):
    """(kind, payload): tests [(file, name)] | cmd | probe | none | unresolved [names]."""
    tests = tests if tests is not None else test_files()
    fal = row["falsifier"].strip()
    if row["kind"] == "contract":
        c = next((c for c in contracts.CONTRACTS if c.name == fal), None)
        names = re.findall(r"`(test_\w+)`", c.check) if c else []
        if not names:
            return "none", None
        missing = [n for n in names if n not in tests]
        return ("unresolved", missing) if missing else ("tests", [(tests[n], n) for n in names])
    if fal in ("", "none"):
        return "none", None
    if fal.startswith("probe:"):
        return ("probe", fal[6:]) if fal[6:] in PROBES else ("unresolved", [fal])
    if fal.startswith("cooking:"):
        return "none", None
    if fal.startswith(SAFE_CMD):
        return "cmd", fal
    return "unresolved", [fal]


def verdict(kind, exit_code, raw_exists):
    """The one place a verdict is computed."""
    if kind in ("none", "unresolved"):
        return "unfalsifiable"
    if exit_code is None:
        return "provisional"
    if exit_code != 0:
        return "refuted"
    return "backed" if raw_exists else "provisional"


def sh(cmd, timeout=900):
    p = subprocess.run(cmd, shell=True, cwd=ROOT, capture_output=True, text=True, timeout=timeout)
    return p.returncode, f"$ {cmd}\n{p.stdout}{p.stderr}\n[exit {p.returncode}]\n"


def run_row(row, tests):
    kind, payload = resolve(row, tests)
    if kind == "tests":
        by_file = {}
        for f, n in payload:
            by_file.setdefault(f, []).append(n)
        codes, out, whole = [], "", []
        for f, names in by_file.items():
            code, text = sh("python3 -m unittest " + f + "".join(f" -k {n}" for n in names))
            codes.append(code)
            out += text
            if code:   # the project selects tests one ticket at a time; say whether the whole file passes
                wcode, wtext = sh("python3 -m unittest " + f)
                whole.append(wcode)
                out += "\n[whole file rerun]\n" + wtext
        note = f" (selected tests only; whole file exit {max(whole)})" if whole and not max(codes) == 0 else ""
        return kind, (max(codes) if codes else None), out + (f"\n[note]{note}\n" if note else "")
    if kind == "cmd":
        code, out = sh(payload)
        return kind, code, out
    if kind == "probe":
        code, out = PROBES[payload]()
        return kind, code, f"probe {payload}\n{out}\n[exit {code}]\n"
    return kind, None, f"{kind}: {payload}\n"


def head():
    sha = subprocess.run("git rev-parse --short HEAD", shell=True, cwd=ROOT, capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run("git status --porcelain", shell=True, cwd=ROOT, capture_output=True, text=True).stdout.count("\n")
    return sha, dirty


def run_all(out, rows=None):
    rows = rows if rows is not None else load()
    tests, sha_dirty = test_files(), head()
    raw = Path(out) / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    for r in rows:
        kind, code, text = run_row(r, tests)
        (raw / f"{r['id']}.txt").write_text(text)
        rel = (raw / f"{r['id']}.txt").relative_to(ROOT).as_posix()
        r["last_run"] = f"{sha_dirty[0]}+{sha_dirty[1]}dirty:{rel}" if kind not in ("none", "unresolved") else ""
        r["result"] = "not run" if code is None else f"exit {code}"
        if code and "[note] (selected tests only; whole file exit 0)" in text:
            r["result"] += " (selected tests only; whole file exit 0)"
        r["verdict"] = verdict(kind, code, (ROOT / rel).exists())
    (Path(out) / "run.json").write_text(json.dumps({"sha": sha_dirty[0], "dirty_paths": sha_dirty[1], "rows": len(rows)}))
    return rows


def check_rows(rows, tests=None):
    """Problems in the ledger: shape, a hand-typed verdict, a `backed` row with no raw file."""
    tests, bad, ids = tests if tests is not None else test_files(), [], set()
    for r in rows:
        if r["id"] in ids:
            bad.append(f"{r['id']}: duplicate id")
        ids.add(r["id"])
        if r["kind"] not in KINDS:
            bad.append(f"{r['id']}: kind {r['kind']!r}")
        if r["verdict"] not in VERDICTS:
            bad.append(f"{r['id']}: verdict {r['verdict']!r}")
        kind, _ = resolve(r, tests)
        if kind in ("none", "unresolved") and r["verdict"] != "unfalsifiable":
            bad.append(f"{r['id']}: no resolvable falsifier but verdict is {r['verdict']}")
        if r["verdict"] == "backed":
            raw = r["last_run"].split(":", 1)[-1]
            if not raw or not (ROOT / raw).is_file() or r["result"] != "exit 0":
                bad.append(f"{r['id']}: backed with no committed raw output and exit 0")
    return bad


def scan(path, text, rows):
    """([(line, word)] strict uses with no backed citation, count of defined-word lines)."""
    backed = {r["id"] for r in rows if r["verdict"] == "backed"}
    bad, soft = [], 0
    for n, line in enumerate(text.splitlines(), 1):
        cited = {m for m in CITE.findall(line)}
        if STRICT.search(line) and not (cited & backed):
            bad.append((n, STRICT.search(line).group(0)))
        if DEFINED.search(line):
            soft += 1
    return bad, soft


def doc_files():
    out = []
    for pat in DOCS:
        out += sorted(ROOT.glob(pat))
    return out


# probes: deterministic, read-only, each returns (exit code, raw text)
def probe_agents_lines():
    n = len((ROOT / "AGENTS.md").read_text().splitlines())
    return (0 if n <= 60 else 1), f"AGENTS.md lines: {n} (cap 60)"


def probe_measures_declared():
    text = (ROOT / "guardrail.toml").read_text()
    want = {"dementia events": r"dementia", "flat-session share": r"flat_share|flat_session",
            "tokens per accepted receipt": r"per_receipt|tokens_per", "startup shot size": r"startup|shot_size"}
    keys = "\n".join(l for l in text.splitlines() if "=" in l and not l.lstrip().startswith("#"))
    missing = [k for k, rx in want.items() if not re.search(rx, keys)]
    return (1 if missing else 0), "GOAL.md names four trends with thresholds in guardrail.toml; no threshold key for: " + (", ".join(missing) or "none")


def probe_owner_approved():
    log = subprocess.run("git log --format=%H%x1f%B%x1e -- guardrail.toml", shell=True, cwd=ROOT, capture_output=True, text=True).stdout
    commits = [c.strip() for c in log.split("\x1e") if c.strip()]
    lacking = [c.split("\x1f")[0][:7] for c in commits if "Owner-Approved:" not in c]
    return (1 if lacking else 0), f"{len(commits)} commits touched guardrail.toml; without an Owner-Approved trailer: {len(lacking)} {lacking}"


def probe_cooking_kept():
    recs = sorted((ROOT / ".harness/evals/cooking").glob("*.md"))
    tally = {}
    for p in recs:
        m = re.search(r"^Verdict:\s*(.+)$", p.read_text(), re.M)
        word = (m.group(1).strip().strip("*").split(",")[0].split(".")[0].lower() if m else "none")
        tally[word] = tally.get(word, 0) + 1
    weak = sum(v for k, v in tally.items() if k not in ("kept", "reverted"))
    return (1 if weak else 0), f"{len(recs)} cooking records; verdict tally {tally}; not kept or reverted on a measured reward: {weak}"



def _evidence():
    import importlib.util
    spec = importlib.util.spec_from_file_location("audit_evidence", ROOT / ".harness/evals/audit/evidence.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


JANITOR = re.compile(r"\b(organi[sz]e|tidy|clean ?up|stray|leftover|stale branch|files? (are|is) a mess)\b", re.I)


def probe_cured():
    """Owner-as-hands and owner-as-janitor over the last `[cured] window` sessions of one campus, from raw transcripts.
    hands = asks a role put to the owner that match contracts.DECIDED (a step a rail already decided) plus pits gate_asks.
    janitor = owner turns that name organizing, tidying or stray files. Both are proxies; the raw rows are printed."""
    import os
    import tomllib
    import pits
    window = (tomllib.loads((ROOT / "guardrail.toml").read_text()).get("cured") or {}).get("window", 10)
    campus = os.environ.get("CURED_CAMPUS", "homelab-infra")
    ev = _evidence()
    dirs = sorted(ev.HOME.glob(f"*Development-{campus}"))
    sessions = []
    for d in dirs:
        for path in d.glob("*.jsonl"):
            s = ev.session(path)
            if s["first"] and s["calls"] >= 20:
                sessions.append((s["first"], path, s))
    sessions.sort(key=lambda x: x[0])
    last = sessions[-window:]
    lines, hands, jan = [f"campus {campus} (tuned-campus unless PREREG says otherwise); window {window}; sessions with 20 or more calls: {len(sessions)}"], 0, 0
    for first, path, s in last:
        m = pits.measure(str(path))
        h = len(m.get("gate_asks", [])) + sum(1 for a in m.get("owner_asks", []) if contracts.DECIDED.search(a))
        j = sum(1 for _, t, _ in s["owners"] if JANITOR.search(t))
        hands, jan = hands + h, jan + j
        lines.append(f"{first[:16]} {path.stem[:8]} calls {s['calls']} hands {h} janitor {j}")
    lines.append(f"owner_as_hands {hands} owner_as_janitor {jan}")
    short = len(last) < window
    if short:
        lines.append(f"fewer than {window} sessions: never `cured` (PREREG verdict ladder)")
    return (1 if hands or jan or short else 0), "\n".join(lines)


def probe_owner_repeats():
    ev = _evidence()
    per, total = {}, 0
    for name, path in ((p.parent.name, p) for d in ev.HOME.iterdir() if any(n in d.name for n in ev.NAMES) for p in d.glob("*.jsonl")):
        s = ev.session(path)
        if s["first"] and s["first"][:10] >= ev.SINCE:
            per.setdefault(next(n for n in ev.NAMES if n in name), []).append((s["first"], s["assistants"], s["owners"]))
    lines = []
    for name, sessions in per.items():
        offset, spaced, seen = 0, [], set()
        for _, tot, owners in sorted(sessions, key=lambda x: x[0]):
            fresh = [(ts, t, n) for ts, t, n in owners if (ts, t) not in seen]
            seen.update((ts, t) for ts, t, _ in fresh)
            spaced += [(ts, t, offset + n) for ts, t, n in fresh]
            offset += tot + 1
        hits = ev.exact_repeats(spaced)
        total += len(hits)
        lines.append(f"{name}: {len(spaced)} owner turns, exact repeats {len(hits)}: {[t[:60] for _, t, _ in hits]}")
    return (1 if total else 0), "\n".join(lines)


def probe_flat_waste():
    import spend
    rows = [r for r in spend.rows(ROOT) if "input" in r and r.get("session")]
    tot = sum(r["input"] for r in rows)
    flat = sum(r["input"] for r in rows if (r.get("derail") or 0) >= 0.5)
    return (1 if flat else 0), f"pits.jsonl (derived ledger): {flat} of {tot} input tokens ({100 * flat / tot:.0f}%) in sessions with derail >= 0.5"

PROBES = {"cured": probe_cured, "owner-repeats": probe_owner_repeats, "flat-waste": probe_flat_waste, "agents-lines": probe_agents_lines, "measures-declared": probe_measures_declared,
          "owner-approved": probe_owner_approved, "cooking-kept": probe_cooking_kept}


def main(argv):
    cmd = argv[0] if argv else "check"
    if cmd == "seed":
        save(seed(load()))
        return 0
    if cmd == "run":
        out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else ROOT / ".harness/evals/audit" / str(date.today()) / "ledger"
        rows = run_all(out)
        save(rows)
        tally = {v: sum(r["verdict"] == v for r in rows) for v in VERDICTS}
        print(json.dumps(tally))
        return 0
    if cmd == "probe":
        code, out = PROBES[argv[1]]()
        print(out)
        return code
    if cmd == "check":
        rows = load()
        bad = check_rows(rows)
        for f in [Path(a) for a in argv[1:]] or doc_files():
            f = f if f.is_absolute() else ROOT / f
            hits, soft = scan(f, f.read_text(), rows)
            bad += [f"{f.relative_to(ROOT)}:{n}: '{w}' cites no backed claim" for n, w in hits]
        print("\n".join(bad) or "ok: claims")
        return 1 if bad else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
