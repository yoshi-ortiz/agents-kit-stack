# Cooking record: a chain turns Remote Control off before it starts sessions, 2026-12-02

Baseline: homelab-infra PC-7/PC-3 shot of 2026-12-02 (ceo-demo3 -> cto-pc7-pc3): Remote Control is on by default, shots.md only said to keep it off, nothing did; the CTO's `start_session` was refused ("user is working over Remote Control") and both goldfish ran as hidden `Agent` subagents, nested rows 0
Change: `shots.md` Remote access (each role calls `set_remote_control` on itself, off, before `start_session`) and the CEO stays on its campus; pits RAILS-36 fails a start refused for Remote Control; contract "Remote Control off while a chain starts sessions"; `test_RAILS_36`
Waste: 43.7 -> 43.7
Goliath burn: inf -> inf
Breach: none
Verdict: provisional
Expires: 2026-12-04

## Why provisional

- No shot has run with the rule yet; the reward is nested goldfish rows, 0 -> 2, on the next shot of the same shape.
- The rule still rests on the role obeying it; the mechanical part is the pits FAIL after the fact. Owner choice open: the app's Remote Control default (off for chain sessions) would remove the class.
- Revert if a chain turns it off and goldfish still run as subagents.
