# Cooking record: the cooking judge checks both directions of its rule, 2026-12-07
Interval: none: the change is logic, there is no token burn to bootstrap
N: 4
Minimum effect: none
Held-out: none: the judge is LAB code with no campus transcripts to replay
Settings tried: 1
Clean findings: not applicable
Verdict: inconclusive
Needs: 10 real records the old judge passed and the new one fails; 1 of 20 committed records found so far

Baseline: the old `cooking.judge` replayed on the 20 committed records and on 4 synthetic records, one per gap: a kept record with no second campus, a better reward reverted, a kept record whose baseline never ran, a main-eligible check without a second campus. The old judge passed all 4.
Change: `skills/fix/scripts/cooking.py` now fails a kept record without `Second campus: <name> agrees`, a record reverted despite a better reward and no breach, and a kept record whose baseline starts with `none`. Tests `skills/fix/scripts/cooking_test.py` (COOK-1 to COOK-4), red first.
Waste: 0 -> 0
Goliath burn: inf -> inf
Breach: none

## What was measured

- Replay: the new judge fails the 4 synthetic records the old one passed. On the 20 committed records it newly fails 1 (`2026-12-01-agy-layer.md`, kept with no second campus), and only if a commit touches it; `--audit` is unchanged.
- No token number moved. Burn is `inf -> inf` because no live ticket was won by this change. It improves the keep-or-revert decision, not the tank.
- `pits_test.py` fixtures gained a `Second campus:` line because the rule now requires it for `kept`.
