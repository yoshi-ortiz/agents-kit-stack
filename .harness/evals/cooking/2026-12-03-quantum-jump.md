# Cooking record: the quantum jump is one decision the LAB takes on an event, 2026-12-03

Baseline: homelab-infra stall of 2026-12-02 22:21 UTC (ceo-demo3 and cto-pc7-pc3 idle, PC-4 to PC-6 open); the method as run: the drift gate was the only trigger, it denied legitimate work (cto-pc4 four times, two goldfish at "0/3 turns") and never produced a cure; the jump was a manual `start_session` of a cold CEO at 22:50
Change: `skills/fix/scripts/jump.py` (`none`, `wait` or `jump` from `list_sessions`, open-ticket count, the tank reading and the jump log; one jump per campus per hour); `shots.md` quantum jump paragraph; GLOSSARY `Quantum jump cure`; contract "Quantum jump on a stall"; three `JumpTests`; the drift_gate hook is out of `settings.json`
Waste: 43.7 -> 43.7
Goliath burn: inf -> inf
Breach: none
Verdict: inconclusive
Needs: unverified/needs-rerun — next real stall run through `jump.py` end-to-end with a base commit within the hour (was provisional, expired 2026-12-05)

## Replay

- Fixture: the real 22:50 listing (two sessions, last turn 22:21:34 and 22:18:16), tank week 80% and five 12%, 4 tickets open. `jump.py --now 2026-12-02T22:50:00Z` prints `jump: ... stalled 28 min with 4 ticket(s) open`, exit 1. With the week at 90% it prints `wait`, with a session in `needs_input` it prints `wait`, one minute after a recorded jump it prints `wait`.
- Manual jump, the same call: ceo-demo4 took PC-4 live (dev 268985e9) and PC-5 live (dev 5b0e3ce7) within the day.

## Why provisional

- Burn is `inf -> inf` inside this window; the reward (a stalled campus gets a commit sooner, with no owner noticing) is measured by one manual jump, not by `jump.py` itself running it.
- Rerun on the next real stall: keep if the new CEO commits to base within the hour. Revert if a jump fires on a chain that was only waiting for a goldfish's report (delivery.py flags that hop instead).
