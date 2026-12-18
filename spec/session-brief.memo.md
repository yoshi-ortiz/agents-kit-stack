---
title: "LAB session brief: definitions, implementations and slang modules, 2026-12-17"
date: 2026-12-17
status: proposed
transcript:
  master: "local_2b555387-daa7-42e2-8433-8a971b5b4b29 (Desktop, voice-linked, 'Checkout a4e4e81')"
  goldfish: "local_ea08b1cc-d3c7-4a05-af6c-60c65e242597 (root causes, many jobs), local_ae0b9c6b-7d2e-4c52-9962-11816554d6a0 (layers), local_e054d46b-a97a-4a8e-aedc-8a110231a624 (shifts, pick-up)"
range: "commits a4e4e81..6260f59 on dev (60 commits)"
find_it_by: "session brief, master conversation, slang modules, a4e4e81..6260f59"
---

# LAB session brief, 2026-12-17

A memo: informative, read from the commits and files named in each row. Nothing here ran in a live session. The owner's words are in [the verb file](master-conversation.verb.md); this brief says what each part of the session defined and built.

## A. Core definitions, with where each is held

```csv
term,owner meaning,held in,related module,status
Goliath,"the root requirement, solved minimally like Ponytail, with no talk",GLOSSARY.md,handoffgate.py,built (audit)
Dementia,"shared amnesia: he thinks one thing, the agent another, nothing is built",GLOSSARY.md,"drift_gate.py, lapgate.py",lapgate built (audit)
Derail,"the roller coaster off the track because nobody keeps the rail",GLOSSARY.md,drift_gate.py,existing
Burndown / burn the fat,"no avalanche of prose; only code and checked files",babysitter.md,coverage.py,measure only
Context avalanche,"text piling up faster than work lands while a project folder with specs exists",GLOSSARY.md,avalanchegate.py,built (audit)
Prose burn,"rewrite prose until a model can follow it to an exit",GLOSSARY.md,pseudogate lint,definition only
PSEUDOgate,"the entry belt before the roller coaster; a gate in the academic sense: a state with a named exit",GLOSSARY.md,pseudogate.py,exists; blocking prose is not built
reciPYs,"prompt grammar: prose mission, Python gates, CSV rules",recipys.md,determdinistic.py,existing
deterMDinistic,"Markdown audit and many-to-many ticket links",skills/suite/determdinistic,determdinistic.py,existing
Cook,"eat your own food: cook in the lab, keep only on a better episode",babysitter.md,cook.py,gates only
Splendor,"the campus quality; Nippon Craft; for vibe coding, the certainty of clean code",GLOSSARY.md,none,definition only
Mansion,"the quality of a campus: luxurious, ordered, encapsulated",GLOSSARY.md,none,definition only
Campus,"a college or R&D institution, not a kitchen",GLOSSARY.md and DEL-1,railgate.py campus-work,enforced here only
Lab / Hangar,"the LAB in development: build, check and repair before the shelf",GLOSSARY.md,pits,definition only
Pits,"measurement and targeted repair; not bigbang",GLOSSARY.md,pits.py,existing
Bigbang / Bootstrapping,"founding a project from its domain manifests",GLOSSARY.md,skills/kit/bigbang,existing
Shelf (anaquel),"production: a release on main",GLOSSARY.md,none,definition only
Snob (butler),"a progress note of readiness for the shelf and codebase order; never a gate",GLOSSARY.md,none,definition only
Eureka,"the one hard gate: ready for the shelf",GLOSSARY.md,none,definition only
Flow,"the track: project, implement, ship-and-land, observe, repeat",GLOSSARY.md,skills/,existing
Guardrails,"the project manifest where the brakes are declared",GLOSSARY.md,guardrail.toml,existing
Rail,"one brake: a rule enforced by a gate or test",GLOSSARY.md,register_hooks.py,existing
Stack manifest,"package.json, venv, per-domain files; distinct from the agent manifest",GLOSSARY.md,skills/kit/domains/,partly built
Key ring (llavero),"many-to-many links between tickets, runbooks and terms",GLOSSARY.md,determdinistic.py,partly built
Tank,"subscription quota; Desktop and CLI are separate",GLOSSARY.md,tankgate.py + tank log,built (audit)
Shift / Freeze / Pick-up,"a shift is one 5-hour session; a freeze waits for the reset; a pick-up starts from the handoff",GLOSSARY.md + SHIFT-1..5,"shiftwrite.py, pickup.py",built (audit)
Coaching,"structured prompts for a known output, CSV first",COA-1..9,recipys.md,spec only
Registers,"fiction, technical and plain words; plain by default for users",REG-1..5,slangleak.py,plain register only
Vibe coding,"anyone can code and get clean code; PSEUDOgate, reciPYs and deterMDinistic are the fat burning",GLOSSARY.md,none,definition only
Verbatim / grounding / essay,"three layers of a draft: his words, confirmed facts, AI inference",spec/lab-verbatim.draft.md,none,rewritten once
File suffixes,"essay, memo, kb, spec, verb, okf; the owner's meaning for each",v1 spec File suffixes,none,table only
```

## B. Implementation modules, all audit-only

