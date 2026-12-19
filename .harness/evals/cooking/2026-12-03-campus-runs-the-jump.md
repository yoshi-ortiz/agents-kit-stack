# Cooking record: the campus runs its own jump and gates its tree, 2026-12-03

Baseline: 2026-12-03 04:22-05:20 UTC, homelab-infra: the LAB decided and ran the jump, started the CEO nested under itself then detached it, the new CEO reported twice to the out-of-context LAB, and nothing refused a detach, a message to the LAB or a misplaced start; the owner repeated the order five times
Change: `jump.py --self` (the calling CTO is never the stall), nesting breach read after a logged jump, `tree_breaches`, `bubbling`, `--tree` snapshot; `railgate.py session` (detach, message-to-LAB and misplaced-shot gate); `shots.md`, `babysitter.md`, glossary and spec say the campus CTO runs it; contracts "Bubbling and placement", "Nesting is the hierarchy"; `test_REF_33_*`
Waste: 43.7 -> 43.7
Goliath burn: inf -> inf
Breach: none
Verdict: provisional
Expires: 2026-12-25
Verified: 2026-12-18 (kept provisional: missing RESULT stats / Interval / Held-out; `coverage.py gates` shows `genius-under-architect` registered; `watch_test.py -k REF_33` green in 42-test batch OK; `jump_heal_test.py` -> 2 tests OK)

Waste and burn are carried from `2026-12-03-quantum-jump`, not remeasured.

## Replay

- The raw scenarios still replay (`jump_replay.py`), including the detached CEO started after the jump.
- Not run: the campus CTO calling `jump.py --self` from its own session; the session gate installed as a hook; a jump on an event with no owner prompt.

## Why provisional

- The gate reads a snapshot written by `jump.py --tree`; no hook is installed and the snapshot is as fresh as the last event.
- Cold rerun: install the gate, let a campus CTO run `jump.py --self` on a stalled chain, start the CEO from that CTO, and read `--verify` at the hour.
