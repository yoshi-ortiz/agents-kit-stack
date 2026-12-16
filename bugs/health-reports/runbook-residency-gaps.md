# Runbook residency gaps

Reference. Read on 2026-12-15 at HEAD 816f9da plus uncommitted edits. Scope: the four loop runbooks in `skills/suite/`: [project.md](../../skills/suite/project.md), [implement.md](../../skills/suite/implement.md), [ship-and-land.md](../../skills/suite/ship-and-land.md), [observe.md](../../skills/suite/observe.md). The contract they must sit under is [residency-characters.md](../../context/residency-characters.md) and the decisions in [spec-reconciled.md](../../context/spec-reconciled.md). Status of every rule below is "proposed" unless the spec says "enforced".

## Method

I read each runbook in full and compared it with the contract. A gap is a rule the contract states that the runbook contradicts, or a step where the contract names a role or check and the runbook names none. I did not run a runbook. I did not check the step skills (`sketch`, `build`, `ship`, `check`), which the runbooks say stay the core.

## Gaps by runbook

### project.md

| Line | Runbook says | Contract says | Gap |
| --- | --- | --- | --- |
| `ask("which Goliath ...")  # the CEO asks once` | The CEO asks. | Only the CEO asks, with a `board:` or `summon:` prefix. With no promoted CEO, the Architect asks through the LAB director. | No fallback for a campus with no CEO, and no prefix. |
| `hand_to("implement")` | The frontier goes in a handoff. | A decided step is done fully, with no re-asking. | No rule that the handoff records decisions already made, so the next role can re-ask them. |
| Whole file | No role named for the step. | Line of command: Super Human, LAB director, Manager and Architect, Specialist. | The runbook does not say who runs it on the LAB and who runs it on a campus. |

### implement.md

| Line | Runbook says | Contract says | Gap |
| --- | --- | --- | --- |
| `One goldfish, one ticket, one worktree` | A goldfish takes the ticket. | A goldfish is a sidebar-nested session, titled `Genius: <ticket>`, with model and effort named. Never a hidden Agent subagent. Enforced by the nesting rail. | The runbook does not state the title, model, effort or nesting. |
| `red(ticket); green(ticket); receipt(ticket)` | Red, green, receipt. | Improvised code is a `.draft.` file until a blind Genius review passes. Enforced by `draft_review.py`. | No step dispatches the blind reviewer. |
| Whole file | No spec check. | Implementation is blocked while the spec is not stable. | No `spec_stable` step before `bigbang().next`. |
| `park(ticket)  # one command for the owner` | The owner runs a command. | The owner is not the hands. | The parking step can produce an "owner as hands" breach, which sets the lap reward to zero. |

### ship-and-land.md

| Line | Runbook says | Contract says | Gap |
| --- | --- | --- | --- |
| `push(base)` | Push after the Pareto walk. | The outward push needs the owner's typed yes (`cooking.py --main`). Nothing pushes by itself. | The runbook pushes unconditionally. This is the largest gap. |
| `reads_live(ticket)` | Live means green on base with a receipt. | A second role runs the deciding command before a delivery goes to the owner. | No second-role step. |
| Whole file | One branch at a time. | The Architect reviews, the LAB director or CEO accepts. | No acceptance grade is named. |

### observe.md

| Line | Runbook says | Contract says | Gap |
| --- | --- | --- | --- |
| `reward = (goliath_burn, -waste)` | Score the lap. | Burndown is flat when tokens rise and the live count does not. Flat is waste ([GLOSSARY.md](../../GLOSSARY.md)). | The runbook does not name the flat window, so a lap of flat spend with no breach can still score well on burn. |
| `hand_to("fix")` | Fix repairs a zero reward. | Any role may stop the line (Andon) on data loss, a security hole or a broken gate, as a fact plus a fix. | Andon has no entry point in the loop. |
| Whole file | No closing line. | Every final reply ends with a Spanish `TLDR:` of at most 25 words. | No runbook mentions the `TLDR:` line. |

## Gaps in all four

- None links [tone.md](../../skills/suite/tone.md), so the chat limit (14 lines, 1,600 characters) and the sink for long reports are not part of the loop.
- None names the decision window: risks raised once before "decided", never argued after.
- None says which half applies to the LAB and which to a campus.
- None says what the owner may be asked, or that the ask goes through the Manager.

## What each fix needs

| Fix | Files | Gate that proves it | Needs |
| --- | --- | --- | --- |
| Add a role line and the ask route to each runbook | the four runbooks | `determdinistic.py` (prompts, hygiene) | Owner yes and a cooking record. They are `skills/suite/*.md`. |
| Add the Genius session rule and the blind-review step to `implement.md` | `implement.md` | `draft_review.py` test; `goldfishgate_test.py` | Same. |
| Replace `push(base)` with "ask the owner for the typed yes" | `ship-and-land.md` | a runbook test that the text contains no bare `push(base)` | Same. |
| Add a flat-window line and an Andon entry to `observe.md` | `observe.md` | `behavioral_outcomes_test.py` (flat window) | Same. |
| Link `tone.md` and the `TLDR:` rule in all four | the four runbooks | `runbooks_live_test.py` | Same. |

## Order

1. `ship-and-land.md`, because it pushes without the owner.
2. `implement.md`, because a hidden subagent or an unreviewed draft is the likeliest failure.
3. `observe.md` and `project.md`.

One cooking record covers all four edits. Its baseline is the runbooks as they stand.

## Not checked

- Whether `runbooks_live_test.py` would fail on the proposed text.
- Whether the Codex and Antigravity hosts read the runbooks the same way.
- Any campus runbook outside `skills/suite/`.
