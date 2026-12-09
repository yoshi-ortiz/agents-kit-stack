"""coach_effect: does a LAB coaching message change what the owner has to say? Owner complaints and replies that end asking, before and after each message.

  python3 coach_effect.py [FILE...] [--size N] [--all-peers]   default: every saved Claude transcript, N = 15 owner turns each side of a message; --all-peers counts every peer session's message, not only the LAB's
A coaching message is a cross-session message whose body opens with "LAB coach", "LAB director" or "LAB:". For each one, the N owner turns before it and the N after it
give a complaint rate (complaint_rate.complaint) and a rate of agent replies that end asking (askgate.asks). The result is a number per message and a sign,
not a verdict that coaching works: sessions differ, a message arrives when things already went wrong, and the owner's mood moves on its own. It says "measured"
only with 30 owner turns on each side. Stdlib, no model.
"""
import glob
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import askgate  # noqa: E402
import complaint_rate  # noqa: E402

LAB = re.compile(r"(?i)^\s*(LAB coach|LAB director|LAB:)")
MIN_TURNS = 30


def body(text):
    return re.sub(r"</?cross-session-message[^>]*>", "", text).replace("Another Claude session sent a message:", "").strip()


def is_coaching(text):
    return "<cross-session-message" in text and bool(LAB.match(body(text)[:60]))


def events(path):
    """[(kind, text)] in order: kind is owner, agent or coach; other sessions' notes and tool results are left out."""
    out = []
    for line in Path(path).read_text(errors="ignore").splitlines():
        try:
            row = json.loads(line)
        except ValueError:
            continue
        msg = row.get("message") or {}
        c = msg.get("content")
        if row.get("type") == "user" and not row.get("isSidechain"):
            t = c if isinstance(c, str) else "\n".join(x.get("text", "") for x in c or [] if isinstance(x, dict) and x.get("type") == "text")
            t = t.strip()
            if "<cross-session-message" in t:  # a peer session's message: marked meta in the transcript, so it is read before the meta filter
                out.append(("coach" if is_coaching(t) else "peer", t))
            elif row.get("isMeta"):
                continue
            elif t and not t.startswith(("<", "[Request", "Caveat:")) and len(t) <= complaint_rate.MAX:
                out.append(("owner", t))
        elif row.get("type") == "assistant":
            t = "\n".join(x.get("text", "") for x in c or [] if isinstance(x, dict) and x.get("type") == "text") if isinstance(c, list) else ""
            if t.strip():
                out.append(("agent", t))
    return out


def count(evs):
    owner = [t for k, t in evs if k == "owner"]
    replies = [t for k, t in evs if k == "agent"]
    return {"owner": len(owner), "complaints": sum(complaint_rate.complaint(t) for t in owner), "replies": len(replies), "asks": sum(bool(askgate.asks(t)) for t in replies)}


def windows(path, size=15, kinds=("coach",)):
    evs = events(path)
    out = []
    for i, (k, _) in enumerate(evs):
        if k not in kinds:
            continue
        before, n = [], 0
        for e in reversed(evs[:i]):
            if e[0] == "owner":
                n += 1
                if n > size:
                    break
            before.append(e)
        after, n = [], 0
        for e in evs[i + 1:]:
            if e[0] == "owner":
                n += 1
                if n > size:
                    break
            after.append(e)
        out.append({"before": count(before), "after": count(after)})
    return out


def rate(ws, part, num, den):
    return round(100 * sum(w[part][num] for w in ws) / max(sum(w[part][den] for w in ws), 1), 1)


def summary(ws_):
    sign = lambda w: (w["after"]["complaints"] / max(w["after"]["owner"], 1)) - (w["before"]["complaints"] / max(w["before"]["owner"], 1))  # noqa: E731
    return {"messages": len(ws_), "owner_before": sum(w["before"]["owner"] for w in ws_), "owner_after": sum(w["after"]["owner"] for w in ws_),
            "complaints_before": rate(ws_, "before", "complaints", "owner"), "complaints_after": rate(ws_, "after", "complaints", "owner"),
            "asks_before": rate(ws_, "before", "asks", "replies"), "asks_after": rate(ws_, "after", "asks", "replies"),
            "fewer": sum(sign(w) < 0 for w in ws_), "same": sum(sign(w) == 0 for w in ws_), "more": sum(sign(w) > 0 for w in ws_)}


def verdict(s):
    if min(s["owner_before"], s["owner_after"]) < MIN_TURNS:
        return "unproven", f"{s['owner_before']} owner turns before and {s['owner_after']} after: {MIN_TURNS} each side are needed"
    return "measured", (f"complaints per 100 owner turns {s['complaints_before']} -> {s['complaints_after']}; replies that end asking per 100 {s['asks_before']} -> {s['asks_after']}; "
                        f"{s['fewer']} messages with fewer complaints after, {s['same']} the same, {s['more']} more")


def main(argv):
    size = int(argv[argv.index("--size") + 1]) if "--size" in argv else 15
    kinds = ("coach", "peer") if "--all-peers" in argv else ("coach",)
    files = [a for a in argv if a.endswith(".jsonl")] or glob.glob(os.path.expanduser("~/.claude/projects/*/*.jsonl"))
    all_w = []
    for f in files:
        try:
            all_w += windows(f, size, kinds)
        except OSError:
            continue
    s = summary(all_w)
    print(json.dumps(s))
    print("verdict:", *verdict(s))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
