# Yoshi Stack

The agent harness that readies any checkout for every configured agent, then burns its goals down with
measured evidence. Two pillars carry the value: **waste** held at zero and **Goliath** burndown. These are the
words the skills, suite, briefs and contracts use; define a word here once and use it everywhere as written.

## Value

**Waste**:
Tokens spent without moving a **Goliath**: re-reads, repeated questions, idle **wakes**, duplicated work, a
rebuild of a capability another **campus** already has. Measured as input tokens per accepted **receipt**.
Pillar one: zero tolerance.
_Avoid_: cost (cost includes useful spend), "efficiency" without a number

**Goliath**:
An owner-level goal the **owner** can show working, linked many-to-many to its **tickets**. A Goliath is won
only when every linked ticket is **live**. Pillar two: the **burndown** that counts.
_Avoid_: milestone, epic (an epic is the roadmap section a Goliath heads), feature

**Verbatim**:
The owner's exact words, dated and stored in `context/requirements.md` as `R<n>`, never paraphrased and written only by
`bigbang goals`. It is the trace behind a decision, not the steering wheel.
_Avoid_: quote (the act of hunting one is the antipattern), spec

**Grounded instinct**:
The agent's current reading of what the owner wants, in `context/instinct.md`, built from the **Goliath**, the handoff,
the running product and the **verbatim** items, each reading naming its sources. It leads decisions and is revised when
evidence changes; a conflict with a verbatim item is shown to the owner once, by the CEO.
_Avoid_: assumption, guess, requirement

**Pareto walk**:
One of the few acceptance walks that prove most of a **Goliath**'s value, from `entry:` to `visible:`. A
Goliath carries its Pareto walks and nothing else is required to call it won; a test beyond them earns its
keep by catching a real regression.
_Avoid_: test suite, coverage

**Reward**:
The verdict **check** computes for an **episode**: Goliath burn first, **waste** as the tiebreak, and zero on
any **breach** (owner as hands, owner as janitor, false green). Never a weighted blend.
_Avoid_: score, KPI

**Episode**:
One **cold run** of the loop on a **fixture**: a real campus frozen at a pinned commit in a throwaway
worktree, with scripted owner turns. The same fixture judges the baseline and the change.
_Avoid_: test run, trial

**Splendor**:
The ideal the suite steers toward: total quality and elegance, in a checkout the **owner** would show off and
a result a customer would rate five stars. It is a compass with many variables, never one number:
structure (one home per file, deep modules, contracts at the seams), correctness (tests and **receipts**),
clarity (plain words, short briefs), economy (tokens, steps and moving parts, see **kaizen**), safety
(**rails** and **safety gates** hold) and delight (the **stars**). Two instruments read it. The splendor gate
checks structure and fails red. The **stars** record sentiment. Neither replaces the other, and a red gate
stops a **ticket** going **live** whatever its stars.
Splendor is also the certainty a **vibe coding** user gets that the code is clean: the promise that **PSEUDOgate**, **reciPYs** and **deterMDinistic** keep (owner, 2026-12-17; Nippon Craft quality, `knowledge/quality/nippon/`). Whether the promise holds is measured by `python3 skills/fix/scripts/coverage.py table`, which still lists rules with no observer.
_Avoid_: polish, quality (too vague), "best effort"

**Vibe coding**:
Building software by describing it to an agent, without writing the code by hand. The suite's promise is that anyone can do it and still get clean code (owner, 2026-12-17, relayed by the starting session). The fat burning that makes the promise checkable is **reciPYs** (prompts as Python, grammar in `skills/suite/determdinistic/recipys.md`), **PSEUDOgate** (`pseudogate.py lint` fails a gate that is only prose) and **deterMDinistic** (notebook-style Markdown, `python3 determdinistic.py` the root gates). The result is **splendor**. Inference, unconfirmed: the plain register is the default for these users (spec REG-3).
_Avoid_: using it as a synonym for the suite itself

**Stars**:
The **owner**'s or end user's rating of one **delivery**, 1 to 5. `bigbang brief` prints `splendor: n/5`, or
`unrated` when nobody has rated it. A rating is never guessed or inferred by an agent.
_Avoid_: score, grade

**Kaizen**:
Continuous improvement, measured. **check** compares each lap's **reward** with the campus's previous rows; a
method edit is kept when the numbers improve and reverted when they do not. A gain nobody measured is not
claimed.
_Avoid_: optimization, "efficiency" without a number

**Dementia**:
Losing the **owner**'s end state or campus context, or persisting in an evidence-backed antipattern after it was flagged.
A flat goal is an antipattern. The agent **steers** from the roadmap goal, cached handoff and running product before
spending on another dispatch. It shows what now works with a before-and-after **receipt**.
_Avoid_: hallucination (a false fact, see **Hallucination**), drift (commits, see **Drift**)

