# Cooking record: Antigravity Desktop A2A rules and copied core/catalog skills, 2026-12-18

Baseline: sessions `47d40f4c`, `53fd6e55`, `3937d467`, `63b6bbdb`, `9ce90d5e` (6 explicit facepalms, repeated `Permission denied` on `~/.agents/skills/` symlinks and cross-project `send_message` pushback).
Change: `skills/suite/fat/shots.md` (`## On Antigravity (agy)`), `skills/kit/SKILL.md` (rule 2), `vendors/google/antigravity.desktop.md`, `.agents/hooks.json`, and `skills/kit/packages.py` (`dev_sync`/`canary`/`portable`/`agent_coverage` copy real dirs for AGY and reject symlinks).
Waste: 0 -> 0
Goliath burn: inf -> inf
Breach: none
Verdict: provisional
Expires: 2026-12-25
Interval: none: provisional pending cold episode
N: 5
Minimum effect: 1
Settings tried: 1
Held-out: none: cold multi-campus episode pending
Clean findings: 0 of 5 sessions (rule of three: at most 60%)
Needs: cold Antigravity Desktop multi-campus shot verifying zero symlink Permission denied errors and zero cross-project pushback/duplicate-session facepalms.

## Why provisional

- Unit tests (`packages_test.py` 26/26, `babysitgate_test.py` + `askgate_test.py` + `grantgate_test.py` + `prosegate_test.py` 49/49) and live `read_file` on copied `~/.gemini/config/skills/` core + catalog skills prove the symlink and hook fixes locally, but no full cold CEO -> CTO -> goldfish campus episode has replayed yet.
- Covers `skills/suite/fat/shots.md` (`## On Antigravity (agy)`) cross-project and left-sidebar alignment.
- Experience-first update: superseded after transcript audit of all 47 `send_message` calls (`39/39` same-project ok, `0/8` cross-project ok). Removed contradictory auto-spawn rule from `antigravity.desktop.md` and `shots.md`; `agy_wait.py dispatch` now enforces reuse-before-spawn (refuses when project has open threads unless `--new`).
