# Cooking record: the runbook editor reloads itself and can start a local bot, 2026-12-07
Interval: none: context window and tank were not measured, only page latency (479 ms -> 2 ms over 7 requests)
N: 0
Minimum effect: none
Held-out: none: the editor is LAB code and runs on this repository only
Settings tried: 1
Clean findings: not applicable
Verdict: inconclusive
Needs: 10 local-bot runs with the usage fields of the bot session before and after, on the same pending edits

Baseline: `GET /` on `runbooks.py --serve`, 7 requests on this repository: median 479 ms, every request recompiled the 982 KB page. Reloading after a change was manual and the bot button failed with "The bot is not set up" because `.bigbang/bot.json` did not exist.
Change: `runbooks.py` fingerprints its sources by stat and compiles only when they or the page changed, serves `/version`, and starts a local command from `{"local": {"cmd": [...]}}` in `.bigbang/bot.json` when no webhook is set. `runbooks_app.js` polls `/version` every 2 seconds and reloads when nothing is unsaved. Tests `skills/suite/determdinistic/runbooks_live_test.py` (LIVE-1 to LIVE-8), red first.
Waste: 0 -> 0
Goliath burn: inf -> inf
Breach: none

## What was measured

- Latency: `GET /` median 479 ms -> 2 ms on unchanged sources, one 501 ms compile per change. `/version` is stat-only.
- Tests: 101 runbook tests green, including the editor-script syntax check that caught a name clash in my first draft.
- Context window and tank: not improved, and I do not claim it. The bot still reads the runbooks it edits: the 12 file-and-line tasks pending today touch 6 files of 17,012 bytes, and the task text is 2,789 bytes. An excerpt in the payload would not save a read, because the agent must read a file to edit it.
- Not run: the local bot against a real agent. The tests use a stub command. No `.bigbang/bot.json` was created; that file is the owner's one yes.
