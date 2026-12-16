"""conclude: one verdict per cooking upgrade, kept, reverted or inconclusive, from raw transcripts at $0.

  python3 skills/fix/scripts/conclude.py run                 rerun every upgrade in .harness/evals/conclusive/upgrades.csv
  python3 skills/fix/scripts/conclude.py sample [--n 20]     draw the blind sample a second labeler fills in
  python3 skills/fix/scripts/conclude.py agree               agreement and kappa between that labeler and labels.csv
Burn is the tokens of a restated ask; a lower number is better, so a gain is a negative change. The interval is a seeded
bootstrap of the mean change per event. The noise floor is the 95th percentile gap between two resamples of the same
baseline (an A/A replay). The minimum effect is 2.8 standard errors, the size 80% power can see at 95% confidence.
"""
import csv
import glob
import math
import random
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import cooking  # noqa: E402
import coverage  # noqa: E402
import lapgate  # noqa: E402

SEED, DRAWS, CONF = 7, 2000, 0.95
SPECS = ".harness/evals/conclusive/upgrades.csv"
SAMPLE = ".harness/evals/coverage/blind-sample.csv"
TANK = Path.home() / ".claude/tank-ledger.jsonl"


def resample(values, rng):
    return statistics.mean(rng.choices(values, k=len(values)))


def interval(values, seed=SEED, draws=DRAWS):
    """(mean, low, high): seeded bootstrap of the mean; the same on every run."""
    rng = random.Random(seed)
    means = sorted(resample(values, rng) for _ in range(draws))
    return statistics.mean(values), means[int(draws * (1 - CONF) / 2)], means[int(draws * (1 + CONF) / 2) - 1]


def noise_floor(values, seed=SEED, draws=DRAWS):
    """A/A: how far two resamples of the same baseline drift apart, 95th percentile."""
    rng = random.Random(seed)
    gaps = sorted(abs(resample(values, rng) - resample(values, rng)) for _ in range(draws))
    return gaps[int(draws * CONF) - 1]


def min_effect(values):
    return 2.8 * statistics.stdev(values) / math.sqrt(len(values)) if len(values) > 1 else float("inf")


def verdict(changes, breach, heldout_ok):
    """(label, why) for per-event changes in burn, negative is better."""
    if breach:
        return "reverted", f"breach: {breach}"
    if len(changes) < cooking.MIN_N:
        return "inconclusive", f"N={len(changes)}, needs {cooking.MIN_N - len(changes)} more events"
    mean, low, high = interval(changes)
    if high < -min_effect(changes) and heldout_ok:
        return "kept", f"interval {low:,.0f} .. {high:,.0f}"
    if low >= 0:
        return "reverted", f"interval {low:,.0f} .. {high:,.0f} is not below zero"
    need = math.ceil((2.8 * statistics.stdev(changes) / max(abs(mean), 1)) ** 2)
    return "inconclusive", f"interval {low:,.0f} .. {high:,.0f} spans noise; about N={need} events needed"


def input_per_call(paths):
    calls = []
    for p in paths:
        seen = set()
        for row in coverage.load(p):
            m = row.get("message") or {}
            u = m.get("usage")
            if row.get("type") == "assistant" and u and m.get("id") not in seen:
                seen.add(m.get("id"))
                calls.append((u.get("input_tokens") or 0) + (u.get("cache_read_input_tokens") or 0) + (u.get("cache_creation_input_tokens") or 0))
    return calls


def context_line(paths):
    calls = input_per_call(paths)
    return f"context: median {statistics.median(calls):,.0f} peak {max(calls):,} input per call over {len(calls):,} calls" if calls else "context: no usage fields"


def tank_line():
    n = len(TANK.read_text().splitlines()) if TANK.exists() else 0
    return f"tank: {n} plan readings; " + ("enough to regress plan percent on tokens" if n >= 20 else "under 20, so plan percent per token is not measurable yet")


