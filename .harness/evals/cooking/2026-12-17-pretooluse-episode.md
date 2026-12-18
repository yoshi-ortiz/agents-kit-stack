# Cooking record: the first PreToolUse episode, railgate session gate, 2026-12-17

Baseline: railgate.py `session` at dev, replayed by `cook.py` on 154 real PreToolUse cases (.harness/evals/cases/pretooluse.jsonl) mined from the LAB transcripts: a session tool call before an owner FACEPALM is bad (20), one he let pass is good (134).
Change: none to the gate. This record proves the episode itself. Mutation: `and not from_lab(call.get("cwd"))` made `and False` (a campus Genius start from the LAB no longer blocked).
Waste: 0 -> 0
Goliath burn: inf -> inf
Breach: gate at dev blocks 7 of 17 bad and wrongly blocks 5 good (train); the mutant blocks 2 of 17 and the same 5, so it reverts. Held-out: dev 1 of 3 bad, 1 false alarm; mutant 0 of 3.
Interval: none: a count, not a bootstrap
N: 20 bad cases (17 train, 3 held-out) in 154
Minimum effect: 1 more bad call blocked
Held-out: none: 41 of the 154 hash to held-out, only 3 are bad, so no campus-level agreement can be claimed
Settings tried: 1
Clean findings: 129 of 134 good cases passed (rule of three on the 5 false alarms: unproven, they may be real wrong-role calls the owner did not mention)
Verdict: inconclusive
Needs: more bad held-out cases (3 of 20 is too few; 10 held-out bad needs about 33 bad in all) and a second gate's cases (babysitgate.py) before any real gate change can be kept; the mutation did revert, so the episode measures.
