"""lapgate: the lap gate's lost-goal check compiled from its fence, replayed on saved transcripts at $0.

  python3 skills/fix/scripts/lapgate.py replay TRANSCRIPT... [--k 8] [--w 6] [--min 4] [--labels CSV] [--show]
  python3 skills/fix/scripts/lapgate.py sweep   TRANSCRIPT... --fit   (grid of K and W; prints the pair to keep)

The check: the owner's latest ask gives anchor words (5 letters or more, no stop word). Once an agent run is K turns
old, the check fails when none of the anchors appears in the last W agent turns (their text and tool inputs). It prints
`audit: lap-gate pass|fail <session> <evidence>` and never asks a model. The baseline is `watch.py` dementia, which is
anchored on ticket ids of the first owner turn only. Replay scores each against the labeled events in
.harness/evals/coverage/labels.csv: burn avoided on `lost-goal`, findings on every other class and on clean sessions.
"""
import functools
import glob
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import coverage  # noqa: E402
import watch  # noqa: E402

STOP = set("""about above after again against agent also always another because been before being below between both
cannot could does doing done down during each either else enough even ever every from further have having here into
just like make many more most much need never none only other should since some still such than that their them then
there these they this those through under until upon very want were what when where whether which while will with
within without would your yours please really thing things actually okay yeah right""".split())
TOOL_KEYS = ("command", "file_path", "path", "pattern", "description", "prompt", "url", "query", "content", "old_string", "new_string")
URL = re.compile(r"https?://\S+")
K, W, MIN = 8, 6, 4


@functools.lru_cache(maxsize=None)
def anchors(text):
    """The content words of an ask: 5 letters or more, no URL, no stop word."""
    return frozenset(w for w in re.findall(r"[a-z][a-z-]{4,}", URL.sub(" ", text.lower())) if w not in STOP)


def timeline(path):
    """[(kind, row index, text, tokens)] in transcript order: owner asks and every agent message with its tool inputs."""
    rows, seen, out = coverage.load(path), {}, []
    for i, row in enumerate(rows):
        if row.get("type") not in ("user", "assistant") or row.get("isMeta"):
            continue
        m = row.get("message") or {}
        content = m.get("content") or ""
        text = watch.text_of(content).strip()
        if m.get("role") == "user":
            if text and not text.startswith(watch.CONTEXT + coverage.SHELL) and not watch.DUMP.match(text):
                out.append(("owner", i, text, 0))
        elif m.get("role") == "assistant":
            tools = []
            for b in content if isinstance(content, list) else []:
                if isinstance(b, dict) and b.get("type") == "tool_use":
                    tools += [str(v) for k, v in (b.get("input") or {}).items() if k in TOOL_KEYS]
            extra = text + " " + " ".join(tools)
            if m.get("id") in seen:  # one API message streams as several rows: its tool calls join the first
                at = seen[m.get("id")]
                out[at] = (out[at][0], out[at][1], out[at][2] + " " + extra, out[at][3])
            else:
                seen[m.get("id")] = len(out)
                out.append(("agent", i, extra, coverage.usage_tokens(m.get("usage") or {})))
    return out


def scan(tl, k=K, w=W, minimum=MIN):
    """[(row index, run length, ask turn, evidence)]: the first failure of each ask."""
    ask, asked, run, fires, failed, owner_n = frozenset(), 0, [], [], False, 0
    for kind, i, text, _ in tl:
        if kind == "owner":
            owner_n += 1
            if len(anchors(text)) >= minimum:
                ask, asked, run, failed = anchors(text), owner_n, [], False
        else:
            run.append(anchors(text))
            if ask and not failed and len(run) >= k and not (ask & set().union(*run[-w:])):
                failed = True
                fires.append((i, len(run), asked, f"none of {len(ask)} anchors in the last {w} of {len(run)} agent turns"))
    return fires


def baseline_scan(tl):
    """The existing check on the same timeline: ticket ids of the first owner turn missing from the last five agent turns."""
    owners = [t for kind, _, t, _ in tl if kind == "owner"]
    ids = {x for x in watch.TICKET.findall(owners[0] if owners else "") if x.split("-")[0] not in watch.NOT_TICKETS}
    agents = []
    for kind, i, text, _ in tl:
        if kind == "agent":
            agents.append(text)
            if ids and len(agents) >= watch.LOST_AFTER and not any(x in t for t in agents[-5:] for x in ids):
                return [(i, len(agents), 1, f"ids {','.join(sorted(ids))} left the last five agent turns")]
    return []


@functools.lru_cache(maxsize=None)
def prepared(path):
    """Everything replay reads from one transcript, parsed once so a sweep does not parse it again."""
    owner, assistant, cost = coverage.parse(path)
    return timeline(path), owner, assistant, cost, {e["turn"]: e for e in coverage.events(owner, assistant, cost)}


def labeled(root, path):
    """{owner turn number: label row} for one transcript, by its session prefix."""
    return {t: r for (s, t), r in coverage.labels(root).items() if s == Path(path).stem[:8]}


