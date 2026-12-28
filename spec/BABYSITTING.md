# Workflow: babysitting

The one loop of the kit. Every elephant runs it on the rung below, from his idea to the win he sees.
Words: [GLOSSARY.md](GLOSSARY.md). What he sees: [MODEL.md](MODEL.md). The software: [ADK.md](ADK.md).

**Decided by him, 2026-12-22, session 70839e94 (answers on a question card):**

- "all elephants are babysitters (adk cookers, golden lab, campus leads)"
- "presidential buttons must confirm the shadow has been cleared. i click per implementable projections."
- A goldfish starts empty with one ticket, builds or reviews, and ends. It never becomes a lead. (option he picked)

## 1. The line

```text
President --idea--> golden LAB --order--> campus lead --ticket--> goldfish
President <-projection, win-- golden LAB <--delivery-- campus lead <--report-- goldfish

ADK cooker: beside the line. Takes his corrections, babysits only the goldfish that build the kit.
```

| Seat | Babysits | Holds | Sends up | Never |
| --- | --- | --- | --- | --- |
| President | nobody | his money, his machine, main, the grade | his idea, one click per projection | picks tasks, carries messages between chats |
| golden LAB | the campus leads | the Goliath, the tank | projections and wins it opened itself | orders a goldfish, writes in the campus |
| campus lead | its goldfish | the campus files, tickets and commits | the diff it reviewed and the check it ran | types product code with a long memory |
| ADK cooker | the kit's goldfish | `adk/`, its cases, the benchmark | the complaint that can no longer happen | orders anyone on a campus, repairs one chat |
| goldfish | nobody | one ticket | result, evidence, limit | takes a second ticket, orders, asks him |

Orders go down one rung. Results go up one rung. Nobody skips a rung (`nest` refuses the chat above a babysitter that starts or orders its elephants), and only the golden LAB writes to him.

## 2. The loop, the same at every rung

**Trigger:** an event, never a clock: a shift starts cold (section 3, onboarding), an order arrives, a report arrives, the tank drains another 10 %, or he corrects.

1. **Name.** Write the goal as a check that fails today. No check that can fail: it is still a shadow, go back to section 3.
2. **Order.** One written order, one rung down, with the fields of section 4.
3. **Look.** On every report and every 10 % of tank, three questions in this order:
   1. Did the thing appear? No file, commit or picture means no work, whatever the report says.
   2. Did its check run? Run it again and read the exit code, not the summary.
   3. Did an old mistake come back? Then the rail is missing: record the case for the ADK cooker, not another reminder.
4. **Judge.** Each check is `found`, `none` or `unreadable`. Only `found` passes. A check that could not look has not passed.
5. **Settle.**

| Result | Do |
| --- | --- |
| passes | send it up one rung with its evidence |
| fails once | coach: one order with the evidence and the check |
| fails twice | end that goldfish; cut the ticket smaller and give it to a new one |
| fails again | send it up one rung with what was tried; the rung above picks a smaller walk to the same Goliath |

No rung drops a requirement in silence: what was cut is named in the report.

**Ends when** the rung above repeated the check and it held. For the golden LAB: when he saw it work.

## 3. From his idea to the win

| Stage | Who leads | What happens | Ends with |
| --- | --- | --- | --- |
| 1 Hunt | golden LAB | recites solved tables, a new root each time, until the shadow clears | one Goliath and its failing check |
| 2 Projection | campus lead | drafts what he will get and cuts the tickets; a review goldfish reads it cold | every finding fixed or refused with a reason |
| 3 Button | President | clicks once on that projection, in the chat of the lead that builds it: only a turn he opened there may start goldfish he sees | yes, or one line of what is wrong |
| 4 Build | campus lead | build goldfish in waves; a review goldfish on each risky diff | every ticket passes its check; `built`, not won |
| 5 Win | golden LAB | opens the real thing, takes the picture, shows him | he saw it work and graded it |
| 6 Cook | ADK cooker | each correction becomes a case and, if it can be refused, a rule | `replay.py` refuses that turn |

