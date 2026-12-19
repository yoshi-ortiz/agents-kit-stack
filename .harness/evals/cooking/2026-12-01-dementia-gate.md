# Cooking record: dementia gated, not tolerated, 2026-12-01

Baseline: `mac-toys` CEO eval `b4ea814e` (CONF-1 shot, no roadmap ids), replayed through the committed `drift_gate.py`: never denied; 64 calls, 9.98M pits input, derail 93%, CONF-1 not delivered
Change: `drift_gate.py` gates a campus with no roadmap on the ids the first prompt named, ignores questions, loads `pits` by path; babysitter Lap gate and Dementia carry the gate; contract "Dementia is gated"; `drift_gate_test.py` joins the guardrail test command
Waste: 15 -> 36
Goliath burn: inf -> inf
Breach: none
Verdict: provisional
Expires: 2026-12-25
Verified: 2026-12-18 (kept provisional: missing RESULT stats / Interval / Held-out; `python3 skills/fix/scripts/drift_gate_test.py` -> 10 tests OK)

## Replay (`scratchpad/replay.py`: each assistant step of the saved transcript through `evaluate`)

- Before: allow at every step (`ok: drift-gate: derail n/a`), because `mac-toys` has no `ROADMAP.md` or `guardrail.toml` and the gate failed open.
- After: first deny at step 52 of 209 rows; the session had spent 97.9k of 446.3k agy input (78% saved). Cut at that step `pits` reads 12 calls, 815k input against 9.98M.
- False positives: the LAB session `99054e5b` (`/pstack-how ...`, a question) and `573a2921` (audio EQ question) are never denied; the committed gate denied `99054e5b` at its second step.
- Suite: the guardrail test command, 203 tests OK.

## Why provisional

- Waste is the startup share of input, which rises when a shot is cut short (the same artifact as `2026-12-01-agy-shots.md`); the honest reward is a delivery, and none is measured yet.
- The replay is one fixture. Rerun cold: install the hook on `mac-toys` (`bigbang`, the campus's own merge gate), run `CONF-1` fresh, and compare the delivery and the tank to this baseline.
- The tank half of the drain is still owed: the gate refuses drift, not a 5-hour window at 88%.
