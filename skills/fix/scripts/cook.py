"""cook: run a Stop gate's two git versions on the same real cases and keep the change only on a better result.

  python3 cook.py GATE OLD NEW [CASES.jsonl]   prints caught, false alarms and the verdict: kept | reverted | inconclusive
  python3 cook.py mine TRANSCRIPT.jsonl...    add cases mined from Claude or Codex transcripts to the cases file (a facepalm or interrupt = bad, a pair the owner let pass = good, 5 per file)
  python3 cook.py missed GATE [CASES.jsonl]   list the bad cases the gate at HEAD does not block: the queue for the next gate change
A case is {"order": the owner's last message, "reply": the closing reply, "bad": true when the gate must block it}.
Default cases: gatecases.jsonl plus .harness/evals/cases/<source>.jsonl, one file per chat folder. A gate version is loaded from `git show REV:GATE`. Stdlib, no model.
"""
import importlib.util
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import facepalm  # noqa: E402

CASES = ROOT / ".harness/evals/cases"  # one file per source chat folder; merged only when a gate is judged
GOOD_PER_FILE = 5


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


def run(gate, rev, cases):
    mod = load(gate, rev)
    hit = [(blocks(mod, c), c["bad"]) for c in cases]
    return {"caught": sum(b and bad for b, bad in hit), "false_alarms": sum(b and not bad for b, bad in hit)}


def verdict(old, new):
    if new["false_alarms"] > old["false_alarms"]:
        return "reverted"
    return "kept" if new["caught"] > old["caught"] else "inconclusive"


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
    seen = {(c["order"], c["reply"]) for c in have}
    new = [c for c in found if (c["order"], c["reply"]) not in seen]
    cases_file.parent.mkdir(parents=True, exist_ok=True)
    cases_file.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in have + new))
    return len(new)


def missed(gate, cases):
    mod = load(gate, "HEAD")
    return [c for c in cases if c["bad"] and not blocks(mod, c)]


def read(path=None):
    """One file or folder of cases; with none, the hand-written ones plus every source's file."""
    files = [ROOT / ".harness/evals/gatecases.jsonl", *sorted(CASES.glob("*.jsonl"))] if path is None else sorted(Path(path).glob("*.jsonl")) if Path(path).is_dir() else [Path(path)]
    return [json.loads(l) for f in files if f.exists() for l in f.read_text().splitlines() if l.strip()]


if __name__ == "__main__":
    if sys.argv[1] == "mine":
        for key in sorted({source(p) for p in sys.argv[2:]}):
            print(f"{key}: added {add(CASES / (key + '.jsonl'), [c for p in sys.argv[2:] if source(p) == key for c in mine(p)])}")
    elif sys.argv[1] == "missed":
        import replay
        left = missed(sys.argv[2], read(sys.argv[3] if len(sys.argv) > 3 else None))
        for name, n in sorted(((k, sum(replay.classify(c.get("said", "")) == k for c in left)) for k in {replay.classify(c.get("said", "")) for c in left}), key=lambda x: -x[1]):
            print(f"{n:4d}  {name}")
    else:
        gate, old, new = sys.argv[1:4]
        a, b = run(gate, old, read(sys.argv[4] if len(sys.argv) > 4 else None)), run(gate, new, read(sys.argv[4] if len(sys.argv) > 4 else None))
        print(f"old {a}\nnew {b}\n{verdict(a, b)}")
