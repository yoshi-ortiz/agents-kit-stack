---
title: "Master conversation: the owner's meanings and the root causes of dementia"
date: 2026-12-17
status: proposed
transcript:
  master: "local_2b555387-daa7-42e2-8433-8a971b5b4b29 (Desktop, voice-linked, title 'Checkout a4e4e81')"
  earlier: "local_0ea018f2-e39d-443f-81c0-42a86442d5f9 (Desktop, 'Context drawning')"
  goldfish: "local_ea08b1cc-d3c7-4a05-af6c-60c65e242597 ('Goldfish: root causes of dementia')"
find_it_by: "master conversation, root causes of dementia, SESSION DRAWNING, a4e4e81..db956c7"
tags: [slang, behavioral-model, dementia, delegation, coaching, tanks]
---

# Master conversation, 2026-12-17

Start here after a cold start. The owner's words win over everything below; each line says where it is now held.

## The owner's meanings

| Word | Means | Held in |
| --- | --- | --- |
| Goliath | the root requirement, solved minimally like Ponytail, with no talk | [babysitter](../skills/suite/babysitting/babysitter.md) |
| Dementia | shared amnesia: he thinks one thing, the agent another, nothing is built | [GLOSSARY](../GLOSSARY.md) |
| Derail | the roller coaster flying off because nobody keeps the rail | GLOSSARY |
| Burndown | burn the fat: no avalanche of prose, only code and checked files | babysitter |
| Splendor | the campus as an imposing, ordered, efficient university; Nippon Craft quality | GLOSSARY |
| Campus | a college or R&D institution, not a kitchen; the owner's PC belongs to one | DEL-1 in [v1 spec](v1.draft.md) |
| Lab | where cooking happens; the director cooks, packs, then invites the campus | GLOSSARY |
| Cook | eat-your-own-food: prepare in the lab, keep only on a better episode | babysitter |
| Snob | a progress score of how ready for the shelf; not a gate | this essay |
| Eureka | the one hard gate: ready for the shelf | this essay |
| Facepalm | the alarm: we are already flying in dementia | [facepalm.py](../skills/fix/scripts/facepalm.py) |
| Auto-healing | bring the live session back onto a healthy rail, or start cold if the context is rotten | GLOSSARY |
| Coaching | structured prompts for a known output, written first in CSV; it belongs to prompt design | COA-1..3 in v1 spec |
| Tank | the subscription quotas, Desktop and CLI separate; they must be logged | [tankgate.py](../skills/fix/scripts/tankgate.py) |
| Parachute | a last resort, not the plan | this essay |
| Slingshot | BMAD and GSD today; not fixed | [agent engineering](../knowledge/agent-engineering/index.md) |

Metaphors stop here: cook, campus, snob, pack, eureka, shelf. The owner says almost none are missing.

## The seven root causes, ranked

Measured by a Goldfish; see `rail/evals/root-causes/REPORT-goldfish-rootcauses.md`.

1. The Lap gate and most of the model have no observer (`coverage.py`: 84 of 144 rows `none`).
2. Waste and Goliath rules are not observed.
3. Gates measure form, not content (`prosegate.py` counts paragraphs).
4. The facepalm ledger is empty.
5. Two handoff files stated two goals the same day.
6. Desktop and CLI environments are confused.
7. Gates never leave audit; there is no clean-session counter.

## What is built (audit mode only, nothing blocks)

- `handoffgate.py`: one `Goliath:` line in the handoff, compared with the first reply.
- `hookcheck.py`: the session-start line names subscription, branch and gates, and the subscription with the most room.
- `lapgate.py`: registered as an audit Stop hook.
- `handoffsync.py`: lists each session's unintegrated branches; the tank log records readings.
- Spec rows DEL-1..4 (delegation, many-to-many) and COA-1..3 (coaching) in the v1 spec.

None has run in a live session yet.

## Reply formats the owner asked for

VERBATIM (voice, 2026-12-17): "hazlo entre solución, scope, stretch y optional"; "necesito que lo guardes"; "ya había logrado que me diera las tablas con el estatus, eso se perdió"; "en algunos me dabas bloques de ASCII... en otros ya estaba más claro que tenían que ser respuestas cortas".

| Channel | Format | Held in |
| --- | --- | --- |
| Voice call | Solución, Scope (what the solution fixes at the root), Stretch (what else it fixes that also reaches the Goliath), Optional (not needed, or adds complexity). Very short, emoji bullets, proactive, no technicals | memory `voice-call-format`; no gate |
| Chat | Result first, a markdown status table (done, in progress, pending), short replies, emoji bullets, a closing TLDR line; never ASCII-art blocks | BEH-9 in the v1 spec (14 lines and a TLDR); no gate for the table or the emoji |

Status: the voice format is still rough (bullets and emojis uneven). Neither format is enforced beyond BEH-9; both are in the owner's list of things that were lost.

## Open

- The antipattern: long text with no artifact is Performative 5S ([antipattern](../knowledge/quality/antipatterns/performative-5s.okf.md)); no gate measures content yet.
- Snob and eureka are words only, with no check.
- 84 `none` rows do not fall without live evidence.
- The owner's PC and homelab-infra work stays with its campus.
