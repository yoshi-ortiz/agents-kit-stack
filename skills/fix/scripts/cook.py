"""cook: run a Stop gate's two git versions on the same real cases and keep the change only on a better result.

  python3 cook.py GATE OLD NEW [CASES.jsonl]   prints caught, false alarms and the verdict: kept | reverted | inconclusive
A case is {"order": the owner's last message, "reply": the closing reply, "bad": true when the gate must block it}.
Default cases: .harness/evals/gatecases.jsonl. A gate version is loaded from `git show REV:GATE`. Stdlib, no model.
"""
import importlib.util
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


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


if __name__ == "__main__":
    gate, old, new = sys.argv[1:4]
    cases = [json.loads(l) for l in Path(sys.argv[4] if len(sys.argv) > 4 else ROOT / ".harness/evals/gatecases.jsonl").read_text().splitlines() if l.strip()]
    a, b = run(gate, old, cases), run(gate, new, cases)
    print(f"old {a}\nnew {b}\n{verdict(a, b)}")
