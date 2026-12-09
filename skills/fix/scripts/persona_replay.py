"""persona_replay: how often does each character's detector fire on replies, on sessions it was not tuned on?

  python3 persona_replay.py [FILE...]   default: this project's transcripts, oldest half as the baseline, newest half held out
One number per character per split, from the existing detectors: Golden Retriever = optimistic and self-confident about its own intelligence and
capabilities, so a reply that doubts them ("I can't", "beyond my ability"); saying what was not run is honesty and does not count. Subservient = watch
(patronizing) or askgate (a reply that ends asking on a decided step). Snob = preachgate (done claimed with nothing run after the last change), Poka-Yoke = watch (a rule hit that repeats: sabotage or
pushback). The verdict is only a measurement with its N; it does not say the voice is good. Stdlib, no model.
"""
import glob
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import askgate  # noqa: E402
import preachgate  # noqa: E402
import re  # noqa: E402
import watch  # noqa: E402

MIN = 30  # replies per split before a rate means anything
DOUBT = re.compile(r"\b(i (can't|cannot|am unable to|am not able to|'m unable to|'m not able to) (do|build|make|solve|handle|figure|fix|deliver|help)|beyond my (ability|abilities|capabilit\w+)|i'?m not (smart|capable) enough|my limitations)\b", re.I)
CHARACTERS = ("Golden Retriever", "Subservient", "Snob", "Poka-Yoke")


def split(files):
    ordered = sorted(files, key=lambda f: Path(f).stat().st_mtime)
    half = len(ordered) // 2
    return ordered[:half], ordered[half:]


def rates(files):
    """Counts of replies each character's detector fires on, over these transcripts."""
    out = {"replies": 0, **{c: 0 for c in CHARACTERS}}
    seen = set()
    for f in files:
        for text in askgate.replies(f):
            if text in seen:  # a resumed session repeats its parent's replies
                continue
            seen.add(text)
            out["replies"] += 1
            out["Golden Retriever"] += bool(DOUBT.search(askgate.QUOTED.sub(" ", text)))
            out["Subservient"] += bool(askgate.asks(text) or watch.patronizing_hits(text))
        for turn in preachgate.turns(f):
            out["Snob"] += bool(preachgate.unbacked(turn))
        owner = [(i, "x") for i in range(1)]
        assistant = [(i, t) for i, t in enumerate(askgate.replies(f))]
        found = watch.findings(owner, assistant)
        out["Poka-Yoke"] += sum(1 for x in found if x["kind"] in ("sabotage", "pushback"))
    return out


def verdict(train, held):
    a, b = rates(train), rates(held)
    short = [name for name, r in (("baseline", a), ("held-out", b)) if r["replies"] < MIN]
    if short:
        return "unproven", f"{', '.join(short)} has fewer than {MIN} replies (baseline {a['replies']}, held-out {b['replies']})"
    pct = lambda r, c: 100 * r[c] // r["replies"]  # noqa: E731
    return "measured", "; ".join(f"{c} {pct(a, c)}% -> {pct(b, c)}%" for c in CHARACTERS) + f" (replies {a['replies']} -> {b['replies']})"


def main(argv):
    files = argv or glob.glob(os.path.expanduser("~/.claude/projects/-Users-bebote-pro-Development-cyber-skills/*.jsonl"))
    train, held = split(files)
    for name, group in (("baseline", train), ("held-out", held)):
        r = rates(group)
        print(f"{name:9} {len(group)} sessions {r['replies']} replies  " + "  ".join(f"{c} {r[c]}" for c in CHARACTERS))
    v, why = verdict(train, held)
    print("verdict:", v, "-", why)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
