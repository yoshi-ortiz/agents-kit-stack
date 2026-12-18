---
title: "LAB architecture decision records"
date: 2026-12-17
status: proposed
source: "spec/session-brief.memo.md, spec/master-conversation.verb.md"
find_it_by: "ADRs, architecture decisions, LAB decisions 2026-12-17"
---

# LAB ADRs

One file for every decision record. Convention: none existed (no `docs/decisions/`, no `.adr-dir`; `docs/` holds third-party text only, see ADR-009), so this file is the single place. `decisions.tsv` stays a separate row log of agent decisions; an ADR here is a decision the owner made or a proposal waiting for him. Never delete an ADR: a new one supersedes it.

Status: `Accepted` means the owner said it (his words quoted), `Proposed` means an agent's reading he has not confirmed. Evidence is a commit, file or command.

```csv
adr,title,status
ADR-001,"Gates start in audit mode and only the owner promotes them",Accepted
ADR-002,"A hook is specified before it is built",Accepted
ADR-003,"Reply formats for calls and chat",Accepted
ADR-004,"One limited metaphor universe",Accepted
ADR-005,"Flow, guardrails and rail are three words",Accepted
ADR-006,"Two stages: development and shelf; eureka gates the shelf",Accepted
ADR-007,"Stack manifest is not the agent manifest",Accepted
ADR-008,"Three word registers; plain for end users",Proposed
ADR-009,"docs/ holds third-party source documentation only",Accepted
ADR-010,"File suffixes carry the owner's meaning",Accepted
ADR-011,"Drafts split into verbatim, grounding and essay",Accepted
ADR-012,"One Goliath line and one Shift line per session",Accepted
ADR-013,"The context avalanche is judged on content",Accepted
ADR-014,"Goldfish are nested sessions with one writer per worktree",Accepted
ADR-015,"The live copy follows dev by one owner command",Proposed
ADR-016,"Cooking health at 3/4 is accepted for this shift only",Accepted
```

## ADR-001: Gates start in audit mode and only the owner promotes them

### Status
Accepted

### Date
2026-12-17

### Context
Gates that block without being understood produced duplicated replies and months of friction. The "Settled" section of `context/resume.md` already fixes the order.

### Decision
A new gate ships audit (log only), then warn, then enforce after 10 clean sessions. Only the owner promotes to enforce. Every gate built this session is audit.

### Alternatives Considered
- Enforce at once: rejected; a blocking gate that nobody had read caused the duplicate replies (ADR-002).

### Consequences
- Ten audit or read-only pieces exist (`handoffgate`, `lapgate`, `handoffsync`, `mergegate`, `avalanchegate`, `shiftwrite`, `slangleak`, the tank log, `hookcheck`, `pickup`), plus the `prosegate` fix; none has run in a live session yet.
- `coverage.py` shows 95 of 156 rows with no observer; they do not fall until live evidence exists.

Evidence: `context/resume.md` "Settled"; commits `2eefd71`, `06e1b0b`, `3fb695d`, `3e685b6`, `a4fb469`, `d4f3f28`.

## ADR-002: A hook is specified before it is built

### Status
Accepted

### Date
2026-12-17

### Context
`prosegate.py` counted emoji-led lines as prose and forced a full resend, so the owner saw each reply twice. Owner: "hacer el spec de los hooks y no implementarlos sin saber qué es lo que corren, porque va a pasar lo mismo de que estaban duplicando la respuesta."

### Decision
Every registered hook has a row in `spec/hooks.draft.md` saying what it reads, what it does and whether it blocks. Specs are expectations, not tests.

### Alternatives Considered
- Build first, document later: rejected for the reason above.

### Consequences
- `spec/hooks.draft.md` lists 24 registered hooks; its `effect` column is a keyword match and can be wrong, so each row waits for the owner to confirm.
- HOOK-5 and HOOK-6 (a row before registering; a probe must not write to the real checkout) are `proposed`.

Evidence: `spec/hooks.draft.md`; `2544d03` (the prosegate fix); `58e2efc` (probe ids never write the handoff).

## ADR-003: Reply formats for calls and chat

### Status
Accepted

### Date
2026-12-17

### Context
The owner had once got status tables in chat and lost them across sessions; calls came out too long. Owner: "hazlo entre solución, scope, stretch y optional"; "las tablas con el estatus, eso se perdió".

