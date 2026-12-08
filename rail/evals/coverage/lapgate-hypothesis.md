# Experiment 1: the lap gate's lost-goal audit, stated before it ran, 2026-12-07

Top row of the coverage ranking: `fence:skills/suite/babysitter.md#1` (the prose lap gate). On three saved transcript
sets it holds the most burn: homelab-infra 6 events, 33.4M tokens; keynote-performance 12 events, 59.6M tokens; the
earlier LAB sessions 7 events, 19.5M tokens. Class: `lost-goal`. None of those turns names a ticket id, so the one
check that exists (`watch.py` dementia, anchored on ticket ids from the first owner turn) cannot see them.

Hypothesis: a compiled audit anchored on the content words of the owner's latest ask, failing when none of them
appears in the agent's last W turns after K turns of a run, fires before the owner restates the ask.

Metrics, in the reward's own order:
1. burn: tokens from the audit's first fail to the owner's restated ask, summed over the labeled `lost-goal` events
   (the baseline is the same sum if the existing ticket-id check were the only gate).
2. waste: model tokens the audit spends. Stdlib code reads the transcript, so 0 -> 0.
3. breach: any finding on a clean session, or on a labeled event of another class. One reverts the change.

Protocol: fit K and W on the first campus (homelab-infra) only, with zero findings on its clean sessions as the
constraint. Then replay the fitted pair, untouched, on the second campus (keynote-performance). The change is kept only
if burn drops on both and no breach appears on either. The gate runs in shadow: it prints `audit:` lines and the
prose fence stays as it is. Switching the fence (AUDIT-5) is the owner's call and is not part of this record.
