# Cooking record: the jump is replayed, verified and aligned, 2026-12-03

Baseline: the jump as run on 2026-12-03 04:22-05:11 UTC: it waited 161 min on a session asking the owner, the tank gate refused its start, the new CEO was detached and left its CTOs reporting nowhere, nothing read whether the new CEO committed, and the campus kept a stale copy of `ora.md`; the owner repeated the order four times
Change: `jump.py --verify` (a base commit within the hour, read from the campus's own git), `--lab` (the LAB names itself, since the listing leaves it out), `report()`; `jump_replay.py` over `quantum-jump-scenarios.json` (eight raw-row scenarios, three verifies); the invariants and failure-mode table in `context/quantum-jump.md`; `test_REF_29_*`
Waste: 43.7 -> 43.7
Goliath burn: inf -> inf
Breach: none
Verdict: provisional
Expires: 2026-12-25
Verified: 2026-12-18 (kept provisional: missing RESULT stats / Interval / Held-out; `watch_test.py -k REF_29` green in 42-test batch OK; `jump_heal_test.py` -> 2 tests OK)

Waste and burn are carried from `2026-12-03-quantum-jump`, not remeasured. The reward here is the replay and the one-hour window.

## Raw material read

- Jump log, tank ledger and `list_sessions` rows of 2026-12-02 and 2026-12-03; the transcripts of the new CEO and `cto-pc4b` (read through `list_events`); homelab `dev` git log.
- Raw finding: after a detach the listing row for the CEO carries no `startedBy` and no `nestedUnder`, and the LAB that asks is absent from its own listing, so a LAB-listed heuristic cannot be the check. `--lab <id>` makes it exact.
- Raw finding: at 05:11 UTC, 21 min after the jump, the new CEO was idle since 04:55 and `dev` had no commit after 01:46 UTC.

## Experiments

- Rehoming by message: a message to report to the new CEO reached `cto-pc4b` and was acknowledged in its next turn; a peer message did not lift the owner's interrupt (it stayed paused). Observed on the raw transcript, one CTO. Recommendation: rehome by one message to the new CEO's id; authority to resume stays with the owner.
- `--ordered` and the owner-ask wait: the 2026-12-03 stall waited 161 min on a question; `--ordered` jumped on the same listing (scenario pair). How long to wait on the owner without an order is a policy choice left to the owner; one case cannot settle it.
- Idle minutes threshold: not settled; the ledger holds one stall. Left at 10.

## Campus alignment (read-only)

- `homelab-infra` `guardrail.toml` keys are present (`base = "dev"`, `[loop] swe = 3`, `[budget]` careful 88); `dev` clean, `AGENTS.md` carries the bigbang index block.
- Drift found: `drive/docs/agents/ora.md` is a committed copy (`2aaaa235`) 29 diff lines behind the LAB's `ora.md` (no progress-only scope, no word list). Not edited: the campus merge gate is the CEO's; the fact and the REF-12 repair were sent to the new CEO as one coaching message.
- Not run: `bigbang` gates on the campus (they can write), and the campus test command (`test = ""` is empty in the guardrail).

## Why provisional

- The success window is open: `--verify` read `waiting: 37 min of 60 left` at 05:11 UTC; it closes 05:49 UTC. Kept only with a commit on `dev`.
- The scenarios replay the decision, not the app: `start_session`, the gate and the sidebar were exercised live once, not in a fixture.
- Cold rerun: record a jump, start the CEO from the LAB, run `jump.py --verify` at the hour.