```csv
module,what it does,effect,test,commit
handoffgate.py,"compares a reply with the handoff's Goliath line",audit,handoffgate_test.py,2eefd71
hookcheck.py,"session-start line: subscription, branch, gates, subscription with room",info,hookcheck_test.py,2eefd71
lapgate.py hook,"logs a run of turns that lost every anchor of the ask",audit,lapgate_test.py,06e1b0b
handoffsync.py,"lists the session's unintegrated branch and commits",audit,handoffsync_test.py,3fb695d
tank log in tankgate.py,"one line per usage reading",audit,tanklog_test.py,3fb695d
prosegate.py fix,"emoji-led and bold-label lines are no longer prose",blocks once,prosegate_test.py,2544d03
mergegate.py,"logs a git merge the owner did not ask for",audit,mergegate_test.py,3e685b6
pickup.py,"for each frozen id, its goal and next step, or missing",read-only,pickup_test.py,018c1ac
slangleak.py,"flags internal words in end-user files; plain word from the last table column",audit,slangleak_test.py,c008027
avalanchegate.py,"logs a long reply with no path, hash, test or row, when a spec exists",audit,avalanchegate_test.py,a4fb469
shiftwrite.py,"writes this session's Shift line; ignores probe ids",audit,shiftwrite_test.py,"d4f3f28 and 58e2efc"
register_hooks.py,"registers the audit hooks above in .claude/settings.json",setup,register_hooks_test.py,c881e24 to 93c6d99
```

Moves done by refactor: `docs/resume.md` to `context/resume.md`, `docs/health-reports/` to `bugs/health-reports/`, `docs/overview.md` to `spec/overview.memo.md`; `docs/` now holds only `docs/README.md` (commits b802e4b to 0ad37bc, 6ea2914). `python3 determdinistic.py` prints no problem on the committed tree after the moves.

## C. Each response, by topic

```csv
step,what the owner asked,core definition,implementation
1,"read the session SESSION DRAWNING","this session is the master conversation","none; read the earlier session"
2,"slang and the behavioral model, debugging from knowledge","the antipattern is Performative 5S; prosegate and preachgate measure form","none; findings only"
3,"agent engineering as the known solutions","BMAD, GSD, ADK and EGM: artifact and gate over persona memory","none; read the essay"
4,"voice format","Solución, Scope, Stretch, Optional","memory voice-call-format"
5,"corrections of my slang readings","meanings in section A","memory owner-slang-meanings"
6,"launch a Goldfish for the root causes","dementia is the root; 7 causes","report 4000115"
7,"the outline for approval, then build","audit first, then warn, then enforce","plan 2ebca90; steps 1 to 3 and 8"
8,"delegation, coaching, many-to-many","campus owns the PC; coaching CSV","DEL-1..4, COA-1..3 (8a48bb0, 4c7a9f9)"
9,"lost progress, tanks","branches unintegrated; tank log","handoffsync.py, tank log (3fb695d)"
10,"the draft in three layers","verbatim, grounding, essay","spec/lab-verbatim.draft.md (174365c)"
11,"hooks duplicated the reply","prosegate counted emoji bullets as prose","prosegate fix (2544d03)"
12,"mansion, roller coaster, snob, eureka, shelf","one metaphor universe","glossary (2cd8194)"
13,"flow versus guardrails versus rail; stages","development and shelf","glossary (764b2b7)"
14,"hangar and key ring","see section A","glossary (6db7ebd)"
15,"semantic glossary and manifests","term relations; stack manifest","53f5a36, ff9f0e4, mergegate 3e685b6"
16,"shifts and freeze","a shift delivers a Goliath before the freeze","SHIFT-1..5, pickup.py (018c1ac)"
17,"internal slang must not reach users","plain-word table","slangleak.py (c008027)"
18,"registers and vibe coding","fiction, technical, plain","REG-1..5, glossary (6832d07)"
19,"PSEUDOgate and prose burn","entry belt; burn prose to an exit","glossary (0253fcc)"
20,"context avalanche","text faster than work","avalanchegate.py, shiftwrite.py (a4fb469, d4f3f28)"
21,"the master file becomes the verb file","goal then verb suffix","verb file, hooks spec, suffix table (53ba2ff to 339c4d2)"
22,"docs holds source documentation only","third-party text only","moves (b802e4b to 0ad37bc)"
23,"cooking health at 3/4 for this shift","accepted by the president for this shift; TDD in the long run","verb file line (6260f59)"
```

## D. Not verified and open

- No hook ran in a live session; false-positive rates are unknown for `avalanchegate.py`, `lapgate.py` and `handoffgate.py`.
- The 3 frozen sessions still read `missing` in `pickup.py`; the next sessions that close will leave a line.
- `okf` means Open Knowledge Format by the owner; the repo has no `okf.spec.md` and the okf pages may be invented from its Markdown.
- The technical words in the glossary are the Goldfish's inference.
- "Cooking health 3/4" is the owner's phrase; what it measures was not read from `cooking.py`.
- `core.bare` flipped to `true` twice during a goldfish run; the cause is unknown.
- `coverage.py`: 156 rows, 95 with no observer.
