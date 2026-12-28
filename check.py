"""check: spec/GLOSSARY.md stands on his words. Every quote is in the saved transcripts, every rule cites a quote that exists, no word has two meanings,
and the project keeps the limits in CONSTRAINTS.md.

  python3 check.py     exit 1 and one line per fault"""
import ast
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import sysconfig
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPEC = (HERE / "spec" / "GLOSSARY.md").read_text()
DOCS = {"AGENTS.md", "BENCHMARK.md", "CLAUDE.md", "CONSTRAINTS.md", "NEXT.md", "spec/GLOSSARY.md"}
NOTES = {"knowledge", "vendors(draft)", "bugs"}  # `bugs` is his own list, put there by him on 2026-12-22
ROOT = {"adk", "check.py", "replay.py", "spec", ".gitignore"} | DOCS | NOTES
flat = lambda text: re.sub(r"\s+", " ", text)


def table(head):
    blocks = [part.split("```", 1)[0] for part in SPEC.split("```csv\n" + head + "\n")[1:]]
    return list(csv.DictReader("".join(blocks).splitlines(), fieldnames=head.split(",")))


def typed(session):
    """What he typed or said in that session: user rows and his voice lines, never a tool result."""
    out = []
    for path in Path.home().glob(f".claude/projects/*/{session}*.jsonl"):
        for line in path.read_text(errors="ignore").splitlines():
            if '"user"' in line or "queued_command" in line or "User (voice):" in line:
                row = json.loads(line)
                if row.get("type") == "system":  # a voice call: only the lines he spoke
                    out += [(row.get("timestamp", ""), flat(line)) for line in str(row.get("content", "")).splitlines() if line.startswith("User (voice):")]
                    continue
                said = (row.get("attachment") or {}).get("prompt") or ((row.get("message") or {}).get("content") if row.get("type") == "user" and not row.get("isMeta") else "")
                out.append((row.get("timestamp", ""), flat(said if isinstance(said, str) else " ".join(b.get("text", "") for b in said or [] if b.get("type") == "text"))))
    return out



def modules():
    """The names of the standard library; Python 3.9, the Mac's own, keeps no list of them."""
    if hasattr(sys, "stdlib_module_names"):
        return sys.stdlib_module_names
    folder = Path(sysconfig.get_paths()["stdlib"])
    return {p.stem for p in folder.iterdir() if p.suffix == ".py" or (p / "__init__.py").exists()} | {p.name.split(".")[0] for p in (folder / "lib-dynload").glob("*")} | set(sys.builtin_module_names)


