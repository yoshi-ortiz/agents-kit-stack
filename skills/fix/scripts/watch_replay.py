"""watch_replay: replay saved transcripts through watch.py and say whether the method may be kept (REF-23 cooking).

`python3 watch_replay.py MANIFEST.json` prints one line per entry and `kept` when every positive is flagged and no
negative is, `reverted` otherwise, `unproven` when a transcript is missing on this machine. Exit 0 only on `kept`.
Known misses are listed, never counted as passes.
"""
import glob
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import watch  # noqa: E402


def find(pattern):
    hits = sorted(glob.glob(os.path.expanduser(pattern)))
    return hits[0] if hits else None


def replay(manifest):
    """(verdict, lines)."""
    lines, bad, missing = [], 0, 0
    for kind, entries in (("positive", manifest["positives"]), ("negative", manifest["negatives"])):
        for e in entries:
            path = find(e["match"])
            if not path:
                missing += 1
                lines.append(f"unproven {kind} {e['match']}: no transcript on this machine")
                continue
            owner, assistant = watch.turns(watch.load(path), e["agent"])
            got = {(f["kind"], f["turn"]) for f in watch.findings(owner, assistant, watch.sends(watch.load(path), e["agent"]),
                                                                   set(e.get("lab_ids", [])))}
            if kind == "positive":
                want = {tuple(x) for x in e["expect"]}
                lost = want - got
                bad += bool(lost)
                lines.append(f"{'FAIL' if lost else 'ok  '} positive {os.path.basename(path)[:30]}: flagged {sorted(want & got)} missed {sorted(lost)}")
                for miss in e.get("known_miss", []):
                    lines.append(f"known miss {os.path.basename(path)[:30]}: {tuple(miss)} {'now flagged' if tuple(miss) in got else 'still missed'}: {e['known_miss_why']}")
            else:
                bad += bool(got)
                lines.append(f"{'FAIL' if got else 'ok  '} negative {os.path.basename(path)[:30]}: {sorted(got) or 'no findings'}")
    verdict = "reverted" if bad else "unproven" if missing else "kept"
    return verdict, lines + [f"{verdict}: {len(manifest['positives'])} positive(s), {len(manifest['negatives'])} negative(s), {missing} missing; owed: {len(manifest.get('owed', []))}"]


def main(argv, out=print):
    if not argv:
        out("usage: watch_replay.py MANIFEST.json")
        return 2
    verdict, lines = replay(json.loads(Path(argv[0]).read_text()))
    for line in lines:
        out(line)
    return 0 if verdict == "kept" else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
