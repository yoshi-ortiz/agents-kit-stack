# Cooking record: the PreToolUse episode, railgate session and babysitgate, 2026-12-17

Baseline: railgate.py `session` and babysitgate.py at dev, replayed by `cook.py` on 540 + 259 real PreToolUse cases (.harness/evals/cases/pretooluse.jsonl) mined by `cook.py minepre` from all 185 project folders (692 transcripts). A session tool call before an owner FACEPALM is bad; one he let pass is good.
Change: none to either gate. This record proves the episode measures. Mutations: railgate `and not from_lab(call.get("cwd"))` made `and False`; babysitgate `MIN = 200` made `MIN = 99999`.
Waste: 0 -> 0
Goliath burn: inf -> inf
Breach: railgate dev blocks 7 of 20 bad, 5 false alarms (held-out 1 of 5, 1 false); mutant 2 of 20 (held-out 0 of 5): reverted. babysitgate dev blocks 7 of 13 bad, 159 false alarms (held-out 0 of 4, 51 false); mutant 2 of 13 and 7 false alarms: reward rises, so inconclusive.
Interval: none: a count, not a bootstrap
N: railgate 25 bad (20 train, 5 held-out) in 540; babysitgate 17 bad (13 train, 4 held-out) in 259
Minimum effect: 1 more bad call blocked
Held-out: none: 5 and 4 held-out bad cases, under the 10 needed; all FACEPALM-labelled calls in every project are already mined
Settings tried: 2
Clean findings: railgate 129 of 134 good passed at first mining; babysitgate fired on 159 of 180 good messages, which is its design (every 200+ character message without an echo request), so "owner did not complain" is not a clean label for it
Verdict: inconclusive
Needs: more owner FACEPALMs on tool calls (about 7 more held-out bad for railgate, 6 for babysitgate, so about 25 more bad calls), and a clean-good label for babysitgate (a message the owner approved, not one he left unmentioned); until then the episode proves it detects a broken rule but cannot keep a change
