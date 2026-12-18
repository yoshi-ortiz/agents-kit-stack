# Plan (outline, nothing built): fix the 7 root causes

Base a4e4e81. Every step: red test first, then audit (log only), warn, enforce after 10 clean sessions (owner promotes). Each gate maps its rows in the coverage csv with `path::symbol` evidence. Target: `coverage.py table` none < 84 (now 84). Cost = files touched, ~tokens of goldfish work.

| Order | Cause | Smallest change | File | Red test first | Rows closed | Cost |
|---|---|---|---|---|---|---|
| 1 | 5 two goals | One `Goliath:` line + date in the handoff; `docs/resume.md` links it, never restates; audit Stop gate compares it to the first reply | `.harness/handoff.md`, `docs/resume.md`, new `handoffgate.py` | replay a saved session whose first reply names another goal: must log `mismatch` | `model:Lap gate` (shares with 4) | 3 files, ~15k |
| 2 | 6 environment | SessionStart prints `CLI/Desktop · frozen peers · branch · base · gates n/18`; audit-log a send to a frozen id | `hookcheck.py`, `frozen.py` | session in a checkout with 0 gates must print the line and `warn` | `model:Briefs & tank` | 2 files, ~10k |
| 3 | 1 Lap gate | `lapgate.py` already exists (replay only); register it as a Stop hook in audit and add its row evidence | `coverage` csv, `.claude/settings.json` | `lapgate_test.py` case: lost goal -> `fail` | `model:Lap gate`, `Lookup` | 2 files, ~8k |
| 4 | 4 empty ledger | Lap close appends `{what,rule,ts}` to `.harness/facepalms/<session>.jsonl`; audit gate logs a session with commits and no line; seed with the owner's 3 quotes | `skills/fix/facepalms.md` hook, `facepalm.py` | `replay.py` must print total > 0 on the seed | `term:Facepalm`, `Incident`, `Derail` | 2 files, ~10k |
| 5 | 2 unobserved rules | Observers for rules 1, 2, 3, 8: reply cites capture, index query, frontier check, or a receipt per walk; log only | new `ruleobs.py`, csv | one failing replay per rule | `rule:1-Grounded`, `2-Reuse`, `3-One-frontier`, `8-Pareto-walks` | 2 files, ~25k |
| 6 | 3 form not content | **Extra row (below)** plus map the 31 fences to their gates | `prosegate.py`, csv | long reply with no artifact must log `prose-no-artifact` | up to 31 `fence:*` | 2 files, ~20k |
| 7 | 7 never promoted | `clean_sessions` counter in each gate log; `coverage.py gates` prints it | `coverage.py`, gate logs | log with 9 clean prints 9, not `enforce` | none (process) | 2 files, ~8k |

Extra row, babysitting rule "no fake productivity": any elephant (CEO/CTO) reply must name the Goliath row it moved or the file it changed (path, commit hash or test result); else it is the Performative 5S antipattern (`knowledge/quality/antipatterns/performative-5s.okf.md`). Extends `prosegate.py` (its `verdict` already flags long prose; add: reply over N words with no path, hash or `row:` id -> `prose-no-artifact`, audit first) and uses `preachgate.py`'s `scan` to confirm the named row's observable is not `none`. Red test: a 200-word reply with no artifact must be flagged; a 200-word reply citing `4000115` or `model:Lap gate` must pass.

Build order: 1 and 2 first (goal and environment: nothing else is trustworthy without them), then 3, 4, 5, 6, 7. Steps 3, 4, 5 touch different files and can run in parallel after 1 and 2.

## Not checked
- Token costs are estimates, not measured; no gate was run.
- Whether `lapgate.py` is registered anywhere (it is not in `.claude/settings.json` here).
- `facepalm.py` internals and `.harness/handoff.md` writers were not read.
- Row counts closed per step are expected, not run.