def lapgate_run(spec, root, out):
    fit, held = [sorted(glob.glob(spec[k])) for k in ("fit", "heldout")]
    k, w = int(spec["k"]), int(spec["w"])
    r, h = lapgate.replay(fit, root, k, w), lapgate.replay(held, root, k, w)
    breach = "; ".join(f"{x['clean_hit']} of {x['clean']} clean sessions fired" for x in (r, h) if x["clean_hit"]) or \
        "; ".join(f"{x['negatives_hit']} of {x['negatives']} other-class events fired" for x in (r, h) if x["negatives_hit"])
    changes = [-g for g in r["gains"]]
    label, why = verdict(changes, breach, h["gains"] and not h["clean_hit"])
    mean, low, high = interval(changes)
    out(f"audit: conclusive {spec['upgrade']} {label} {why}")
    out(f"  fit {len(fit)} sessions: N={len(changes)}, mean change {mean:,.0f} tokens per event, interval {low:,.0f} .. {high:,.0f}, "
        f"noise floor {noise_floor(r['gains']):,.0f}, minimum effect {min_effect(changes):,.0f}")
    out(f"  held-out {len(held)} sessions: N={len(h['gains'])}, caught {h['caught']}, clean sessions fired {h['clean_hit']} of {h['clean']}")
    out("  clean findings fit: " + (f"0 of {r['clean']} sessions (rule of three: at most {300 / r['clean']:.1f}%)" if not r["clean_hit"] else f"{r['clean_hit']} of {r['clean']} sessions ({r['clean_hit'] / r['clean']:.0%})"))
    out(f"  settings tried: {spec['settings']}")
    out("  " + context_line(fit) + " (shadow: the audit changes no call)")
    return label


def run(root=".", out=print):
    failed = False
    for spec in csv.DictReader(Path(root, SPECS).read_text().splitlines()):
        if spec["replay"] == "lapgate":
            label = lapgate_run(spec, root, out)
        else:
            text = Path(root, spec["record"]).read_text()
            f = cooking.fields(text)
            label = f.get("Verdict", "missing")
            out(f"audit: conclusive {spec['upgrade']} {label} N={f.get('N', '?')} {f.get('Needs', f.get('Interval', ''))}")
        problems = cooking.judge(Path(root, spec["record"]).read_text())
        if problems or label != cooking.fields(Path(root, spec["record"]).read_text()).get("Verdict"):
            failed = True
            out(f"FAIL: {spec['upgrade']}: record says {cooking.fields(Path(root, spec['record']).read_text()).get('Verdict')}, replay says {label}" + (f"; {problems[0]}" if problems else ""))
    out(tank_line())
    return int(failed)


def event_keys(root, paths):
    seen, out = set(), []
    for p in sorted(paths):
        owner, assistant, cost = coverage.parse(p)
        for e in coverage.events(owner, assistant, cost):
            if e["kind"] != "interrupt" and (e["quote"], e["burn"]) not in seen:
                seen.add((e["quote"], e["burn"]))
                out.append((Path(p).stem[:8], e["turn"], e["quote"], e["burn"]))
    return out


def sample(root=".", n=20, out=print):
    base = Path.home() / ".claude/projects/-Users-bebote-pro-Development-"
    events = event_keys(root, [p for d in ("homelab-infra", "keynote-performance", "cyber-skills") for p in glob.glob(f"{base}{d}/*.jsonl")])
    pick = sorted(random.Random(SEED).sample(events, min(n, len(events))))
    with open(Path(root, SAMPLE), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["session", "turn", "quote", "burn", "row", "class"])
        w.writerows([s, t, q, b, "", ""] for s, t, q, b in pick)
    out(f"wrote {SAMPLE}: {len(pick)} of {len(events)} events, seed {SEED}; a second labeler fills `row` and `class` without reading labels.csv")


def agree(root=".", out=print):
    mine = coverage.labels(root)
    rows = [r for r in csv.DictReader(Path(root, SAMPLE).read_text().splitlines()) if r["class"]]
    if not rows:
        out("agree: FAIL: the second labeler has filled no `class` yet")
        return 1
    pairs = [(mine[(r["session"], int(r["turn"]))]["class"], r["class"]) for r in rows if (r["session"], int(r["turn"])) in mine]
    po = sum(a == b for a, b in pairs) / len(pairs)
    ca, cb = [statistics.multimode([p[i] for p in pairs]) for i in (0, 1)]
    pe = sum((sum(a == c for a, _ in pairs) / len(pairs)) * (sum(b == c for _, b in pairs) / len(pairs)) for c in {x for p in pairs for x in p})
    out(f"agree: {len(pairs)} of {len(rows)} sampled events were labeled by both; agreement {po:.0%}, kappa {(po - pe) / (1 - pe) if pe < 1 else 1:.2f}")
    return 0


def main(argv):
    cmd = argv[:1]
    if cmd == ["run"]:
        return run()
    if cmd == ["sample"]:
        sample(n=int(argv[2]) if argv[1:2] == ["--n"] else 20)
        return 0
    if cmd == ["agree"]:
        return agree()
    print("usage: conclude.py run | sample [--n 20] | agree")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
