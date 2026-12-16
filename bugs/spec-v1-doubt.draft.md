# Doubt review of spec/v1.draft.md (draft)

2026-12-16. One cycle, one fresh reviewer on the same model family. Verdict: **not solid for implementation**.

## Confirmed against the code

| # | Defect | Evidence |
| --- | --- | --- |
| 1 | The spec has no requirement for the runbook loop: trigger, measure, keep, campus-local | GOAL-5 is one line |
| 2 | With one campus no method change can be kept: 10 events and a second campus are required | `cooking.MIN_N`; 1 `kept` in 35 records |
| 3 | GOAL-5 is not enforced: an `inconclusive` record with worse numbers passes | `cooking.judge` returns no problems |
| 4 | All 43 ticket files are empty, so burndown has nothing to count | `releases/TODO/` |
| 5 | Tank, receipt and brief gates are not in this repo's settings | only in user settings |
| 6 | `[spec_rows]` reads numbered rows only, so it would check none of `GOAL-1` style rows | `determdinistic.py` `spec_gate` |
| 7 | `coverage.py` names `root.py`, which does not exist | `coverage.py` `GATES` |
| 8 | GOAL-1 names `pits.py`, which never reads a receipt | no `receipt` in the file |

## Reported, not yet verified

- BEH-1, CMD-1, CMD-3 and GUARD-1 say `enforced` but have ways through.
- The release criteria let v1.0a ship with every `proposed` row unbuilt.
- "The projection" in criterion 5 is defined nowhere.
- The owner's words that override the spec (`R<n>`) exist only in `chaos/`.
- CMD-4 (the LAB does not write in a campus) conflicts with "take the CEO role when assigned delivery".

## Proposed loop to add, before other work

1. Coach one campus on one Goliath.
2. A facepalm or a stall is the only trigger for a runbook change.
3. Write a test from the real transcript, then the smallest gate or runbook line.
4. Mark it `provisional` with an expiry. Keep it when the mistake does not return on that campus within the window. A second campus is needed only to claim it works elsewhere.
5. Campus facts stay in the campus. Only the rule comes home.
