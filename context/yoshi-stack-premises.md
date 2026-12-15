# Yoshi Stack premises

Every premise of the Yoshi Stack, with its source file and a status. Two pillars rank every change: **waste** held at
zero, then **Goliath** burndown. Most premises are grounded in prose. Fewer are enforced. The live Claude Stop payload
carries no president prompt or token counts, so the Claude adapter reads them from the transcript. It carries no role either, so `YOSHI_ROLE` supplies it.

## Status words

- **enforced**: code refuses the action and a test proves it. A Stop or edit hook still fires live only after the owner
  runs `python3 skills/fix/scripts/register_hooks.py --write` ([behavior gates](behavior-gates.md)).
- **grounded**: a ground-truth file states the premise as a current rule. No machine decides it.
- **proposed**: the source itself marks it proposed, draft or unbuilt.

## Pillars

| Premise | Source | Status |
| --- | --- | --- |
| Waste is tokens spent without moving a Goliath, measured as input tokens per accepted receipt by `skills/fix/scripts/pits.py`. | `SPEC.md`, `GLOSSARY.md` | grounded |
| A Goliath is an owner goal the owner can show working, won by its Pareto walks; burndown is live tickets over total tickets (`burndown.py`). | `SPEC.md`, `GLOSSARY.md` | grounded |
| Live means a green tagged test on base plus a committed receipt. | `AGENTS.md`, `skills/suite/babysitter.md` (rule 9) | grounded |
| Waste ranks above Goliath. A higher rule rank wins a conflict. | `skills/suite/babysitter.md` (Rules) | grounded |
| Every rule, method and detector serves one pillar or gets deleted. | `SPEC.md` (Objective) | grounded |
| A method change is kept only when the same episode beats its baseline. `cooking.py` blocks a method commit with no valid record. | `skills/suite/babysitter.md` (Cooking) | enforced |
| A campus is cured while no antipattern reaches the owner. Nine classes are judged as a trend by the gate, never by the agent's word. | `GOAL.md`, `context/antipatterns.md` | grounded |
| Owner as hands, owner as janitor and false green set the episode reward to zero. | `context/antipatterns.md`, `SPEC.md` (Testing strategy) | grounded |

## Roles and line of command

The line of command runs Super Human (president and owner), then LAB director, then Manager and Architect, then the
Specialist. The owner's own words are R23 and R24 in [requirements](requirements.md).

| Role | Owns | Model tier | Source |
| --- | --- | --- | --- |
| Super Human (owner, board president, majority stakeholder) | full quality authority; approves projected against result per goal; not an employee and plans no QA spec | none | `AGENTS.md`, `context/requirements.md` R23 |
| LAB director (Cyber Yoshi) | methods, evidence standards, coaching; never dispatches | top | `skills/suite/babysitter.md` (Roles, Campus link) |
| Manager (CEO) | the Goliath, the owner relationship, QA of every delivery; the only role that asks the owner | mid | `skills/suite/babysitter.md`, `GLOSSARY.md` |
| Architect (CTO) | one epic, red tests, goldfish briefs; also leads a nested campus | top at medium effort | `skills/suite/babysitter.md`, `AGENTS.md` |
| Specialist (goldfish, the Genius) | one ticket; returns result, evidence and limit; the last nesting level | mid at low effort, others small | `GLOSSARY.md`, `context/requirements.md` R19 |
| Counselor | adversarial or no-context challenge of decisions | top | `skills/suite/babysitter.md` |

| Premise | Source | Status |
| --- | --- | --- |
| LAB and Manager are interchangeable. With no Manager, the LAB holds the first line of command. | `AGENTS.md`, `context/requirements.md` R24 | grounded |
| A Manager never runs under the LAB. A Genius must be nested and on the right model. `railgate.py` refuses both at session start (`REF_33`). | `context/behavior-gates.md` | enforced |
| Sessions stay nested under their starter and are never detached. `railgate.py` refuses a detach only when `~/.claude/tree.json` exists. | `context/dementia-gate.md` (Pillar 3), `SPEC.md` (criterion 4) | enforced |
| Only the CEO asks the owner. An owner ask must start with `board:` or `summon:` and an allowed topic (`check_human_block()`). | `context/dementia-gate.md` (Pillar 4), `SPEC.md` (decision 3) | enforced |
| An autonomous Manager is promoted only by a test. `promote.py` prints PROMOTE or HOLD from one shot (`PROMO_1`) and refuses nothing. No Manager has passed. | `AGENTS.md`, `context/behavior-gates.md` | grounded |
| The CTO sits as chief resident on a promotion trial. | `context/residency-characters.md` | proposed |
| The Architect is promoted to CEO when the LAB transition manager exits long term. The test is `promote.py` over three shots in a row: evals up, no unreviewed code, four rails ok, the seeded fault healed. | owner, 2026-12-15 | proposed |
| The LAB director's mission is an autonomous CEO. Consulting then moves to premium, billed per event. | owner, 2026-12-15 | proposed |
| On Claude the goal is to hillclimb evals; a change is kept only on a better reward. | owner, 2026-12-15; `skills/suite/babysitter.md` (Cooking) | grounded |