def limits():
    """The project is ADK software first: one line per limit of CONSTRAINTS.md that is broken."""
    run = lambda *command: subprocess.run(command, cwd=HERE, capture_output=True, text=True)
    top = lambda row: int(re.search(rf"^\| {row} \| ≤ (\d+) words", (HERE / "CONSTRAINTS.md").read_text(), re.M)[1])
    listed = run("git", "ls-files", "--cached", "--others", "--exclude-standard", "-z")
    listed.check_returncode()
    files = [f for f in listed.stdout.split("\0") if f and (HERE / f).exists()]
    yield from (f"{name}: not part of the ADK; it does not belong at the root" for name in sorted({f.split("/")[0] for f in files} - ROOT))
    jargon = re.compile(r"\b(rl_scored|rewards?|rlhf|rsi)\b", re.I)  # plain engineering words only
    for f in files:
        if f != "check.py" and f.split("/")[0] not in NOTES and (hit := jargon.search((HERE / f).read_text(errors="ignore"))):
            yield f"{f}: {hit[0]!r} is not a plain engineering term"
    code = [HERE / f for f in files if f.endswith(".py") and f.split("/")[0] not in NOTES]
    for path in code:
        for node in ast.walk(ast.parse(path.read_text())):
            names = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module or ""] if isinstance(node, ast.ImportFrom) else []
            yield from (f"{path.name}: {n} is not in the standard library" for n in names if n.split(".")[0] not in modules() | {p.stem for p in code})
            if path.name != "check.py" and isinstance(node, ast.Constant) and any(note in str(node.value) for note in NOTES):
                yield f"{path.name}:{node.lineno}: the software reads the notes"
    start = subprocess.run([sys.executable, "adk/door.py"], cwd=HERE, input='{"hook_event_name": "SessionStart"}', capture_output=True, text=True, check=True).stdout
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        campus = root / "c"
        campus.mkdir()
        (root / ".claude/adk").mkdir(parents=True)
        (root / ".claude/campuses.json").write_text(json.dumps([str(campus)]))
        (root / ".claude/adk/pool.jsonl").write_text("\n".join(json.dumps({"id": i, "at": "2026-01-01T00:00:00Z", "campus": str(campus), "kind": k, "text": t, "topic": "cut"}) for i, k, t in (("1", "ask", "Which of these many open parts " * 6 + "first?"), ("2", "gap", "Fix"), ("3", "shadow", "pending"))) + "\n")
        shadow = subprocess.run([sys.executable, "adk/door.py"], cwd=HERE, input=json.dumps({"hook_event_name": "SessionStart", "cwd": str(campus)}), capture_output=True, text=True, check=True, env={**os.environ, "HOME": str(root)}).stdout
    if "(kit|fix) + check -> sketch" not in shadow or "onboard" not in shadow or "Pool:" not in shadow or "seats/campus-lead.md" not in shadow:
        yield "Start text (shadow): did not route Shadow via (kit|fix) + check -> sketch with Pool summary and seat file"
    for label, row, words in (("Start text", "Start text", len(start.split())), ("Start text (shadow)", "Start text", len(shadow.split())), ("Root prose", "Root prose", sum(len((HERE / d).read_text().split()) for d in DOCS))):
        if words > top(row):
            yield f"{label}: {words} words, the limit is {top(row)}"
    if not shutil.which("gitleaks"):
        yield "gitleaks is not installed, so secrets were not looked for: brew install gitleaks, or github.com/gitleaks/gitleaks"
    elif (leaks := run("gitleaks", "dir", ".", "--redact", "--no-banner")).returncode:
        yield "gitleaks: " + leaks.stderr.strip()[-200:]


faults = list(limits())
quotes = [q for q in table("q,date,session,words") if q["q"]]
cases = [c for c in table("case,session,sent,his request,his answer to the failed turn,played") if c["case"]]
his = any(typed(session) for session in {row["session"] for row in quotes + cases})  # none at all is another machine; one missing on his is a fault
checked_q = 0
for q in quotes if his else []:
    if said := typed(q["session"]):
        checked_q += 1
        if not any(flat(q["words"]) in text for _, text in said):
            faults.append(f"{q['q']}: not found in {q['session']}: {q['words'][:60]}")
for c in cases if his else []:
    said = typed(c["session"])
    if said and (not any(at.startswith(c["sent"]) and c["his request"] in text for at, text in said) or not any(at > c["sent"] and c["his answer to the failed turn"] in text for at, text in said)):
        faults.append(f"case {c['case']}: not a real request and answer")
have, cited = {q["q"] for q in quotes}, set(re.findall(r"\bQ\d+\b", SPEC.split("## Verbatim", 1)[0]))
faults += [f"{q} is cited and has no quote" for q in sorted(cited - have)]
seen = {}
for w in [w for w in table("term,also,meaning,q") if w["term"]]:
    if None in w:
        faults.append(f"`{w['term']}`: a comma outside quotes splits its meaning")
    for name in [w["term"], *w["also"].split(" / ")]:
        key = name.strip().lower()
        if key and key in seen:
            faults.append(f"`{name}` has two meanings: {seen[key]} and {w['term']}")
        seen[key] = w["term"]
pruned_q = len(quotes) - checked_q
print("\n".join(faults) or f"ok: {f'{checked_q}/{len(quotes)} quotes found' + (f' ({pruned_q} transcripts pruned)' if pruned_q else '') if his else f'{len(quotes)} quotes NOT CHECKED: his private chats are not on this machine'}, {len(seen) - 1} words with one meaning, {len(SPEC.split())} words")
sys.exit(bool(faults))