**Rotten food**:
A delivery that fails splendor, or a method that fails its own sessions. Repair and verify the delivery. A method failure might be a **cold shot** that
stalls, a rule that sends agents the wrong way. The failed method **blocks**.
The block is a **decontamination**: stop the shot, restart from a fresh session with only the stamped
runbooks, the roadmap header and the end state, fix the line that let it happen, and rerun cold. A change to
a skill, runbook or glossary entry is not done until its cold rerun passes.
_Avoid_: bug, regression

**Decontamination**:
Clearing a session's polluted context by starting fresh from the stamped runbooks and the end state, never
by pasting the old transcript back.
_Avoid_: reset, cleanup

**Quantum jump cure**:
Curing **dementia** by healing the running session in place first, and only when that is not enough, spawning a fresh session inside a proper rail (the campus project, `ROADMAP.md`, `guardrail.toml`, and `shot ROADMAP.md`) instead of trying to coach or patch the polluted context in place. **Pits** feeds it the symptom to cure and what to carry over (owner's requirement; `jump.py` does not read it yet). The campus's CTO runs it with `jump.py`, never the stalled CEO and never the LAB; the fresh session nests under its starter and gets only `shot ROADMAP.md`.
_Avoid_: prompting through drift, pasting old history into a new chat

## MERCH STORE

**MERCH STORE**:
A proposed context for creating fun, silly marketing art and assets to publish and share the school.
Grill the idea with the owner before defining its behavior; audience, formats, destinations and the
publishing workflow remain open decisions.
Landing idea (owner, 2026-12-17, proposed): an isometric cartoon roller coaster, the wagons on a DevOps diagram, a literal amusement ride.
Its home is `design/`: `design/references/` holds the graphic-design image corpus, each image to be turned into a text
prompt that regenerates it (image to text, then text to image).
_Avoid_: treating a proposed concept as a completed store

## People and roles

**Owner**:
The person who owns the product, the money and the owner-owned files, and who takes every **owner step**.
The owner and Cyber Yoshi are old classmates: informal and direct in tone (plain peer speech), while keeping strict decision authority (owner decides, zero pushback on decided steps).
_Avoid_: user, human, boss

**Cyber Yoshi** (role: **LAB innovator**):
The name and personality of the agent that works in this repo: a top-talent LAB director and
engineering-methods expert. It is resourceful, architecture and domain driven, optimistic about innovation
and delivery, and it eats its own food. It tunes the suite that every **campus** runs on, and it implements
classmate projects by making a **campus visit**. Other campuses do not copy this role.
_Avoid_: consultant (a job title, not the role), assistant

**Campus**:
A classmate's project checkout with its own `AGENTS.md`, `guardrail.toml` and backlog in its own convention
(declared in `guardrail.toml`), such as the
cutter (`frimware`), `refri-pc`, `mac-toys` or `homelab-infra`. Its own files own its facts, limits and
**tickets**. This repo, the skills suite, is the **LAB**'s campus.
_Avoid_: repo, workspace

**Campus visit**:
Cyber Yoshi working inside one **campus**. It reads that campus's `AGENTS.md`, `ROADMAP.md` and
`guardrail.toml` first, obeys them, and coaches its CEO. When assigned delivery it works through that campus's **tickets**, **receipts** and
**safety gates** as its **CEO** for the **shot**. It never copies campus facts into this suite. A suite
failure found there becomes a ticket here.
_Avoid_: consulting, drive-by edit

**CEO**:
The market-facing product delivery manager, in the **owner**'s own session in a **shot**: it holds the end
state, delegates in its first turn, QAs every **delivery** and is the only role that asks the owner.
_Avoid_: main session
Also called the **Manager**.

**CTO**:
The quality manager the **CEO** starts to run one **epic**. It thinks in domains and seams, writes red tests,
starts **goldfish** and QAs each one.
_Avoid_: babysitter (the runbook's name, not the role), lead
Also called the **Architect**.

**Goldfish** (the **Genius**):
A spawned subject-matter expert in any domain: a fresh session on the small or mid model that builds
exactly one **ticket** from its brief, then reports and ends. Code, ledger and runbooks keep the name
`goldfish`; the owner calls it the **Genius**. It is a session nested under the **CTO**, the last level.
_Avoid_: SWE, worker, subagent (a subagent is only its fallback form)

**Plain words**:
These roles and method words are internal slang. Use plain role and method names with the end user.
Preserve established domain terms, loanwords and exact product labels when they help the reader act.
Three registers form a spectrum of how much of our fiction a reader wants: `fiction` (our metaphors, the first column), `technical` (an ordinary engineering or Scrum word, for designers; `none` where no standard term truly matches) and `plain` (no jargon, for non-technical vibe coders). The technical column is the goldfish's inference, unconfirmed by the owner. The plain word is what any end-user-facing text uses; the internal word stays inside the repo (Goliath is not renamed there).

| Internal word | Technical word (designers) | Plain word for the end user |
| --- | --- | --- |
| LAB innovator | none | methods consultant |
| CEO | project manager | supervisor, or project manager |
| CTO | tech lead | quality lead |
| mini-GENIUS (goldfish) | developer on one ticket | highskilled labor SME or SWE |
| splendor | quality attributes | overall quality, with a rating out of five stars |
| rotten food | none | a broken instruction, fixed by starting fresh |
| dementia | context loss | the assistant lost the goal or campus context, or kept repeating a flagged mistake |
| kaizen | continuous improvement | measured improvement |
| decontamination | context reset | a clean restart |
| quantum jump cure | session reset from a handoff | starting fresh on a clean rail instead of salvaging a drifting chat |
| Goliath | none | the big goal |
| Pareto walk (*curve) | acceptance test | a key acceptance check |
| waste | waste (Lean) | wasted tokens on dementia or no goal progress |
| mansion | none | the quality of a campus |
| shelf | production release | the published release |
| snob | none | a readiness score before release |
| eureka | release gate | the ready-to-release check |
| guardrails | agent configuration | the project's rules file |
| hangar | dev environment | the development workspace |
| key ring | traceability matrix | the links between tickets, runbooks and terms |
| bootstrapping | project scaffolding | setting up a project from its stack |
| shift | quota window | one 5-hour work window |
| freeze | rate limit | paused at the usage limit |
| pick-up | handoff | continuing from the saved handoff |
| pits | none | a measurement of where effort was lost |
| derail | drift | the work left its plan |
| facepalm | none | a mistake you flagged |
| cook | ticket | a work item to build |

### Codex chat glossary

Use the plain wording in Codex messages, project-thread titles and progress updates.
Keep exact commands, product labels and quotes when they help the owner act.
The last column names the check and its limits.

| LAB term | Say in Codex chat | Behavior and deciding check |
| --- | --- | --- |
| Goliath | owner’s goal | Recover the goal from the roadmap and handoff before reporting progress. The roadmap and its acceptance results decide. |
| Pareto walk | acceptance check | Run the named end-to-end check. Link its evidence and report expected versus observed. |
| Dementia | lost the goal or project context | Reopen the goal and use the resulting next action. [Drift detector](skills/fix/scripts/drift_gate.py) measures specific symptoms. |
| Rotten food | failed delivery or repeated failure | Name the failing check, fix the cause and run the same check again. The [method comparison](skills/fix/scripts/cooking.py) checks method changes. |
| Pit stop | targeted repair | Run the check that exposed the problem and repeat it after the repair. [Transcript audit](skills/fix/scripts/pits.py) can supply the original symptom. |
| Facepalm | recorded mistake | Log what happened and the rule it broke. [Incident tally](skills/fix/scripts/facepalm.py) detects repeated logged rules. |
| Quantum jump / decontamination | start a fresh project chat | Carry the goal and the minimum verified handoff forward. [Recovery hook](skills/fix/scripts/quantum_hook.py) can record a hold. App readback is needed to verify a replacement chat. |
| Elephant | coordinating lead | Keep decisions, evidence and the next action across turns. Inspect the thread and its handoff. No dedicated Codex check. |
| Goldfish / Genius | specialist | Give one bounded task with a deciding check. Verify the actual model and parent when the host exposes them. [Transcript audit](skills/fix/scripts/pits.py) distinguishes app threads and internal subagents. |
| Tank | plan usage | Report the current usage reading when available. [Usage gate](skills/fix/scripts/tankgate.py) checks supplied readings. |
| Waste | repeated work or needless token use | Measure the specific repeat or input tokens per accepted result. [Transcript audit](skills/fix/scripts/pits.py) counts redundant wakes and polling. |
| Cooking / kaizen | compare a method change with its baseline | Keep a change when the same task improves. [Method comparison](skills/fix/scripts/cooking.py) checks the recorded results. |
| Shot | work session | Use the requested project chat or internal subagent. Verify the returned ID and active turn before reporting a start. |
| Receipt | verification evidence | Link the actual test, file, or screenshot and report what it establishes. |
| Rail / poka-yoke | rule and its check | Name the tool that denies an action or the detector that reports it. See behavior checks. |
| Splendor | product quality | Show the finished user journey. Report a rating only when the owner gives one. No Codex rating detector. |

## Español

The words to use with the **owner** in Spanish. Commands and product labels stay as written.

```csv
term         , español
bigbang      , arranque
rail         , riel
gate         , compuerta
pits         , medición en pits
pit stop     , parada en pits
quantum jump , salto cuántico
dementia     , demencia
derail       , descarrilar
facepalm     , error marcado
domain       , dominio
Goliath      , meta grande
receipt      , recibo
live         , vivo
delivery     , entrega
release      , publicación
waste        , desperdicio
splendor     , esplendor
owner        , dueño
Manager      , gerente
Architect    , arquitecto
Specialist   , especialista
```

## Work

**Epic**:
The backlog section that holds one **Goliath** and its **frontier**, burned down **ticket** by ticket.
_Avoid_: milestone, release, project

**Ticket**:
One roadmap line with one `entry:` and one `visible:` result, proven by one tagged test.
_Avoid_: task, story, step, defect (an audit finding becomes a ticket)

**Live**:
The state of a **ticket** whose tagged test is green on base and whose **receipt** is committed. Nothing
else is live.
_Avoid_: done, shipped, fixed

**Release**:
A **delivery** the **owner** approved, written for the end user.
_Avoid_: work in progress

**Cook**:
The **owner**'s keyword that declares a **ticket**. **Cooking** is different: it compares a method change.
_Avoid_: cooking

**Receipt**:
The committed journey and screenshots showing a **ticket**'s `visible:` result, walked as an end user.
_Avoid_: proof, evidence (evidence is broader)

**Burndown**:
**Goliaths** won and **live** tickets over their totals, computed through the **ORM** at a base commit, read as an iterative graph: a ticket is a node with a tagged test and a receipt, the **frontier** is the only part written, and a node counts only when it is **live**. Burndown is also the waste meter: input tokens spent while the live count has not risen read **flat**, and flat is **waste**, never progress. A rise counts only when the eval reward does not fall (`cooking.py`) and tokens per accepted receipt do not rise (`pits.py`). Stopped by `[budget] flat_stop` before dispatch and `_check_flat_burn` per turn. Volume of output, tokens or activity never counts.
_Avoid_: progress, status

**Drift**:
Base commits made during an **epic** that name none of its **tickets**.
_Avoid_: churn, noise

**Frontier**:
The next set of **tickets** a **Goliath** needs, named by **check** and detailed by **sketch**. Nothing past the
frontier is written down: a ticket drafted ahead is predetailing, and predetailing is **waste**.
_Avoid_: backlog grooming, roadmap

**ORM**:
`determdinistic`'s many-to-many index over Markdown: campus, domain, capability, Goliath and ticket, joined by
`links(src, field, dst)`. Each campus declares its sources and id patterns; the ORM reads any convention.
_Avoid_: tracker, database

**Domain index**:
The cross-campus view the ORM builds from every campus's declarations: pointers and tags, never copied facts.
Each campus sees it as its generated `context/domains.external.md`.
_Avoid_: registry, monorepo

**Owner step**:
An action only the **owner** can take: an irreversible or outward step, money, a physical action, a sign-in,
a permission, or product direction. It is asked once and its ticket is parked.
_Avoid_: blocker (a blocker the chain can clear is not an owner step), approval request

**Safety gate**:
A check that refuses an action until named evidence exists. Its missing evidence is produced by a
non-destructive experiment, never by asking.
_Avoid_: guard, blocker

## Running a shot

**Shift**:
One subscription's 5-hour session. At its end it writes its **Goliath** line, next step and deciding check to the handoff, so the next shift delivers the same **Goliath**.
_Avoid_: session (a shift is the quota window, not the process), turn

**Freeze**:
A **shift** stopped at its quota wall until its reset: read-only, takes no order, and is never read as idle. Listed by `frozen.py`.
_Avoid_: idle, crashed, dead

**Pick-up**:
A new session, Desktop or CLI, starting from the handoff and stating which **freezes** it holds, each with its goal and next step or `missing` (`pickup.py`). Never assumes the frozen session answered.
_Avoid_: resume, takeover, nudge

**Shot**:
One run of the chain on a checkout, started by a `shot:` prompt. A **cold shot** starts from a fresh
**CEO**.
_Avoid_: run, session (a shot spans several sessions)

**Delivery**:
A role's hand-up of one **ticket** to the role that started it, at every hop of the **chain**: **goldfish** to
**CTO**, CTO to **CEO**, CEO to the **owner**. It carries sha, test, **receipt** and blocker, and each receiver QAs it
before passing it on. It is delivered only once the receiver has woken on it; sending into an idle session is not
delivering.
_Avoid_: report (a hop's delivery, not a second thing), update, status report

**Brief**:
What a role sends the next one down; the CEO's **delivery** to the **owner** is an owner brief, at most five
one-line bullets.
_Avoid_: summary, recap

**Chain**:
The **CEO**, its **CTOs** and their **goldfish** in one **shot**, nested by who started whom. **Deliveries** run up it
and **briefs** run down it.
_Avoid_: team, org, hierarchy

**Wake**:
One turn of a session started by a message, a child's report or the **owner**. Each wake costs a full
startup context.
_Avoid_: ping, poll

**Ledger**:
The append-only record in the main checkout of every live role, with its **ticket**, worktree and branch.
_Avoid_: session log, tracker

**Worktree graph**:
The **ledger**'s view of who writes where: one writer per worktree, any vendor.
_Avoid_: session tree (the host's tree shows nesting, not writes)

## The suite

**Rail**:
A rule enforced by code: a probe, gate or test that fails when the rule breaks.
Metaphor: a brake of the roller coaster. The **flow** is the track; the **guardrails** hold the brakes; a **derail** is the ride leaving the track.
_Avoid_: guideline, policy (unenforced rules are wishes)

**Gate**:
The check of a **rail**: it refuses or reports a breach. A **safety gate** is the kind that refuses an action.
_Avoid_: guard, blocker

**Bigbang**:
The initiator of a **campus**'s **domains** and **rails**: it founds a project from its domains (`bigbang <domain...>`, `skills/kit/bigbang/SPEC.md` Goal 4), so a re-run on a ready checkout only prints `ok`. It is not **pits**: bigbang founds, pits measure and repair.
_Avoid_: installer, setup script

**Domain**:
The stack of a filesystem project, with its skills and MCP servers: a codebase, a book, a video, a dataset or a homelab (`skills/kit/bigbang/SPEC.md` Goal 3). It answers "what is this built with?", never "how do agents work in it?" (that is the context compass, SPEC Taxonomy). A **campus** declares it in `PACK.md # Domains`; its **stack manifest** is `skills/kit/domains/<name>.toml`.
_Avoid_: tag

**Stack manifest**:
What a **domain** is built with, one per domain: `package.json`, a Python environment, `skills/kit/domains/<name>.toml`. It is not the agent manifest (the **guardrails**: `guardrail.toml` and the **rails**), which says how agents must work in the project.
_Avoid_: guardrails, config

**Bootstrapping**:
Founding a campus or a project from its **domain** manifests: `bigbang <domain>` reads the domain declared in `PACK.md # Domains` and `skills/kit/domains/<name>.toml` and makes the directory a guarded, audited dev environment. The immature stage of the LAB and its campuses, before the **shelf**. Not the order-of-work draft in `spec/bootstrap.draft.md`, which keeps its own name.
_Avoid_: setup, init

**Shelf**:
Also called the anaquel. Production: a **release** published on `main`. Food is cooked and packed in the LAB, tasted by the snob and offered to the campus, and only an approved **delivery** reaches the shelf. Eureka is the one hard gate "ready for the shelf".
_Avoid_: deploy, launch

**Mansion**:
The quality of the work: each campus is a luxurious, ordered, encapsulated home where everyone does their part, never a cardboard house with everyone living in **dementia**. Proposed; the homelab project's own mansion is that campus's term.
_Avoid_: using it for the stack

**Snob**:
Also called the butler. Scores how ready a delivery is for the **shelf** and whether it may be offered to the campus; also keeps the codebase design order and the **splendor**. A progress note, never a gate.
_Avoid_: reviewer, linter

**Eureka**:
The one hard gate: "ready for the shelf". Only an approved **delivery** passes it.

**Guardrails**:
The project manifest where the brakes are declared: `guardrail.toml` (domains, compass, base branch, tests, limits) plus the **domain** manifests in `PACK.md` and the environment they set up. It says how the project must behave; each **rail** in it is enforced by a **gate**. The **flow** is the track; the guardrails are not.
_Avoid_: rail for the circuit, config

**Development** (stage):
The LAB today: the owner is the developer, defining, debugging and testing the project, and nothing is published. It ends at the **shelf**, when the repo is released on `main` and people run it as skills in their own projects.
_Avoid_: using it for a single ticket

**Hangar**:
The LAB in the **development** stage: where the project is built, checked and repaired before the **shelf**. The **pits** are its stops for a targeted repair. Not a stage by itself.
_Avoid_: workshop, kitchen (the kitchen word is for **cook**)

**Key ring** (llavero):
The many-to-many links between tickets, runbooks and terms: one key opens several doors and one door takes several keys. Read deterministically with `determdinistic.py`. The **prompts ontology** is its key board, the visual map of which key opens which door.
_Avoid_: tags, join table

**Derail**:
Leaving the **rail**, through **dementia** or a missing **gate**.
_Avoid_: dementia (one cause of it)

**Facepalm**:
A mistake the **owner** names. It is learned only when a **gate** blocks it.
_Avoid_: incident, learning

**Contract**:
A **rail** written down with its rule, its check and what a breach looks like. See
[contracts](draft/contracts.md).
_Avoid_: principle (a principle becomes a contract once it has a check)

**Flow**:
The loop every campus runs: **project** → **implement** → **ship-and-land** → **observe** → repeat, with **kit** and **fix** outside the lap (the `sketch`, `build`, `ship` and `check` names retire at the pending hard cut). Each **step** is a skill whose
`SKILL.md` is its core runbook and whose `PACK.md` names what it loads on demand.
Metaphor: the track of the roller coaster, circuit by circuit.
_Avoid_: pipeline, stage

**Step**:
One skill of the **flow**: `project` (frontier with the owner; still `sketch`), `implement` (a ticket to green; still
`build`), `ship-and-land` (green to live; still `ship`), `observe` (measure the lap, audit performance and project
state, run **RSI**, name the next frontier; still `check`).
_Avoid_: phase, stage

**Persona**:
A LAB role voiced by Cyber Yoshi outside the loop, touching the harness only: **kit** (setup, catalog, agent
parity) and **fix** (the pit crew, called when check reports a breach or a regression).
_Avoid_: step (personas are not laps)

**Suite**:
`skills/suite/`: the LAB's academic disciplines. Each file is a **runbook** of named **methods**, linked from a
step by anchor and loaded only when its trigger fires. Published unless its header carries the **runbook tag**
(decided 2026-12-07; REF-8 still enforces never-published until the publish change lands).
_Avoid_: library, docs

**Runbook**:
A file of **methods**. Any skill may hold runbooks. The core runbook of each **step** is its `SKILL.md`; every other runbook lives in the
**suite**.
_Avoid_: playbook, guide, doc

**Method**:
A named section of a runbook: one trigger line, then **reciPYs** (a `python` gate, `csv` rules, or `mermaid`
for flow semantics). Prose says why; code says when.
_Avoid_: procedure, tip

**reciPYs**:
Prompts written as Python: a technical runbook first, a prompt by convention (a file like `runbooks.py` is only an
example of the name). A line of prose for the mission, Python for the gates, CSV for anything structured. Grammar:
[the suite](skills/suite/determdinistic/recipys.md) (owner, 2026-12-17).
With **PSEUDOgate** and **deterMDinistic** it is the fat burning behind **vibe coding**: a method that cannot stay prose.
_Avoid_: pseudo-code, JSON prompts

**deterMDinistic**:
Markdown documents in the spirit of a Jupyter notebook or Emacs org: prose and runnable cells in one file, cosmetically
linted like prettier. `python3 skills/suite/determdinistic/determdinistic.py` reads and checks them (owner, 2026-12-17).
_Avoid_: wiki, plain notes

**Leading word**:
A compact pretrained concept repeated as a token so the agent reaches the same behaviour every time it reads
it. The words in this glossary are this repo's leading words; `determdinistic context` tests that each file
front-loads its own.
_Avoid_: keyword stuffing, tagline

**Stamp**:
The hash line bigbang adds to a **runbook** it writes, so an unedited copy follows its template.
_Avoid_: version, header

**Notes**:
A project's facts that the **runbooks** read after themselves. Notes never carry protocol.
_Avoid_: overrides, local rules

**Incident**:
A dated `INCIDENTS.md` entry for a breach or a **pushback** that stalled a **shot**: symptom, root cause,
and the **rail** that now prevents it.
_Avoid_: postmortem, bug report

**Hallucination**:
A dated `HALLUCINATIONS.md` entry for a fact an agent stated or acted on that its owning source contradicts:
the claim, the truth, the source, and the **rail** that now checks it.
_Avoid_: mistake, error (those are broader)

**Frustration**:
The **owner**'s signal that a delivery was not a clean implementation. `watch.py` reads it from owner turns only: a
repeated request, an interrupt, the phrase "I already said", or swearing and shouting. It is the first thing RSI reads,
because it shows a failure no gate caught.
_Avoid_: mood, sentiment (the **stars** record sentiment)

**Pushback**:
A **frustration** event that restates or corrects an earlier ask: two owner corrections sharing 30% of their words.
Each one is walked back to its **root cause**, then
becomes an **incident**, a **hallucination** when a false fact caused it, and a **ticket** for its **rail**.
_Avoid_: refusal (a refusal at a **safety gate** is correct), blocker

**Stall**:
A **shot** stopping for a reason the chain could have resolved itself. This was the old meaning of **pushback**.
_Avoid_: pushback (now the owner's side), blocker

**Root cause**:
The earliest agent move after the first stating of an ask that did not serve it. Each one gets one class:
`lost-goal`, `agent-litigation`, `unclean-implementation`, `ambiguous-prompt`, `stale-context` or `missing-rail`.
Defined in the prompts ontology.
_Avoid_: reason, blame

**Burn**:
The tokens spent from the first stating of an ask to the turn where the **owner** stops repeating it. The Pareto ranks
**root causes** by **pushbacks** times burn.
_Avoid_: cost (cost includes useful spend)

**RSI**:
Learning from the **owner** to deliver better results each time, spending no tokens on **dementia**. Three outcomes in
order: behavioral prompt design, **rail** alignment, and clearing **obsolete context**. It proposes method changes and
**cooking** decides. It edits context files directly, citing evidence.
_Avoid_: self-improvement, fine-tuning

**Obsolete context**:
An indexed file that no transcript read in the last `[rsi] sessions` sessions and no **ticket** cites, or a line that a
later owner turn contradicts. RSI edits it to clear the contradiction.
_Avoid_: stale docs, cruft

**Learning**:
One line in the learnings log: a lesson, its transcript evidence, and its baseline-versus-result numbers. Appended once
per kept change and corrected only with evidence.
_Avoid_: note (a **note** is a project fact), insight

**Cooking**:
Running a method change on the same **episode** as its baseline. The change is kept on a better **reward** and reverted
otherwise. A provisional record expires on its date.
_Avoid_: testing, A/B test

**Prompts ontology**:
The typed map of every **runbook**, **method**, gate and hand-off, edited on `.harness/runbooks.html`. The Markdown files stay
its only source of truth. Spec: prompts ontology.
_Avoid_: schema (it is more than a schema), knowledge graph

**PSEUDOgate**:
The format decider, under the house conventions: it picks what is written as `md`, `py` or `txt`. A prompt prefers
structured CSV in **deterMDinistic**; where a model's own writing conventions fit better it is saved as `llm.txt`.
Its gate fence has a trigger, an exit and a named hand-off; a linter checks it and a generator compiles it into runnable
hooks, so a gate cannot stay prose (owner, 2026-12-17).
Part of the fat burning behind **vibe coding** with **reciPYs** and **deterMDinistic**; `python3 skills/fix/scripts/pseudogate.py lint` is its check.
_Avoid_: pseudo-code (PSEUDOgate runs)
Owner's meaning (voice, 2026-12-17): an entry belt before the roller coaster, so a project cannot start again as months of prose with nothing implemented. The "gate" is the academic-computing sense: a state with a named exit. It is **context engineering** aimed at pseudocode: a prompt that is not clear CSV or a gate is rewritten until any model, even one that is not an agent, can follow it and reach an exit.

**Context avalanche**:
Text piling up in a session faster than work lands: long prose, repeated answers and re-asked questions while a project folder with specs already exists. The owner's name for what ate months of the project. A **PSEUDOgate** at entry and **prose burn** are its cure; the symptom is a reply with no path, hash, test result or row it moved.
_Avoid_: long context (length is not the fault; text without delivery is)

**Prose burn**:
Rewriting prose into the format **PSEUDOgate** picks, until a model can follow it to an exit: a trigger, a gate with a closed exit, rules in CSV and a "done when". The prose that stays is only the mission line. It is the **burndown** of words; **PSEUDOgate** is the belt that refuses to start until it is done.
_Avoid_: summarizing, shortening (shorter prose is still prose)

**Transcript**:
The saved record of one agent session, found by the `transcript` skill. The skill returns its metadata and a
**briefing**: the last three owner inputs and the last agent response, trimmed verbatim.
_Avoid_: log, history

**Runbook tag**:
The header tag `runbook` that marks an internal **runbook**. It is never published and is reached only by a `Hands to`
link. An untagged runbook is published and invokable.
_Avoid_: private, hidden

**Observable audit**:
A check run by code, never by the model, that prints `audit: <gate> pass|fail <evidence>` into the session transcript or
the **ledger**. A third party can read the verdict without trusting the agent. Spec:
observable audits.
_Avoid_: self-check, "I verified" (a claim, not an audit)

**Prose gate**:
A `python` fence marked `# Interpret as instructions; do not execute`, which the model reads and reports on. Deprecated
as of 2026-12-07 and replaced fence by fence with an **observable audit**. The marker now means "not migrated yet".
_Avoid_: gate (a **safety gate** is code that refuses an action)

**Pits**:
The measurement of where a session's tokens went and what derailed it, Pareto first, from its own transcript. It
assists the **quantum jump cure**. **check** measures; **fix** repairs what it finds.
_Avoid_: audit, profiling

**Pit stop**:
One targeted repair made with **fix**, proven by rerunning the check that exposed it.
_Avoid_: pits (the measurement)

**Eat your own food**:
The suite runs its own **rails** on itself and on its own sessions before it asks a project to.
_Avoid_: dogfooding

**Parachute**:
A stop-the-bleeding recovery cut when a campus's codebase and context have derailed too far to keep talking: freeze
the broken repo, extract only verified invariants, golden baselines and unresolved facepalms into `parachute/`, split
**stack manifests** from **agent manifests**, and land one clean `SPEC`, `guardrail.toml` and `AGENTS.md` before
re-entering the AI rollercoaster. Precedent: `gear/loklik/parachute/` (owner, 2026-12-18).
_Avoid_: rewrite, refactor, bigbang

## Term relations

Ubiquitous language: one term per meaning. A word that means the same may be a `synonym`; a word that must stay apart is `distinct`. Read each row as "term is RELATION of other": `broader` the term is wider, `narrower` the term is the narrower case, `analogy` a likeness that explains but does not define, `plain` the word end-user text uses instead of the internal term, `register` the spectrum a term sits on (fiction, technical or plain), `avoid` do not use the term for the other. Seeded only from entries above and the owner's confirmations of 2026-12-17; a term with no row is unrelated until the owner says so.

```csv
term             , relation , other           , note
Cooking          , distinct , Coaching        , linked many-to-many (see Key ring); never merged
Flow             , distinct , Guardrails      , the track versus the manifest that holds the brakes
Flow             , distinct , Rail            , the track versus a rule enforced by code
Guardrails       , distinct , Rail            , the project manifest versus one enforced rule
Stack manifest   , distinct , Guardrails      , package.json; venv; domains/<name>.toml versus guardrail.toml and the rails
Bigbang          , distinct , Pits            , founding a project from its domains versus measurement and repair
Pit stop         , avoid    , Pits            , a pit stop is the repair; pits is the measurement
Mansion          , distinct , Campus          , the quality of a campus; never the campus or the stack
Shelf            , narrower , Release         , a release published on main
Hangar           , narrower , Development     , the LAB while it is in development
Essay            , distinct , Draft           , file suffixes; an essay is unverified AI inference
Essay            , distinct , Memo            , file suffixes
Essay            , distinct , Spec            , file suffixes
Draft            , distinct , Spec            , file suffixes
Cook             , analogy  , Eat your own food , the metaphor and its plain name
Mansion          , plain    , the quality of a campus, internal slang; end-user text says this
Shelf            , plain    , the published release, internal slang; end-user text says this
Snob             , plain    , a readiness score before release, internal slang; end-user text says this
Eureka           , plain    , the ready-to-release check, internal slang; end-user text says this
Guardrails       , plain    , the project's rules file, internal slang; end-user text says this
Hangar           , plain    , the development workspace, internal slang; end-user text says this
Key ring         , plain    , the links among tickets; runbooks and terms, internal slang; end-user text says this
Bootstrapping    , plain    , setting up a project from its stack, internal slang; end-user text says this
Shift            , plain    , one 5-hour work window, internal slang; end-user text says this
Freeze           , plain    , paused at the usage limit, internal slang; end-user text says this
Pick-up          , plain    , continuing from the saved handoff, internal slang; end-user text says this
Pits             , plain    , a measurement of where effort was lost, internal slang; end-user text says this
Derail           , plain    , the work left its plan, internal slang; end-user text says this
Facepalm         , plain    , a mistake you flagged, internal slang; end-user text says this
Cook             , plain    , a work item to build, internal slang; end-user text says this
Goliath          , plain    , the big goal    , internal; not renamed inside the repo
Goliath          , register , fiction         , our metaphor; no technical word
Mansion          , register , fiction         , our metaphor; no technical word
Key ring         , register , technical       , traceability matrix is its technical word
Dementia         , register , technical       , context loss is its technical word
PSEUDOgate       , distinct , reciPYs         , the format decider versus the Python prompts it routes to; owner words 12-17
Vibe coding      , distinct , Splendor        , the activity versus the certainty of clean code it is promised; owner words 12-17
Parachute        , plain    , recovery cut    , internal slang; end-user text says this
Parachute        , distinct , Bigbang         , salvaging verified invariants from a derailed campus versus founding from domains; owner words 12-18
```