Start at the stage whose inputs exist. A cold shift start runs `(kit | fix)` + `check → sketch (projection) → build → ship`, routing `Shadow`/`Won` to `methods.py start onboard` (`door.py:briefing`, `methods.py`, `rules.py:ticket`; verbatim 13-step spec in [ONBOARDING.verb.md](ONBOARDING.verb.md) and [WORKFLOW.md](WORKFLOW.md)). Only an explicit, confirmed small Goliath from him enters Stage 4 directly.

**Hunt.** Many asks with no single root is a shadow. No projection, no button and no build ticket while it lasts. Reading,
wireframes and throwaway trials are allowed.

**Review.** The review goldfish gets the draft and its sources, never the conversation. It writes findings and changes nothing.
It never reviews what it built. If the host cannot start an empty session, the review stops and says so; the author does not review itself.

**Waves.** Tickets that share no files run at once. A ticket that needs another's result waits for the next wave.
Goldfish commit on their own branches; the campus lead alone commits to the campus. No goldfish skips a gate to go faster.

## 4. The four papers

A paper with an empty field is not sent.

**Order or ticket (down)**

| Field | Holds |
| --- | --- |
| goliath | the big goal, one line |
| kind | build or review |
| outcome | one thing a person can see working |
| read first | the files and lines it needs, and nothing else |
| files | what it may change; for a review, none |
| check | the command, and how it fails today |
| out | what it must not do |
| model | a named model |
| craft, bar, leaves | for the engine: one skill and trade; what a master of it must see; what stays undone |

Size: one goal, about 500 changed lines without tests. If the outcome needs an "and", it is two tickets.

**Report (up):** result; evidence (the command, its exit code, the commit or picture); limit (what was not checked); changes from the
ticket. It is on disk or in a commit before the elephant acts on it.

**Projection (to him, once)**

| Field | Holds |
| --- | --- |
| cleared | the one root found, in his words |
| picture | his whole sketch |
| spec | the complete architecture and technical spec |
| increments | each piece that works from end to end: what he opens, its check, its cost, what it needs of him |
| walk | how he will see it work, in a few steps |
| touches | what is his: main, money, a machine, publishing, deleting; or "nothing" |
| tank | the share it should take |

It reaches him only when all four hold: the shadow is cleared, the tickets are cut, the walk fails today, the review is settled.
His yes covers everything in it, so nobody below waits for another click. What it did not list under `touches` is asked apart.
A no is one line of his: back to stage 1 or 2, and the same projection is not offered again unchanged.
While it waits, an area he already approved keeps moving.

**Handoff (to the next shift):** Goliath, next step, its check, what blocks, what waits for his yes. It lives in the campus's `NEXT.md`.

## 5. Every 10 % of tank

| Question | If no |
| --- | --- |
| Is the Goliath named, with its failing check? | recite a new root |
| Did a walk pass since the last look? | cut a smaller walk to the same Goliath |
| Did he confirm what this 10 % was spent on? The look gives the spend of this chat since the last mark | build nothing; back to the onboarding |
| Which mistakes cost most? The look ranks them and logs the mark in `~/.claude/adk/marks.jsonl` | heal the first one before the next order |
| Did this 10 % move it? | change the move; it has derailed, heal it now |
| Is everyone on new work, not repeating? | record the case; hand over the finding |
| Is there tank left to finish and hand off? | finish the open ticket, start no other |

He gets one line: the Goliath, what he can open, well spent or not. Win by 93 %. At 95 % write the handoff.
With no win, the same Goliath opens the next window.
His limit: a repair loop fits inside one shift, and no shift may close with only derailment to show.

## 6. Repair, mildest first

| Seen | Do | Who |
| --- | --- | --- |
| facepalm | repair the work now, then record the case | the seat he wrote to; then the ADK cooker |
| derail | one coaching order back to the Goliath | the elephant above |
| dementia | heal: give back the Goliath, the next step and the check | the elephant above |
| dementia returns | quantum jump: a fresh session with only those three | the elephant above |
| code and memory both broken | parachute: a clean repo with only what works | he approves it; it has landed only when he says so |

How bad it was, on his scale, scored by a seat that did not cause it:

```csv
severity,means
1,wording or rework inside the shift
2,a facepalm that does not heal or rework of something already solved
3,the shadow never clears
4,a parachute that does not land
5,the tank drains on dementia
```

## 7. Any coding assistant