### Decision
- Calls: Solución, Scope (what the solution fixes at the root), Stretch (what else it fixes that also reaches the Goliath), Optional (not needed or adds complexity). Very short, emoji bullets, proactive.
- Chat: result first, a markdown status table, short replies, closing TLDR, never ASCII blocks.

### Alternatives Considered
- Keep only BEH-9 (14 lines and a TLDR): rejected as the only rule; it does not check the table or the emojis.

### Consequences
- No gate checks the table or the emojis; only BEH-9 touches chat.

Evidence: `spec/master-conversation.verb.md` "Reply formats"; memory `voice-call-format`; BEH-9 in `spec/v1.draft.md`.

### Revision 2026-12-18
Owner: "i need project running backlog (burndown status) and solutions (root to overkill). and native language briefing. and presidential button"; "root and scope are the same thing (one row)". Replaces the four parts in chat and calls with Raíz, Stretch, Overkill; a briefing adds a backlog table with burndown and one presidential button. Held in `.claude/output-styles/owner-solution.md`, so a LAB session loads it at start.

## ADR-004: One limited metaphor universe

### Status
Accepted

### Date
2026-12-17

### Context
Cook, campus, mansion, roller coaster and others multiplied. Owner: "podemos seguir con las metáforas, pero limitarlas; aquí ya tenemos suficientes."

### Decision
Mansion is the quality of a campus; the roller coaster is the flow; cook stays for cooking in the lab; shelf, snob and eureka close it. Kitchen words are only for cook.

### Alternatives Considered
- More kitchen words: rejected by the owner; the owner approved hangar and key ring and asked for no further metaphors.

### Consequences
- Metaphors are internal slang; users see plain words (ADR-008).

Evidence: `GLOSSARY.md` entries Mansion, Snob, Eureka, Shelf, Hangar, Key ring (`2cd8194`, `6db7ebd`).

## ADR-005: Flow, guardrails and rail are three words

### Status
Accepted

### Date
2026-12-17

### Context
"Riel" meant both the circuit and an enforced rule. Owner: "una cosa es el flow y otra los guardrails, los manifiestos del proyecto donde vienen los frenos."

### Decision
Flow is the track (project, implement, ship-and-land, observe). Guardrails are the project manifest (`guardrail.toml`, domains in `PACK.md`, the environment). A rail is one brake enforced by a gate or test.

### Alternatives Considered
- Rail as the circuit: rejected; the glossary already defined Rail as an enforced rule, and `guardrail.toml` already existed.

### Consequences
- Anyone saying "riel" for the circuit means flow.

Evidence: `GLOSSARY.md` Rail, Flow, Guardrails (`764b2b7`).

## ADR-006: Two stages: development and shelf; eureka gates the shelf

### Status
Accepted

### Date
2026-12-17

### Context
Owner: "esa es la etapa de desarrollo, y luego la etapa de anaquel, cuando ya se pueda publicar el repo y la gente lo corra como skills"; "anaquel se refiere a producción, publicar en release, en main."

### Decision
Development is today: the owner is the developer, nothing is published. The shelf is a release on `main`. Eureka is the one hard gate "ready for the shelf"; the snob is a progress score, not a gate.

### Alternatives Considered
- A hard snob gate: rejected; the owner said it "no es una puerta estricta".

### Consequences
- No gate checks eureka or the snob yet; they are definitions.

Evidence: `GLOSSARY.md` Development, Shelf, Snob, Eureka.

## ADR-007: Stack manifest is not the agent manifest

### Status
Accepted

### Date
2026-12-17

### Context
Owner: "hay que distinguir entre los manifiestos del stack (npm, package.json, los environments de Python, por cada dominio) y los manifiestos de los agentes, que serían los rails."

### Decision
The stack manifest is what a domain declares (`skills/kit/domains/<name>.toml`, `package.json`, a venv). The agent manifest is the guardrails. Bigbang founds a project from the domains; pits measures and repairs.

### Alternatives Considered
- One word "manifest" for both: rejected; they are confused in practice and bigbang was confused with pits.

### Consequences
- Domains are only partly defined; the owner says they "tampoco funcionan".

Evidence: `GLOSSARY.md` Stack manifest, Domain, Bigbang (`53f5a36`); `skills/kit/bigbang/SPEC.md`.

