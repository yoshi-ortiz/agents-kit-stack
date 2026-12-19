# Cooking record: the quantum jump cure reads any agent's transcript, 2026-12-03

Baseline: `jump.py` as of `2026-12-03-quantum-jump`: a verdict on the session listing only; frustration, sabotage and patronizing were read by the owner's eye and by the owner's own complaint ("the execs are still on dementia", "wtf, an old ceo woke up")
Change: `skills/fix/scripts/watch.py` (claude-code and codex adapters, five findings, summary), `jump.py --agent --transcript`, `watch_replay.py` and `rail/evals/cooking/fixtures/quantum-jump-replay.json`, nineteen `test_REF_23_*` in `watch_test.py` (in the guardrail test command), the `babysitter.md` watch paragraph, the `context/quantum-jump.md` spec (R15)
Waste: 43.7 -> 43.7
Goliath burn: inf -> inf
Breach: none
Verdict: inconclusive
Needs: unverified/needs-rerun — fresh CEO transcript read by hand before running `watch_replay.py`, plus dementia/pushback/sabotage positives (was provisional, expired 2026-12-06)

Waste and burn are carried from `2026-12-03-quantum-jump`, not remeasured: the watch is read-only and adds no tokens to a shot, and no episode has run it as the LAB's check. The honest reward here is the replay below.

## Replay (`python3 skills/fix/scripts/watch_replay.py rail/evals/cooking/fixtures/quantum-jump-replay.json`)

- Result: `kept: 6 positive(s), 2 negative(s), 0 missing; owed: 5`. Every positive is an owner line read by hand (six sessions, seven turns); both negatives are read-by-hand sessions with no finding.
- First corpus pass, 187 saved sessions (120 Codex, 67 claude-code): 96 findings, almost all false. Six observation-method defects found and fixed: all-caps headings read as shouting, Codex approval-review prompts and dumped transcripts read as the owner, `SHA-256` and `GPT-5` read as goals, an interruption reported as a repeated request, long pastes read for markers, and one closing ask read as sabotage (now three).
- After the fixes, the same corpus: 5 Codex and 104 claude-code frustration findings (the non-interruption owner lines printed on the pass, about twenty, were read and are real; the rest, mostly interruptions, are unread), 10 sabotage (four tails read: each a real closing ask), 7 patronizing (not read), 0 dementia, 0 pushback.
- Recall gap, kept visible: the 2026-11-30 Codex session turn 5 ("why isn't the ceo reporting in spanish?") is a complaint with no marker word and is still missed (`known_miss`).

## Why provisional

- The markers `again`, `don't think you` and `didn't ... anything` were added after reading the positives that needed them, so those positives prove the marker exists, not that it generalizes. The honest test is a fresh transcript read before the run.
- The positives are all frustration. No dementia, pushback or sabotage positive exists on this machine: the `mac-toys` CONF-1 drift (`b4ea814e`), the 2026-12-02 homelab stall and the question sessions `99054e5b` and `573a2921` are not saved here (owed in the fixture).
- Sabotage reads that closing asks were made, not that the questions were decided. Patronizing is unread.
- Rerun cold: a fresh CEO session read by hand, then `watch_replay.py`, then add its turn to the fixture as a positive or negative before any change to `watch.py`.