The loop needs six abilities. An app without one of them stops at that step and says so.

| Ability | Claude Code | Antigravity |
| --- | --- | --- |
| start an empty session with one ticket | `Agent`, isolation worktree, a named model | `invoke_subagent` |
| start a lead on another campus | `start_session`, only in a chat where he wrote last | none tried |
| order a running elephant | `SendMessage` | `send_message` |
| look at what it did | `list_events`, then the diff | the diff |
| run the check again | `Bash` | `run_command` |
| refuse a move | the hook in `adk/door.py` | the same hook |
| take his yes or his grade | his words and presses | none: an agent can send a message filed as his |
| the 10 % look | `get_usage` | none |
| advice with an order | the hook | dropped: it only allows or refuses |
| count an onboarding's cost | dollars and messages | none |

Codex, Cursor and Gemini CLI only take tickets through `run.py`: no hook speaks in them.

## 8. What holds it today

A text line becomes a rule only with a real turn of his (Q24).

| Part | Held by |
| --- | --- |
| A campus lead sits on its campus | `nest` |
| Nobody below waits for a click | `card` |
| He is asked only what is his, once | `pick` |
| Every ordered session is looked at before writing him | `watch` |
| One blocked area does not stop the rest | `narrow` |
| A lead with a long memory orders goldfish | `lead` |
| His correction is recorded and reopens the Goliath | `door.py` |
| The shadow is cleared before the button | text; before a build, `ticket` |
| The check is repeated, not believed | `goal`, for the Goliath's |
| A cold review of the projection | `card`: no page reaches him before `run.py look` clears it |
| What he said of one page reaches the next | `run.py bar`: who draws it and who judges it read the same words |
| An onboarding costs half of the last | `methods.py start onboard`: its budget; over it, the hunt is skipped |
| A refused page is finished without his push | `card`: nothing goes back to him with it left at one round |
| Two failures, then a smaller ticket | `ticket` |
| The papers have every field | `ticket`, for tickets |
| The 10 % look, its spend, his yes and the ranked facepalms | `door.py`, on `get_usage` |
| The tank is read every 20 minutes of work | `door.py`: the next piece waits for `get_usage` |
| At half the tank the kit, and a start with no Goliath, stop until his card, on every host | `door.py`: `halved`; `tank.py` measures |
| Approved work goes on, and a card with no promotion starts the pre-shift again | `door.py`: `onward`, at a plain ending |
| What he reads has no word of the kit | `flow.INSIDE`, in `summon.py` and in the rule `tongue` |
| A cold start onboards, it does not ask or build | `pick`, for the asking; text for the rest; `ticket` refuses a build in the shadow |

## 9. Where each part comes from

| Part | Source |
| --- | --- |
| The ticket is the spec; `built` is not done; only the inputs decide where to start | BMAD, `knowledge/agent-engineering/bmad.spec.md` |
| One goal per fresh session, about 500 lines | BMAD, same file, "How Big Each Piece Is" |
| `read first`, `files`, `check`, waves, fresh executors, thin orchestrator | GSD, `knowledge/agent-engineering/gsd.spec.md`, features 4, 5 and 25 |
| Retry, then split, then send up; requirements never dropped in silence | GSD, features 18 and 64 |
| `found`, `none`, `unreadable` | GSD, `knowledge/agent-engineering/gsd.okf.md` |
| The elephant drafts, a goldfish without the conversation reviews, he approves | EGM, `knowledge/agent-engineering/egm.spec.md` |
| The three looks | `knowledge/agent-engineering/bmad-gsd.essay.md`, a hypothesis |

**Where we differ.** EGM's goldfish only reviews; ours also builds. GSD's parallel executors skip commit hooks; ours may not.
BMAD's personas (Mary, John, Sofia, Winston, Amelia) are not seats here: their jobs are stages 1 to 4.
None of the three measures that its method reduces drift. Our proof is `BENCHMARK.md`.

## 10. Accepted when

1. A fresh session given only this file and the glossary says who orders whom, when he clicks, and what a goldfish may not do.
2. One campus shift runs stages 1 to 5 with one click for each projection and ends with a win he opens.
3. In that shift every ticket and report has all its fields, and every report's check was run again by the rung above.
