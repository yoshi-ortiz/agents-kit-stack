"""uigate: a claim about what the board shows needs a passing UI test of the app as it is now.

  python3 uigate.py run [URL] [SPEC]   drive the app in a real Chrome (uitest/run.mjs), write .bigbang/uitests/<stamp>-<time>.json and a screenshot
  python3 uigate.py < stop-event.json  Stop hook: blocks a reply that claims what the UI shows when no passing receipt matches the app's files
  python3 uigate.py replay FILE...     the same check over saved transcripts, at no model cost
A stamp is a hash of the app's files (app/*, editor.py, proposal.py). Change one and every older receipt is stale. A receipt is one file per run,
so nothing is shared. The gate stops the habit of saying "it works"; it does not read the screenshot for you: open it. Stdlib, no model.
"""
import hashlib
import json
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
APP = "skills/suite/determdinistic"
SPEC = ROOT / APP / "uitest/board.spec.json"
SKIP = re.compile(r"```.*?```|`[^`\n]*`|\"[^\"\n]*\"", re.S)
SUBJECT = re.compile(r"\b(after|before|the (board|map|app|ui)|on the (board|map)|comment cursor|cards?|blocks?|specs?|dotted|solid|inspector|toolbar|tools|hint|view|renders?|screen)\b", re.I)
RESULT = re.compile(r"\b(now|no longer|shows?|showing|visible|appears?|works?|unlocked|solid|moves?|persist\w*|fixed|same (controls|editing))\b", re.I)
NOT_A_CLAIM = re.compile(r"\b(not|never|nothing|if|would|should|will|can't|cannot|didn't|did not|haven't|unless|whether)\b|\?\s*$|^TLDR", re.I)


def stamp(root=ROOT):
    """12 hex digits over the app's files, in name order."""
    base = Path(root) / APP
    files = sorted((base / "app").glob("*")) + [base / "editor.py", base / "proposal.py"]
    h = hashlib.sha256()
    for f in files:
        if f.is_file():
            h.update(f.name.encode() + f.read_bytes())
    return h.hexdigest()[:12]


def claims(text):
    """The sentences that say what the UI shows or does, outside code and quotes."""
    out = []
    for s in re.split(r"(?<=[.!?])\s+|\n+", SKIP.sub(" ", text)):
        s = s.strip()
        if s and SUBJECT.search(s) and RESULT.search(s) and not NOT_A_CLAIM.search(s):
            out.append(s)
    return out


def receipts(root, current):
    out = []
    for f in sorted(Path(root).glob(".bigbang/uitests/*.json")):
        try:
            r = json.loads(f.read_text())
        except ValueError:
            continue
        if r.get("stamp") == current:
            out.append(r)
    return out


def verdict(text, root=ROOT):
    """The block reason, or '' when the reply may stand."""
    if not claims(text):
        return ""
    mine = receipts(root, stamp(root))
    if any(r.get("passed") for r in mine):
        return ""
    how = "python3 skills/fix/scripts/uigate.py run <url of the app on a copy of the board>"
    if mine:
        return f"The UI test of this version of the app failed. Fix it, run `{how}` again, then say what the board shows."
    return f"You claim what the UI shows with no UI test of this version of the app. Run `{how}`, open the screenshot it writes, then say what you saw."


def last_text(path):
    text = ""
    try:
        for line in Path(path).read_text(errors="ignore").splitlines():
            row = json.loads(line)
            if row.get("type") == "assistant":
                for c in (row.get("message") or {}).get("content") or []:
                    if isinstance(c, dict) and c.get("type") == "text":
                        text = c.get("text", "")
    except (OSError, ValueError):
        pass
    return text


def run(url, spec=SPEC, root=ROOT):
    s = stamp(root)
    out = Path(root) / ".bigbang/uitests" / f"{s}-{int(time.time())}.json"
    done = subprocess.run(["node", str(Path(root) / APP / "uitest/run.mjs"), str(spec), url, s, str(out)])
    print(f"receipt: {out}")
    return done.returncode


def main(argv):
    if argv[:1] == ["run"]:
        return run(argv[1] if len(argv) > 1 else "http://127.0.0.1:8766/", Path(argv[2]) if len(argv) > 2 else SPEC)
    if argv[:1] == ["replay"]:
        flagged = 0
        for f in argv[1:]:
            text = last_text(f)
            if claims(text):
                flagged += 1
                print(f"ui claim: {Path(f).stem[:8]} {claims(text)[0][:110]}")
        print(f"transcripts with a ui claim in the last reply: {flagged} of {len(argv) - 1}")
        return 0
    event = json.load(sys.stdin)
    if event.get("stop_hook_active"):
        return 0
    why = verdict(last_text(event.get("transcript_path", "")), Path(event.get("cwd") or ROOT))
    if why:
        print(json.dumps({"decision": "block", "reason": why}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
