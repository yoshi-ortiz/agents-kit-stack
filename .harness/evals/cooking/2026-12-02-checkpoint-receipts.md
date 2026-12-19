# Cooking record: a shot is cooked in checkpoints, 2026-12-02

Baseline: homelab-infra CEO shot `9299daec` of 2026-12-02 (04:53 to 06:30 UTC), cooked as one episode: no verdict until the end, a regression or stall visible only when the LAB looked
Change: `cooking.py` reads `Shot:` and `Checkpoint:` lines (each kept slice follows the Cooking rule, a pass over `[budget] checkpoint_minutes` (default 20) with no checkpoint fails, `--main <record>` marks a record main-eligible); `shots.md` "cooked in checkpoints"; contract "Checkpoint receipts"; `test_cooking_checkpoints_cap_a_shot_and_gate_main`
Waste: 43.7 -> 43.7
Goliath burn: inf -> inf
Breach: none
Verdict: provisional
Expires: 2026-12-25
Verified: 2026-12-18 (kept provisional: missing RESULT stats / Interval / Held-out; `python3 skills/fix/scripts/cooking_test.py` -> 11 tests OK, `python3 skills/fix/scripts/pits_test.py` -> 60 tests OK)

## Replay (the CTO deliveries in CEO `9299daec`: 05:01, 05:05, 05:08, 05:10, 05:20, 05:24, 05:27, 06:13, 06:14, 06:16, 06:23)

- Baseline: one 1 h 37 min episode, one verdict at the end; the 05:41 stall (goldfish done, CTO idle) cost 13.8 min before anyone saw it.
- Change: the audit flags `46 min pass between 05:27 and 06:13 with no checkpoint (limit 20)`, the span holding the stall and the PC-2 build, so the shot is cut into slices there instead of at its end.
- Cost: reading the record is a script; no tokens. Suite: `pits_test.py` 47 OK.

## Why provisional

- Burn is `inf -> inf` and waste is unchanged, so under the Cooking rule it cannot be kept: the reward is earlier detection, replayed from timestamps on one campus and one shot.
- Rerun cold on the next homelab shot: the CTO writes a `Checkpoint:` line per QA delivery. Revert if a shot with checkpoints burns more tokens per live ticket than this baseline, or if the CTO's checkpoint lines cost more than they find.
- The 20 minute default is not measured; tune `[budget] checkpoint_minutes` after one shot.