## ADR-008: Three word registers; plain for end users

### Status
Proposed

### Date
2026-12-17

### Context
Owner: "muchas de estas cosas son slang interno... no se debería dar al usuario"; "algún espectro de qué tanto les interesa nuestra ficción... algo más técnico como Scrum, o nada técnico para gente común que quiere vibe codear". Goliath is a biblical reference that may bother some readers.

### Decision
Registers: fiction (our metaphors), technical (ordinary engineering words, only where one truly fits), plain (no jargon). The default for end users is plain. Goliath stays an internal name; end-user text says "the big goal".

### Alternatives Considered
- Rename Goliath inside the repo: not chosen; the owner called a neutral alternative term optional.

### Consequences
- REG-1..5 are `proposed`; `slangleak.py` checks only the plain register and finds 0 internal words in end-user files today.
- The setting would live in `guardrail.toml`, which the owner owns; it was not edited.
- The technical words are the Goldfish's inference and need the owner's confirmation.

Evidence: `GLOSSARY.md` plain-word table; REG-1..5 in `spec/v1.draft.md`; `c008027`, `214d53a`, `6f9d6c2`.

## ADR-009: docs/ holds third-party source documentation only

### Status
Accepted

### Date
2026-12-17

### Context
Owner: "en Docs solo tiene que estar documentación de fuente, de vendors y dependencias, sobre el formato skill.md." `docs/README.md` already said so, and LAB-authored files lived there.

### Decision
Move `docs/resume.md` to `context/resume.md`, `docs/health-reports/` to `bugs/health-reports/`, `docs/overview.md` to `spec/overview.memo.md`. `docs/` keeps `README.md` only.

### Alternatives Considered
- `.harness/resume.md`: tried first; the owner pointed to `context/`, which `docs/README.md` already named as the home of LAB-authored specs.
- A leading word for `docs/overview.md`: only quieted the index check; it hid the wrong folder.

### Consequences
- The session-start hook reads `context/resume.md`; `determdinistic.py` prints no problem on the committed tree.
- Untracked health reports written by an old live copy may remain in `docs/health-reports/`.

Evidence: commits `b802e4b` to `0ad37bc` and `6ea2914`.

## ADR-010: File suffixes carry the owner's meaning

### Status
Accepted

### Date
2026-12-17

### Context
Nothing declared the suffixes; they were practice (`okf` 36, `spec` 5, `draft` 5, `essay` 3).

### Decision
`essay`: unverified AI inference. `memo`: informative, less in doubt than an essay. `kb`: knowledge base, articles published by an organization or institution. `spec`: the dependency's own documentation pasted as it is (the folder `spec/` is a different thing: LAB requirements). `verb`: verbatim, the owner's words and the structured master conversation. `okf`: Open Knowledge Format, a Google indexing format.

### Alternatives Considered
- `goal` as the suffix: replaced by `verb` the same day.

### Consequences
- The repo has no `okf.spec.md`; the okf pages may have been invented from its Markdown. This is the owner's view, not checked.
- `draft`, `ibm-kb`, `ocp-kb` and `tip` are named or inferred only.

Evidence: "File suffixes" in `spec/v1.draft.md` (`339c4d2`); `~/Desktop/YSTACK.verb.md`.

## ADR-011: Drafts split into verbatim, grounding and essay

### Status
Accepted

### Date
2026-12-17

### Context
Owner: "algunas cosas tienen que ser verbatim y otras ya grounding, confirmado por auditores o rondas de diseño." `spec/lab-verbatim.draft.md` mixed wishlist and proposals.

### Decision
Three layers, each line with its source: VERBATIM (his words, copied), GROUNDING (confirmed by a file, command or round), ESSAY (inference). Nothing moves to GROUNDING without a citation.

### Alternatives Considered
- One merged draft: rejected; it let proposals read as requirements.

### Consequences
- The verbatim layer is small: the Desktop files were AI-composed, so only quoted fragments count as his words.

Evidence: `spec/lab-verbatim.draft.md` (`174365c`); `spec/master-conversation.verb.md`.

## ADR-012: One Goliath line and one Shift line per session

### Status
Accepted

### Date
2026-12-17

