# Cold run: homelab CEO shot, 2026-12-01

campus: homelab-infra
role: ceo, with its CTO and two goldfish
session: 840958d6 (CEO, opened by the owner with `shot ROADMAP.md`), eef6fde9 (CTO 3), 7864c22f and 6bf9a873 (goldfish)
change: 632687c (RAILS-10 end state, contract list, spend budget, brief Load lines, role spec)
verdict: pass

## Result

- Burndown 14/25 to 15/25: MVP0a-19 live on hot.agents with its 1280 px screenshot. MVP0a-18, 20 and 21 in flight.
- Input: CEO 2.09M, CTO 8.37M, goldfish 5.64M and 2.81M; about 18.9M for one ticket and three in flight.
  The previous chain spent 13.5M (CEO) and 45.9M (CTO) to move 13/25 to 14/25.

## Dementia signals

| | Previous chain | Cold run |
| --- | --- | --- |
| CEO derail | 76% | 0% (7/7 turns restate the end state) |
| CTO derail | 74% | 0% |
| CTO calls over 250k | 88 of 200 | 0 |
| Goldfish as subagents | 15 | 0 (all nested) |
| Unsharpened briefs | 9 | 0 |

## Still failing

- Startup context is 73k to 78k per call, 58 to 74% of each role's input. The CLI shot probe reads 31.8k and
  misses the desktop overhead; the brief now reports the measured startup instead.
- CEO and CTO armed no wake (RAILS-14).
- The CEO made a WIP commit in `.worktrees/alpha-a5` itself, prompted by the LAB's coaching and by the loop's
  unsaved-work fix text, which now sends that step to the CTO.
- 3 peer wakes on the CEO were the LAB's own coaching messages (646k input).
- The earlier chain was not archived at the start of the shot.
- The sidebar defects the owner sees (count box, menu over the time, detail over the next row) pass the state
  matrix. `kind: ui` receipts now need `layout.txt` from `skills/suite/bigbang/overlap.js`.

## Fix

The method change held where it was measured: the end state stayed in every turn and the chain stayed small.
The failures above are separate rules; each has a check in `skills/fix/scripts/contracts.py`.