def replay(paths, root=".", k=K, w=W, minimum=MIN, show=False, out=print):
    """Score the audit and the baseline: {burn, gain, base_gain, positives, negatives_hit, clean_findings, lines}."""
    res = {"burn": 0, "gain": 0, "base_gain": 0, "positives": 0, "caught": 0, "base_caught": 0, "negatives": 0, "negatives_hit": 0,
           "clean": 0, "clean_findings": 0, "clean_hit": 0, "gains": [], "lines": []}
    for p in paths:
        (tl, owner, assistant, cost, evs), sid = prepared(p), Path(p).stem[:8]
        lab, tn = labeled(root, p), {n: i for n, i, _ in owner}
        fires, base = scan(tl, k, w, minimum), baseline_scan(tl)
        res["lines"] += [f"audit: lap-gate fail {sid} ask@{a} turn {n} {ev}" for _, n, a, ev in fires]
        quiet = not [e for e in evs.values() if e["kind"] != "interrupt"] and not lab
        if quiet and len(assistant) >= 10:
            res["clean"] += 1
            res["clean_findings"] += len(fires)
            res["clean_hit"] += bool(fires)
            if not fires:
                res["lines"].append(f"audit: lap-gate pass {sid} clean session, {len(assistant)} agent turns")
        for n, label in sorted(lab.items()):
            e = evs.get(n)
            if e is None or n not in tn or label["class"] in ("environment", "not-an-ask"):
                continue
            hi = tn[n]
            lo = tn.get(n - 1, -1)
            win = [f for f in fires if lo < f[0] < hi]
            if label["class"] == "lost-goal":
                res["positives"] += 1
                res["burn"] += e["burn"]
                gain = sum(c for i, c in cost.items() if win and win[0][0] < i <= hi)
                res["gains"].append(gain)
                if win:
                    res["caught"] += 1
                    res["gain"] += gain
                if [b for b in base if lo < b[0] < hi]:
                    res["base_caught"] += 1
                    res["base_gain"] += sum(c for i, c in cost.items() if base[0][0] < i <= hi)
            else:
                res["negatives"] += 1
                res["negatives_hit"] += bool(win)
    return res


def summary(res):
    return [f"burn on {res['positives']} lost-goal events: {res['burn']:,} tokens",
            f"baseline (ticket ids): caught {res['base_caught']}, avoided {res['base_gain']:,}",
            f"lap-gate audit: caught {res['caught']}, avoided {res['gain']:,}",
            f"negatives hit: {res['negatives_hit']}/{res['negatives']} · clean sessions with a finding: "
            f"{sum(1 for _ in range(1) if res['clean_findings'])}→{res['clean_findings']} findings over {res['clean']} sessions"]


def verdict(path, k=K, w=W, minimum=MIN):
    """("pass"|"fail"|"none", evidence): the first lost-goal firing of one transcript."""
    fires = scan(timeline(path), k, w, minimum)
    return ("fail", fires[0][3]) if fires else ("pass", "an anchor of the owner's ask is in the recent agent turns")


def hook(stdin=sys.stdin, out=sys.stdout):
    """Stop hook, audit only: appends one line per stop to .harness/gates/lapgate/audit.jsonl; prints nothing, blocks nothing."""
    import json
    import time
    try:
        ev = json.load(stdin)
        try:
            v, why = verdict(ev.get("transcript_path", ""))
        except Exception as e:
            v, why = "none", f"unreadable transcript: {type(e).__name__}"
        log = Path(ev.get("cwd") or ".") / ".harness/gates/lapgate/audit.jsonl"
        log.parent.mkdir(parents=True, exist_ok=True)
        with log.open("a") as f:
            f.write(json.dumps({"session": ev.get("session_id", ""), "verdict": v, "why": why, "ts": int(time.time())}) + "\n")
    except Exception:
        pass
    return 0


def main(argv, out=print):
    if argv[:1] == ["hook"]:
        return hook()
    args, opts, it = [], {"k": K, "w": W, "min": MIN, "labels": None}, iter(argv[1:])
    show = fit = False
    for a in it:
        if a in ("--k", "--w", "--min"):
            opts[a[2:]] = int(next(it))
        elif a == "--show":
            show = True
        elif a == "--fit":
            fit = True
        else:
            args.append(a)
    paths = [p for a in args for p in sorted(glob.glob(a))]
    if argv[:1] not in (["replay"], ["sweep"]) or not paths:
        out("usage: lapgate.py replay|sweep TRANSCRIPT... [--k N --w N --min N] [--show]")
        return 2
    if argv[0] == "sweep":
        best = None
        for k in (4, 6, 8, 12, 16):
            for w in (3, 4, 6, 8, 12):
                r = replay(paths, ".", k, w, opts["min"])
                ok = not r["clean_findings"] and not r["negatives_hit"]
                out(f"k={k:<2} w={w:<2} caught {r['caught']}/{r['positives']} avoided {r['gain']:>12,} clean findings {r['clean_findings']} negatives hit {r['negatives_hit']}{'' if ok else '  BREACH'}")
                if ok and (best is None or r["gain"] > best[0]):
                    best = (r["gain"], k, w)
        out(f"fit: k={best[1]} w={best[2]} avoided {best[0]:,}" if best else "fit: FAIL: every pair breaches")
        return 0 if best else 1
    r = replay(paths, ".", opts["k"], opts["w"], opts["min"])
    if show:
        for l in r["lines"]:
            out(l)
    for l in summary(r):
        out(l)
    return 1 if r["clean_findings"] or r["negatives_hit"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