### Context
Two handoff files stated two goals the same day; sessions froze at the 5-hour wall and the next one lost the goal. Owner: "tiene que entregar algo antes del freeze, y esa entrega tiene que ser un Goliath."

### Decision
`.harness/handoff.md` holds one `Goliath:` line. At a Stop, `shiftwrite.py` writes `Shift <id8>: Goliath: .. | Next: .. | Check: ..`, or `missing` when it has no goal or next step. A pick-up starts from that handoff; `pickup.py` reads it.

### Alternatives Considered
- A line written by hand at the end: rejected as it is forgotten when the quota blocks the agent.

### Consequences
- The 3 frozen sessions read `missing`: they froze before the writer existed.
- SHIFT-1..5 are in the spec; `SHIFT-3` (a frozen session is read-only) has no gate.

Evidence: SHIFT-1..5 in `spec/v1.draft.md`; `2eefd71`, `d4f3f28`, `018c1ac`; `python3 skills/fix/scripts/pickup.py`.

## ADR-013: The context avalanche is judged on content

### Status
Accepted

### Date
2026-12-17

### Context
Owner: "no es tanto que sea pura prosa, sino que cuando ya hay specs y una carpeta de proyecto no pase lo que está pasando, la avalancha de contexto." The existing gates counted words and paragraphs, not delivery.

### Decision
`avalanchegate.py` logs a final reply over 120 words that names no path, commit hash, test result or row id, in a project that has a spec. It only logs. PSEUDOgate is the entry belt and prose burn is the cure; neither blocks yet.

### Alternatives Considered
- Extend `prosegate.py` (form): kept separate; the form gate was the cause of the duplicate replies.

### Consequences
- The artifact check was not replayed on real transcripts; its false-positive rate is unknown.
- A hook that blocks prose before work starts is not built.

Evidence: `a4fb469`, `156fc4e`; `skills/fix/scripts/avalanchegate_test.py`.

## ADR-014: Goldfish are nested sessions with one writer per worktree

### Status
Accepted

### Date
2026-12-17

### Context
Owner: "lo del Goldfish, tienes que abrirlo como un nested session on the sidebar." Parallel Goldfish must not mix their work.

### Decision
Each Goldfish is a session nested under its starter, in its own worktree and branch. Its brief carries the owner's words, a `Skill:`, an `Eval:`, and reports by commit, never by message. The LAB integrates branches by fast-forward or cherry-pick; a pre-merge-commit hook refuses a real merge when history lacks `Owner-Approved`.

### Alternatives Considered
- Hidden subagents: rejected by a standing memory (work inline, nest sessions).
- A real merge: refused by the hook; files were copied in a normal commit instead.

### Consequences
- `mergegate.py` logs a `git merge` the owner did not ask for, from the facepalm of this session.
- `core.bare` flipped to `true` twice during a run; the cause is unknown.

Evidence: DEL-3 in `spec/v1.draft.md`; `3e685b6`.

## ADR-015: The live copy follows dev by one owner command

### Status
Proposed

### Date
2026-12-17

### Context
Desktop sessions run hooks from `cyber-skills-live`, kept detached on `dev`. It fell behind after every merge, so fixes did not show.

### Decision
The owner runs `git -C cyber-skills-live checkout -q --detach dev` after `dev` moves; the session-start line says when it is behind.

### Alternatives Considered
- Automatic sync: not discussed; not chosen.

### Consequences
- Each change needs one click; a missed click leaves sessions on old gates.

Evidence: `context/resume.md` "Settled"; the owner ran the command six times this session.

## ADR-016: Cooking health at 3/4 is accepted for this shift only

### Status
Unverified

### Date
2026-12-17

### Context
Owner (chat): "lab cooking health is currently defined up to 3/4, like a stake which the president is ok for this work shift, although long term debugging will have to pass tdd."

### Decision
The 3/4 level is accepted for this shift. Long-term debugging must pass TDD (a failing test first, then the gate).

### Alternatives Considered
- Block the shift until 4/4: not asked.

### Consequences
- What the 3/4 measures was not read from `cooking.py`; it is the owner's phrase and needs a source.
- Every audit gate here followed red-then-green tests.

Evidence: `spec/master-conversation.verb.md` VERBATIM layer (`6260f59`).

## Changes to this file

- 2026-12-17: created from `spec/session-brief.memo.md` with ADR-001 to ADR-016.
