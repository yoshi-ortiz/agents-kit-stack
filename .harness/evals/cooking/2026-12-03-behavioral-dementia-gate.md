# Cooking record: aligned Dementia Gate, automatic pushback logging, and versioning gate, 2026-12-03

Baseline: `lab-v2` `f857592` (`watch.py` manual-only without quote-stripping, `tankgate.py` at `80,88` with truncating writes, `.claude/rules/` absent, rogue branches ungated)
Change: `dementia_gate.py`, `versiongate.py`, `context/dementia-gate.md`, `context/learnings.md`, `.claude/rules/{babysitter,learnings}.md`, single-pass `pits.py` pushback logging (`O_APPEND`), `tankgate.py` `85/89/95` atomic writes, `railgate.py brief` patronizing + `board:`/`summon:` gate, `SPEC.md` V2
Waste: 43.7 -> 43.7
Goliath burn: inf -> inf
Breach: none
Verdict: provisional
Expires: 2026-12-25
Verified: 2026-12-18 (kept provisional: missing RESULT stats / Interval / Held-out; `dementia_gate.py` -> `ok: dementia-gate (claude-code) · tanks 79/89/95 · report 15m`; `watch_test.py -k REF_34..REF_37` green in 42-test batch OK)

## Proof

- `python3 determdinistic.py`: `ok: index`, `ok: hygiene`, `ok: prompts`.
- `dementia_gate.py` passes across `claude-code`, `codex`, and `antigravity`, and flags the live `~/.claude/settings.json` foreign `autoMode` block.
- Unit and blast-radius suite (`test_REF_34_*`, `test_REF_35_*`, `test_REF_36_*`, `test_REF_37_*`): green, proving idempotent `pits.py` pushback logging, cross-session breach escalation, 3-thread lock-free `tankgate.py` reads/writes, and `versiongate.py` slop rejection.
- Provisional until a cold campus session runs under `dev.behavioral` on `main`.
