# Coverage: every behavior and the observable audit that reads it

Status: measured 2026-12-07, prototype. The table is `context/coverage.csv`, read by
`python3 skills/fix/scripts/coverage.py table`. Words are the [glossary](../GLOSSARY.md)'s; the spec is the
[prompts ontology](prompts-ontology.md) and [observable audits](observable-audits.md).

An observable is an `audit` line, a transcript `finding` or a token `metric`. A row with none of them is `none`, and a
row whose `path::symbol` evidence is not defined in the code is reset to `none`.

## Coverage

| Source | Rows | Observed | None |
| --- | --- | --- | --- |
| Glossary terms | 70 | 33 | 37 |
| Roles | 5 | 3 | 2 |
| Rules (babysitter table and the seven sabotage patterns) | 20 | 12 | 8 |
| Behavioral model bullets | 9 | 6 | 3 |
| Gate fences (`python` under `skills/`) | 17 | 1 | 16 |

Eight observer terms are `none`: Incident, Hallucination, Root cause, Burn, Obsolete context, Transcript, Observable
audit, Prose gate. The command exits 1 on them (LOGIC-1). Each is the target of an unbuilt LOGIC or AUDIT ticket.

## Build order

Ranked by pushbacks times burn on saved Claude Code transcripts, `none` rows only. Each pushback is a labeled
frustration event: `python3 skills/fix/scripts/coverage.py rank <transcripts>`. Labels are
[rail/evals/coverage/labels.csv](../rail/evals/coverage/labels.csv). Burn is input, cache and output tokens from the
first stating of the ask to the owner's restatement.

| # | Row | Homelab (campus 1) | Keynote (campus 2) | LAB sessions |
| --- | --- | --- | --- | --- |
| 1 | lap gate fence, `babysitter.md#1` (lost goal) | 6 × 5.6M = 33.4M | 12 × 5.0M = 59.6M | 7 × 2.8M = 19.5M |
| 2 | rule 8 Pareto walks | 4 × 3.0M = 11.9M | 3 × 2.5M = 7.5M | 3 × 1.3M = 4.0M |
| 3 | sabotage: stopping while a ticket is open | 3 × 0.7M = 2.2M | 0 | 1 × 4.1M = 4.1M |
| 4 | term Hallucination | 3 × 1.3M = 4.0M | 0 | 0 |
| 5 | term Persona, rule 3 One frontier | 0 | 0 | 0.8M, 0 |

Rows 1 to 3 hold the same order on all three sets, except row 4 (Hallucination), which ranks above row 3 only on
homelab. Covered rows still drew 6 events (50.4M tokens) at homelab and 10 events (44.7M) in the LAB sessions:
`Chain` (nesting), `Receipt`, `Models`, `Tank`, `Ask once`, `Japanese care`. Their detectors fire after the fact.

## What the measurement showed

- **Word match cannot attribute.** Matching an event's words to a row's words agrees with the hand labels on 4 of 61
  events. The root-cause walk needs a property of the agent's move, so the ranking reads labels until a detector
  exists for the class.
- **Interrupts are not asks.** `watch.py` counts `[Request interrupted by user]` as frustration. They are 51 of 90
  homelab events and 933M of the 1.06B tokens. The ranking sets them aside.
- **Shell output is not the owner.** A `!` command's `<bash-input>` and `<bash-stdout>` turns were read as owner
  turns until filtered.
- **Forked sessions replay their parent.** One restated ask appeared in two session files with identical burn. Events
  are counted once by quote and burn.
- **An environment defect hides in the signal.** 14 homelab events (25.1M tokens) are the owner's PC fan, microphone
  and hard reboots, not the agent's behavior. They are set aside and reported, never prompted around.

## Experiment 1: the lap gate's lost-goal audit

Reverted. The record is [the cooking record](../rail/evals/cooking/2026-12-07-lapgate-audit.md); the hypothesis, written
before the run, is [lapgate-hypothesis](../rail/evals/coverage/lapgate-hypothesis.md).

| Replay | Lost-goal events | Caught, avoided burn | Clean sessions with a finding |
| --- | --- | --- | --- |
| Baseline, ticket ids (`watch.py` dementia), all three sets | 6, 12, 8 | 0 | 0 |
| Audit k=8 w=6, homelab | 6 | 3, 15.4M | 80 findings over 114 sessions |
| Audit k=8 w=6, keynote | 12 | 5, 20.3M | 7 findings over 13 sessions |
| Audit k=8 w=6, LAB sessions | 8 | 0 | 29 findings over 36 sessions |
| Audit k=48 w=12, keynote and LAB sessions | 12, 8 | 0 | 2 and 6 findings |

No pair of K in 4 to 48, W in 3 to 32 and minimum anchors 4 or 8 gave zero findings on the 114 homelab clean sessions
and caught an event. The second campus agrees: the audit breaches there too. The baseline catching nothing is the
measured gap (no lost-goal turn names a ticket id); the audit's candidate fix is not it.

## Recommendations from what was observed

Product and preference choices stay with the owner.

1. Build the lost-goal observable from the agent's move, not the owner's words. The measured gap is real (59.6M tokens
   at keynote). The next prototype is an end-of-run check: the agent's final report of a run names none of the ask's
   outcomes. It needs the same labeled replay and the same zero-finding clean bar.
2. Count interrupts as their own class in `watch.py`; two thirds of its frustration findings are Esc presses.
3. Keep hand labels as the ground truth for LOGIC-6 until the walk has detectors; they are 61 events.
4. Replay on clean sessions is the check that killed this change in one run. Keep it in LOGIC-6 and AUDIT-4.
