"""complaint_rate: how often the owner complains, per 100 of his own turns, before and after a change.

  python3 complaint_rate.py [--since EPOCH|YYYY-MM-DD] [--project TEXT]   rate over saved Claude and Codex transcripts; with --since, before and after it
A complaint is the owner's own words (wtf, what the fuck, just do, where's the, i didn't ask, you have, i already said, stop asking, ...), never a phrase
of the agent. Briefs and pasted material (over 700 characters) are not his voice. It is a number to compare, not a verdict: the two halves need enough
turns, and a changed context is judged on the same kind of work. Stdlib, no model.
"""
import glob
import json
import os
import re
import sys
import time
from pathlib import Path

COMPLAINT = re.compile(r"(\bwtf\b|what the (fuck|hell)|\bfuck|\bshit|\bjust (do|eject|run|use|click|fix|go)\b|where'?s the|where is the|i didn'?t ask|not what i|that'?s not what|"
                       r"\bi already (said|told)|how many times|stop (asking|explaining|defending|arguing|being)|don'?t (ask|explain|defend|justify|argue|lecture)|"
                       r"\byou have (the|my|full|everything|a )|\byou('re| are) meant to|\bwhy (are|do) you (still|keep|always)|\buseless\b|\bpatroniz|\blitigat)", re.I)
MAX = 700


def complaint(text):
    return bool(COMPLAINT.search(text))


def owner_turns(path):
    out = []
    for line in Path(path).read_text(errors="ignore").splitlines():
        try:
            row = json.loads(line)
        except ValueError:
            continue
        p = row.get("payload") or {}
        if row.get("type") == "user" and not row.get("isMeta") and not row.get("isSidechain"):
            c = (row.get("message") or {}).get("content")
            t = c if isinstance(c, str) else "\n".join(x.get("text", "") for x in c or [] if isinstance(x, dict) and x.get("type") == "text")
        elif row.get("type") == "response_item" and p.get("type") == "message" and p.get("role") == "user":
            t = "\n".join(x.get("text", "") for x in p.get("content") or [] if isinstance(x, dict))
        else:
            continue
        t = t.strip()
        if t and not t.startswith(("<", "[Request", "Caveat:", "#")) and len(t) <= MAX and "tool_use_id" not in line[:200]:
            out.append(t)
    return out


def rate(files):
    turns = complaints = 0
    for f in files:
        for t in owner_turns(f):
            turns += 1
            complaints += complaint(t)
    return {"turns": turns, "complaints": complaints, "per_100": round(100 * complaints / turns, 1) if turns else 0.0}


def compare(files, since):
    old = [f for f in files if Path(f).stat().st_mtime < since]
    new = [f for f in files if Path(f).stat().st_mtime >= since]
    return rate(old), rate(new)


def transcripts(project=""):
    found = glob.glob(os.path.expanduser("~/.claude/projects/*/*.jsonl")) + glob.glob(os.path.expanduser("~/.codex/sessions/*/*/*/*.jsonl"))
    return [f for f in found if project.lower() in f.lower() or (project and project.lower() in Path(f).read_text(errors="ignore")[:4000].lower())]


def main(argv):
    since = project = None
    if "--since" in argv:
        v = argv[argv.index("--since") + 1]
        since = float(v) if v.replace(".", "").isdigit() else time.mktime(time.strptime(v, "%Y-%m-%d"))
    project = argv[argv.index("--project") + 1] if "--project" in argv else ""
    files = transcripts(project)
    if since is None:
        print(json.dumps(rate(files)))
    else:
        a, b = compare(files, since)
        print("before", json.dumps(a))
        print("after ", json.dumps(b))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