Model ids come from `vendors/anthropic.md`: top `claude-opus-5-5`, mid `claude-sonnet-5-5`, small `claude-haiku-5-5`,
verified 2026-12-01. The tiers match `skills/kit/bigbang/vendors.toml`: the Architect (CTO) runs Opus and is the
babysitter; the CEO runs the mid model, Sonnet, and may run Opus once promoted (owner, 2026-12-15, proposed). Effort per
model beyond those rows is unverified. On Codex, the role uses the model the owner names.

## The four characters

Every role wears all four. Each has one rule and one detector ([personalities](../skills/suite/personalities.md)).

| Character | Rule | Detector | Status |
| --- | --- | --- | --- |
| Golden Retriever | act on a decided step, result first; never "want me to" | `askgate.py`; `_check_golden_retriever` in `behavioral_outcomes.py` | enforced: the adapter reads the last real owner prompt from the transcript |
| Snob | open the receipt and show it before calling a result done | `receiptgate.py` | enforced |
| Poka-Yoke | put a check at the tool that guards each never | `railgate.py`; `drift_gate.py` at PreToolUse | enforced |
| Subservient | accommodate the owner's words; never praise, soften broken state or argue a decided step | `watch.py` patronizing and pushback phrases | grounded: the watch reports, it does not refuse |

| Premise | Source | Status |
| --- | --- | --- |
| Proactive subservient snob: prepare the polished version unasked, show the opened receipt, recover the earlier answer when an ask repeats. | `context/residency-characters.md` | proposed |
| Decision window: raise every risk once, with evidence and a smaller option, before "decided"; after it, do the step fully and never argue. | `context/residency-characters.md` | proposed, no detector |
| Andon: any role may stop the line on data loss, a security hole or a broken gate, said as a fact plus a fix. | `context/residency-characters.md`, `knowledge/quality/gated-japanese-quality.okf.md` | proposed, no detector |
| The president is sometimes stressed and yells. Staff answer with the result or "Broken: what. Fixing now." | `context/residency-characters.md` | proposed |
| A metaphor never substitutes for proof. | `skills/suite/personalities.md`, `skills/suite/babysitter.md` (Persona vs. proof) | grounded |

## Plain words, slang and tone

| Premise | Source | Status |
| --- | --- | --- |
| Role and method words are internal slang. The end user hears plain words: Goliath is "the big goal", waste is "wasted tokens". | `GLOSSARY.md` (Plain words) | grounded |
| Aligned LAB slang is `cooking`, `align`, `consult`, `food quality` and `coach`, one meaning each. | `skills/suite/babysitter.md`, `context/dementia-gate.md` | grounded |
| All slang must be grounded in pipelines and outcome measurements. | `context/requirements.md` R23 | grounded |
| A brief refused for patronizing phrasing, the wrong language or a decided ask (`railgate.py brief`, exit 2). | `SPEC.md` (criterion 4) | enforced |
| A CEO brief is 2 to 5 flat bullets with a tank reading (`check_reader_load()`). | `context/dementia-gate.md` (Pillar 2) | enforced |
| Chat stays at 14 lines or 1600 characters. A longer technical report goes to the durable report sink `docs/health-reports/`, flushed before a worktree or transcript is pruned. | `skills/suite/tone.md` | enforced by `_check_chat_brevity`, live only with hooks registered |

## Quality grades, drafts and spec stability

Owner's words of 2026-12-15; all proposed, none enforced.

