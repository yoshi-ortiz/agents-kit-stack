# Cooking record: the lap gate's lost-goal audit, 2026-12-07
Interval: -5305224 .. -479756 (95% bootstrap, seed 7; burn change per lost-goal event, tokens, negative is better)
N: 6
Minimum effect: 4277342
Held-out: keynote-performance disagrees: 3 of 13 clean sessions fired
Settings tried: 57
Clean findings: 44 of 114 sessions on the fit campus (39%), 3 of 13 on the held-out one
Verdict: reverted

Baseline: the lap gate with only its ticket-id check (`watch.py` dementia), replayed on the 114 clean and 6 lost-goal sessions of homelab-infra; 33,407,102 tokens of burn on the 6 labeled lost-goal events.
Change: `skills/fix/scripts/lapgate.py`, a compiled audit that prints `audit: lap-gate fail` when none of the owner's latest ask words appears in the agent's last W turns after K turns of a run. It ran in shadow only: nothing installed it and `skills/suite/babysitter.md` is unedited. Hypothesis and metrics: `rail/evals/coverage/lapgate-hypothesis.md`.
Waste: 0 -> 0
Goliath burn: 33407102 -> 17976825
Breach: 80 findings on 114 clean homelab sessions at k=8 w=6; no pair of K 4 to 48 and W 3 to 32 gave zero. Keynote-performance (second campus): 7 findings on 13 clean sessions. LAB sessions: 29 findings on 36.

## Why reverted

- Burn fell 15.4M tokens on three of six events, and the rule says a breach reverts first. The audit finds drift in clean sessions, so it would stop good runs.
- The second campus agrees on the breach. It differs on recall: 5 of 12 events at keynote against 3 of 6 at homelab, and 0 of 8 in the LAB sessions.
- `lapgate.py` stays as the replay harness for the next candidate. It is not wired into a hook or the fence.
