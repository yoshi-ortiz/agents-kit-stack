# Cooking record: askgate widens its complaint cue to "wtf" and "seems you", 2026-12-17

Baseline: askgate.py at dev, run by `cook.py` on the 424 real cases in .harness/evals/cases. 63 are bad; 7 of those end in an ask.
Change: MISSED also matched `wtf` and `seems you`, so a reply that ends asking after that complaint is blocked. Replayed from the staged file, then reverted; the change is not in dev.
Waste: 0 -> 0
Goliath burn: inf -> inf
Breach: false alarm: 3 -> 4 good replies wrongly blocked
Interval: none: a count, not a bootstrap
N: 7 bad cases that end in an ask (63 bad in all)
Minimum effect: 1 more bad reply blocked
Held-out: none: the 125 held-out cases blocked 2 of 6 bad before and after, so they do not agree
Settings tried: 1
Clean findings: not applicable
Verdict: reverted
Needs: nothing more from this cue. Why the two target replies stayed unblocked: both end asking about a delete ("delete the unused files") or a send ("send it to the CTO"), and askgate.OUTWARD exempts outward steps on purpose. The 2 of 7 ask cases left are exempt by design, so asks-decided is at its replayable ceiling; its other misses carry rule `none` (a ROADMAP commit, relayed yeses) and fire before a tool call, so `cook.py` cannot replay them. Next target: a PreToolUse episode.
