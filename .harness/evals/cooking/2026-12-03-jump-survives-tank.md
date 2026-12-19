# Cooking record: the careful tank never blocks the quantum jump, 2026-12-03

Baseline: 2026-12-03 04:22 UTC, homelab-infra: ceo-demo4 stalled (needs_input, 161 min quiet, PC-4 on) and the owner ordered the quantum jump; `jump.py` said `wait` (a session asks the owner, then the week at 90%) and the tank gate refused `start_session`, so the cure that is the whole premise never ran and the owner repeated the order four times
Change: `jump.py` goes past the careful line with a one-replacement-CEO note, `--ordered` skips the owner-ask wait and the idle minutes, `jump.allow_start` passes the jump's own `start_session` once; `context/quantum-jump.md`, `shots.md` jump paragraph, contract "The jump survives the tank", `test_REF_27_*`
Waste: 43.7 -> 43.7
Goliath burn: inf -> inf
Breach: none
Verdict: provisional
Expires: 2026-12-25
Verified: 2026-12-18 (kept provisional: missing RESULT stats / Interval / Held-out; `watch_test.py -k REF_27` green in 42-test batch OK; `jump_heal_test.py` -> 2 tests OK)

Waste and burn are carried from `2026-12-03-quantum-jump`, not remeasured. The honest reward is the jump actually starting a CEO that commits to base within the hour.

## Replay

- `jump.py --ordered` on the 2026-12-03 listing (ceo-demo4 asking, week 90): `jump`, with the breach line for the CEO nested under the LAB, and the careful note.
- The live gate still refuses the jump's `start_session`: `allow_start` is wired only when the owner edits `tankgate.gate`. Until then the jump runs only by hand.

## Why provisional

- No fresh CEO has started through the new path; the first one is the proof, and its first commit to base within an hour is the keep.
- Cold rerun: record the jump with `--record --ordered`, start the CEO from the printed line, from the LAB session and never detached, then read its first hour.
