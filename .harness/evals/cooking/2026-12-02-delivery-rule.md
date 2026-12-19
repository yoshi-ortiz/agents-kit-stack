# Cooking record: Delivery goes up every hop and counts only once the receiver woke, 2026-12-02

Baseline: homelab-infra stall of 2026-12-02 05:41 UTC (goldfish `pc2-chat-controls` done, PC-2 CTO idle since 05:38, CEO idle since 05:36), the method as run: no hop check, the CEO woke the CTO at 05:54:48 after two LAB messages
Change: `skills/fix/scripts/delivery.py` run by each keeper pass on `list_sessions` (a finished session whose starter has not run for 5 min is stale; it prints `recheck: N s` while a hop is young); `shots.md` "Delivery goes up the chain" plus the keeper rule; GLOSSARY `Delivery`, `Chain`, `Brief`; contract "Delivery wakes its receiver"; three `DeliveryTests`
Waste: 43.7 -> 43.7
Goliath burn: inf -> inf
Breach: none
Verdict: inconclusive
Needs: unverified/needs-rerun — cold rerun on a real homelab chain stall to measure hop latency and false positives (was provisional, expired 2026-12-04)

## Replay (`scratchpad/replay.py`: the real 05:45:17 keeper pass, then the pass the script schedules, on the fixture's real timestamps)

- Baseline: goldfish to CTO undelivered 13.8 min (05:41:00 to 05:54:48); one wake, sent by the CEO.
- Change: pass 05:45:17 flags the CTO to CEO hop and prints `recheck: 60 s`; pass 05:46:17 flags goldfish to CTO and wakes the CTO. Goldfish to CTO undelivered 5.3 min (8.5 min sooner).
- Cost: one extra wake. The CTO's 05:38 turn was its own start with no report, so waking the CEO for it was a false positive. At the CEO's 179.7k median call that is +0.18M of 22.93M input, so the startup share (10.02M, 43.7%, `pits` on CEO `9299daec`) does not move at one decimal.
- Suite: the guardrail test command, 210 tests OK (3 skipped); `pits_test.py` 45 OK with the three `DeliveryTests`.
- Gates: the CEO transcript reads derail 9%, so no dementia signal; its owner-ask breaches (6 asks in one shot, one question twice) are unrelated to this change.

## Why provisional

- Burn is `inf -> inf`: no ticket went live inside the window, so equal burn and no lower waste cannot be `kept` under the Cooking rule. The reward this change targets (a delivery reaching its receiver sooner) is a latency, and the replay models it from timestamps; no live stall has run with the check.
- One fixture, one campus, and the keeper cadence (20 min, 60 s while a hop is young) is part of the method: a pass that lands just after a hop opens still waits up to the grace.
- Rerun cold on the next real stall of the homelab chain, and cut the false positive (a child's first turn with no report) if it recurs. Revert if a stale hop is flagged and woken more than twice with no delivery in it.
