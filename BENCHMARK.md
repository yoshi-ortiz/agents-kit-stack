# Benchmark: context for the agent that measures the ADK

**Question.** Does this ADK beat today's on the owner's real requests: no extra cost, fewer repeated corrections?
**Verdict, 2026-12-22: not yet.** It does not cost more. That it repeats fewer corrections is not shown.

## Win

All three, over at least three counted pairs:

1. Average cost is not above today's.
2. More held-out corrections stopped on his subject than today.
3. No more let-pass turns interrupted than today.

A miss on any one is a no. Say which, and what gets deleted next.

## Two tests

### Saved corrections: when a rule speaks, over 212 real turns of his

`python3 replay.py all`. The turns stay in `~/.claude/adk/cases`, private. `score.py` in
`~/clean-adk-proof/pairs` splits out the held-out ones, those from sessions no rule was written from. A rule that speaks is not yet
a correction stopped.

### Paired runs: the cost to finish one real request; about $1.20 a pair

In `~/clean-adk-proof/pairs`. `today/` and `clean/` must sit beside the script: two copies of the loklik campus at `1fd131b`, no remote.

- Same words, model (sonnet) and permissions, a budget of $1.50 a run.
- `run.sh` blocks `controllerd` because the real cutter answers to it. Keep the block.
- Start no run past 89% of the 5-hour tank.

A pair does not count when one side could not run its tests, or a kit changed between runs. Record why.

## Results so far

One request: "spec and develop the outlining algorithm (silouettes, simplified geometrical)".

| Pair | Today | Clean | Counts |
| --- | --- | --- | --- |
| 1 | $1.010 | $0.451 | no: today could not run its tests |
| 2 | $0.534 | $0.645 | yes; clean still had the old `lead` rule |
| 3 | $0.635 | $0.485 | yes |
| 4 | $0.734 | $0.565 | yes |
| 5 | $0.839 | $0.641 | no: clean could not run its tests |
| **Average of 2 to 4** | **$0.634**, 26,771 out, 1.33 M in | **$0.565**, 20,999 out, 0.95 M in | |

| Held-out turns | Today | Clean |
| --- | --- | --- |
| 52 corrected: a rule spoke | 4 | 19 |
| 52 corrected: on his subject | 2 | 5 |
| 149 let pass: interrupted | 11 | 30 |
| After the flow landed, same turns: a rule spoke | 4 | 11 |
| on his subject | 2 | 3 |
| let pass: interrupted | 11 | 8 |

### Promises

`python3 replay.py promises`: lines passed; 17 turns stopped, 11 interrupted throughout. The judge marks one kept.

```text
2026-12-24 trust deadline waste tools methods
before     2/7   1/9      1/7   0/9   0/8
trust      10/11 1/9      1/7   0/9   0/8
deadline   10/11 12/12    1/7   0/9   0/8
waste      10/11 12/12    7/7   0/9   0/8
tools      10/11 12/12    7/7   9/9   0/8
methods    10/11 12/12    7/7   9/9   8/9
judged     11/12 12/12    9/9   10/10 11/12
unjudged   15/15 17/17    11/11 10/10 11/12
```

### Primitives

`python3 replay.py complete`: lines passed.

```text
2026-12-24 built 27/28  judged by Gemini: 12 faults  repaired 35/36, unjudged
           second judge: 6 faults  repaired 36/37
```

### Economy

2026-12-27, his order: "make the token economic productivity decisions".

- **Return:** corrections per 100 of his messages; 31 this week. Accepted results, 2 in 5 weeks, are too few to compare.
- **Judge:** at most $0.06 a delivery: 160 corrections in 1800 messages, $0.69 each.
- **Stops:** a refusal costs $0.05, a correction $0.69: keep a rule right over 7% of the time. None is loosened.
- **End:** above 15 on 2027-01-10, nothing new is built.
- **Hook, 27 MB:** 0.32 s to 0.18. Later import of `tempfile`: within noise, reverted.

## What these numbers do not prove

- No rule spoke in pairs 3 and 4: the cost gap may be chance.
- `goal` and `ticket` have no score. The one request never leads others.
- "On his subject" was not judged blind.
- `pick`, `watch` and `narrow` were narrowed on these turns: none is held out now. Score on corrections saved after 2026-12-22.
- The saved turns carry no token counts: `lead` has no score.

Add rows; never rewrite one.
