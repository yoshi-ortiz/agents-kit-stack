# Cooking record (reverted): a chain turns Remote Control off before it starts sessions, 2026-12-02

Baseline: homelab-infra PC-7/PC-3 shot of 2026-12-02 (ceo-demo3 -> cto-pc7-pc3): Remote Control is on by default, shots.md only said to keep it off, nothing did; the CTO's `start_session` was refused ("user is working over Remote Control") and both goldfish ran as hidden `Agent` subagents, nested rows 0
Change: `shots.md` Remote access (each role calls `set_remote_control` on itself, off, before `start_session`) and the CEO stays on its campus; pits RAILS-36 fails a start refused for Remote Control; contract "Remote Control off while a chain starts sessions"; `test_RAILS_36`
Waste: 43.7 -> 43.7
Goliath burn: inf -> inf
Breach: none
Verdict: reverted

## Why reverted

- The rule needed `set_remote_control`, which the app allows only on the owner's ask: ceo-demo3 refused it, so the rule was unsatisfiable and its RAILS-36 FAIL could never clear. Remote Control is the owner's state; the replacement keeps the subagent fallback and the ledger, and leaves the default to the owner.