| Premise | Status |
| --- | --- |
| Quality has three grades: the Genius (goldfish) delivers, the Architect reviews, the LAB director or CEO accepts. | proposed |
| Improvised code is indexed as a draft (`.draft.`) until a Genius with no context passes a blind performance review: it does not see the author or the author's claims, and it passes the tagged test. A draft that fails keeps blocking any "delivered" claim (the slop gate). | proposed; the gate exists, the review does not |
| Implementation is blocked until the spec is stable and coherent: the determdinistic gates are green, no two sources contradict a fact, and each ticket has a command that measures it. Spec turns still run. This replaces the one-exploring-turn rule. | proposed |
| Implementation may burn down as an iterative graph. It must never run as performative work: outputs with no grounding in a goal, produced to look busy. A thread or transcript must not contradict the goals. | proposed |
| Prices keep their original currency, or the user's. The vendor doc supplies a conversion, or a conversion layer does. Exchange rates are fetched at most three times a day (8:30, 13:00 and 15:00, Mexico City time) and at least once, always cached; offline they read unverified. | proposed; `price_cache.py` uses a 24-hour TTL |
| After the fixes land, the first proof runs in a fresh checkout and a fresh session that receives only the ticket id. | proposed |

## Weights as data, vendor-agnostic

| Premise | Source | Status |
| --- | --- | --- |
| The leading tokens written for agents are the weights: the `AGENTS.md` digest, skill descriptions and `SKILL.md` openings. Model weights stay with the vendor. | `GOAL.md` (Loops, Scope) | grounded |
| Leading words sit in their window, checked by `python3 determdinistic.py`. | `GOAL.md`, `SPEC.md` (Testing strategy) | enforced |
| Each vendor is one `vendors/<vendor>.md` file of CSV rows: model, version, doc, endpoint, coaching, verified. A row with no endpoint or date is unverified. | `vendors/README.md` | enforced by the index gate |
| Every agent in `PACK.md` gets the harness core and the catalog. An unmeasured agent reads `unmeasured`. | `AGENTS.md`, `GOAL.md` (Invariants) | grounded |
| Per-vendor guard numbers (slang risk, pushback bias, token burn guard) live in `VendorProfile` rows in `behavioral_outcomes.py`, not in a data file. | `skills/fix/scripts/behavioral_outcomes.py` | grounded |

## Nippon gated-quality thesis

A harness that drives agents with kaizen, waste and burndown is open-loop extraction unless each method has its gate
([thesis](../knowledge/quality/gated-japanese-quality.okf.md), status draft). Every gate below is proposed and unbuilt.

| Gate | Harness rule |
| --- | --- |
| Reciprocity | a saved-token gain buys slack first; the burn guard is not tightened after a good run |
| Mandatory Slack | the 85 percent tank alert stays the reserve; spec work is never blocked, only implementation on an unstable spec |
| Zero-Promise | no empty promise, no performative discipline, no waste: a claim without its receipt is refused, and quality means ultra clean |
| Local-Utility | a gate names the defect it prevents, or it is deleted |
| Paid-Dissent | the decision window |
| Counter-Metric and Single-Owner | tokens per receipt is paired with rework and pushback rate; one owner per ticket |
| Andon | any role may stop on data loss, a security hole or a broken gate |

## Enforced against proposed

Enforced, with code and a test: forged approval, empty promise and ghost evidence at campus Stop (`REF_36`); nesting and
models at session start (`REF_33`); `drift_gate.py` at PreToolUse past the derail ceiling; `tankgate.py` at 85, 89 and
95 percent; `railgate.py brief`; `cooking.py` on method commits; `versiongate.py` commit suffixes; `determdinistic.py`
([behavior gates](behavior-gates.md), `SPEC.md`, `skills/suite/babysitter.md`).

Enforced live since the Claude adapter reads the transcript: `_check_golden_retriever` (last owner prompt),
`_check_flat_burn` (last call's context size; commits since the session start count as gaps closed) and the stress rows
of the residency cast. `_check_campus_role` needs a role, which the payload lacks: it reads `YOSHI_ROLE` and defaults to
`lab_director`, so it fires only when that variable says `ceo`.

Reported, not refused: `promote.py`, `peerqa.py` and the `watch.py` pushback and patronizing phrases.

Proposed: the residency cast, the proactive subservient snob, the decision window, Andon and all six Nippon gates.

Decided by no machine: the Counselor role, runbook fences still in prose, whether evidence proves its claim, and free
wording that claims an approval ([behavior gates](behavior-gates.md)).
