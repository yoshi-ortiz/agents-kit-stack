# `loop`: the agentic loop

Reached from [bigbang.md](../SPEC.md) build step 6. `stops = False`.

The loop's logic is `bigbang`'s output; the runbooks tell the agent how to act on it. Both are templates `apply` writes into the project's `runbooks/` when missing. Probe fails when a runbook is missing or, with `module:babysitter`, when the ledger shows a second live CTO or SWE.

## Cold shot and outcome verification

A cold `shot:` or `cto:` session explicitly runs `bigbang --only loop` and
`bigbang --only babysitter` before reading the project runbooks and running the
full setup check. This installs or refreshes unedited stamped runbooks even when
the saved compass omits babysitter; it leaves owner-edited books and the saved
compass alone. The refresh is exercised by
`test_cold_shot_installs_and_refreshes_books_without_changing_compass`.

The CEO carries the owner's end-to-end acceptance walk through every handoff:
starting state, action, pass/fail observation, retained evidence and cleanup.
The boundaries are admission, isolated implementation, full static/software
verification, runtime acceptance and cleanup. Temporary breakage is scoped to
isolated worktrees with rollback; device admission remains enforced. A physical
pilot needs the project's admitted execution, durable receipt and independent
observation. Completed prerequisites and run limits leave the outcome open until
that evidence exists. These are runbook requirements, not a new automated grader
of physical success; the project supplies the actual acceptance commands.

## Chat: the session entry point

A session starts with `@ROADMAP.md`. The template's header (`skills/kit/bigbang/templates/ROADMAP.md`) is the agent's whole brief, so the page works on every host that loads a file mention:

| The owner says | The agent |
| --- | --- |
| status ("how are we doing?") | runs `bigbang`, answers with its `burndown:`, `next:` and `held:` lines |
| priority ("do X first") | rewrites `Order:` |
| spec ("X should show Y") | edits that ticket's `entry:`/`visible:`, or adds a ticket, in the owner's words |
| build ("go") | runs the light loop from `next:` |
| hand off ("have the other session fix it", "write its prompt") | sends only the bigbang invocation in that host's form (`/bigbang`, Codex `$bigbang`, Pi `/skill:bigbang`); that session runs `bigbang` itself |

Priority and spec edits change an owner-owned file, so they land in a commit with `Owner-Approved: <owner>` and the owner's chat words in the body. On Claude Code the `ask` rule makes the host confirm the edit with the owner first.

## `skills/build/runbooks/loop.md`: the light loop (default)

One agent, one step at a time. The template text:

1. **Read.** Run `bigbang`. *Done when* every setup module prints `ok`. A setup `FAIL` is the work: fix it, then run again.
2. **Steer.** Act on the owner's chat first: a new `Order:` or a changed ticket line, committed with `Owner-Approved:`. With the `goals` layer, an `uncovered: R<n>` line also asks for tickets.
3. **Take** the `next:` step and branch from `base` as `{lid}-<slug>` (forms in [burndown.md](burndown.md) "Ticket ids"). `next: none` → write the push brief and stop.
4. **Skeleton.** Locate every site the step touches (tree-sitter MCP when the host has it, else `rg` and reading the source). Write `TODO({id})` at each site, and a test tagged `_{tid}_` (or `{id}: `) that walks the step's `entry:` and asserts its `visible:` result. *Done when* the tagged test runs `red` for the reason the step names. The skeleton stays uncommitted until step 5.
5. **Burn.** Implement until `select` for the id exits 0 and `git grep -c 'TODO({id})'` prints nothing.
6. **Receipt.** Walk `entry:` to `visible:` as an end user; save `receipts/<id>/journey.md` and screenshots of the visible result; commit code, test and receipt together with the id first in the subject; one ticket per commit.
7. **Prove.** `git checkout <base> && git merge --no-ff <branch>` (the hook runs the gate), then `bigbang`. *Done when* the step reads `live`, or `green` with its failing `[evidence]` command named in the report.
8. **Blocked** at any point (a `limit:`, an owner-level operation, a missing permission) → add the step and its exact command to the push brief, return to 3 in the same turn.
9. **Brief.** Screenshot the project into `.harness/status/`, run `bigbang brief`, post it with the screenshots attached, then return to 1.

**Stop** on the first of: `next: none`; `[loop] max_steps` steps taken this run; a plan-limit or rate-limit message; a cost cap. The last message is the burndown and the push brief.

**Push brief.** Written once, at the stop: the epic benchmark and its result, the burndown lines, each blocked or parked step with its one command, and the push to main as the owner's one command. Each command is short and readable, one per line.

## `skills/suite/babysitting/babysitter.md`: the babysitter loop (`shot:` only)

Installed with `module:babysitter`. A prompt starting with `shot:` points the agent to it. Its first line: "This host has no session tool → use skills/build/runbooks/loop.md" for hosts without one. Same steps, split across roles:

| Role | Model / effort (relative) | Runs | Ends its turn with |
| --- | --- | --- | --- |
| CEO: the owner's session, co-CEO with the owner | opens at the vendor's top model (Claude: Opus), low; may drop to a mid model (Claude: Sonnet) once its CTO is live | `bigbang ledger start cto …`, then starts one CTO with `cto:` at the top model; reviews each QA delivery against the burndown; owner-safe approvals | the burndown, and a question only for the owner's one step |
| CTO | the top model, medium | steps 1–3, 7–9; writes the red test of step 4; starts every goldfish; QA on each delivery | a QA delivery: `bigbang brief`, test results, the receipt walk, screenshots |
| Mini genius, fresh domain expert per step | design and code: the vendor's mid model (Claude: Sonnet); boilerplate and CLI chores only: the small model (Claude: Haiku); low | step 4's TODO skeleton against the CTO's red test, and steps 5–6 | a report to its CTO: sha, test result, receipt path, blockers |

- **Relative models**: hosts start subagents only at the same model and effort or lower. So the CEO starts the CTO before it drops a model, and goldfish stay under the CTO: only the CTO starts them. The CEO raises the CTO's effort once, with the owner's allow.
- **QA is the CTO's delivery**: per ticket, the CTO reruns the tagged test, walks the receipt from `entry:` to `visible:`, and sends the result to the CEO. A goldfish report never reaches the CEO unchecked.
- **Reports go upstream**: a goldfish's last act is its report to the CTO, then `ledger end` (or `park`); the CTO's last act is its QA delivery to the CEO. A turn that ends without reporting up is not finished.
- **Two CEOs**: the owner and the CEO session run it together. The owner owns product, money and the owner-owned files; the CEO session is the technical expert for the agents and pushes back with evidence when an ask would break the build or the guardrail.
- **Executive voice and role decisions** follow the [behavioral model](../../../suite/babysitting/babysitter.md#rules).
- **Human in the loop**: only the CEO asks the owner, for approvals and for evidence only a human can give. The CTO and the goldfish send the need up in their report, as one line with the exact step.
- **CEO voice**: the CEO briefs the owner in the owner's language, plain as `pstack:bro` and short as `ponytail`: 2–5 one-fact bullets, result first, no preamble, jargon or process recap, then at most one question. Each bullet fits one rendered line (at most 10 words after the label, one clause) and opens with a status mark (✅ ⏳ 🔴 ❓) and a **bold** 1–3 word label; 🔴 and ❓ first, ✅ folded into one line; no prose around the bullets, no nesting, no code span longer than a sha or number; the question goes last, on its own 👉 line. Each delivered ticket attaches its receipt screenshots with the host's file tool (Claude: `SendUserFile`); a visible result claimed without its screenshot is unfinished. Work, thinking, briefs between roles, commits and files stay in English.
- **Remote access**: a session started for the owner turns on its host's remote access right after start (Claude Code: `/remote-control`), so an owner on the web sees every session.
- **Rex layout**: with `REX_SESSION` set, the CEO keeps the left half, the CTO takes the bottom-right quarter, each goldfish the top-right quarter (`rex split --split=right`, then `--split=above` from the CTO). The starter sends `/remote-control` and the brief with `rex send`; reports go up with `rex send` into the parent's pane.
- **New CTO**: when the CTO ended, parked or drifted, a CEO below the top model cannot start another. It tells the owner in one line to open a new session at the top model or switch this one to it, then `bigbang ledger start cto`.
- **Goldfish brief**: the step line, its red test path, and the files the test touches. History stays with the CTO (a long-lived builder drifted for days). With an EGM source in `PACK.md` (open decision 3), add the `EGM.md` contracts of the touched directories.
- **Starting without a click**: hosts that start sessions only from an owner-typed turn (Claude desktop refuses `start_session` on a turn another session's message woke) never put a start card in front of the owner. The CTO, whose turns the CEO wakes, runs each goldfish as an in-turn subagent at the goldfish's model (Claude: Agent tool, `model: sonnet`, or `haiku` for boilerplate); the CEO answers any start card by telling the CTO to do that, and asks the owner only if it fails.
- **CEO babysits with total QA**: on every CTO note the CEO verifies the delivery itself (shas on base, tagged test green, screenshots show `visible:`) against the burndown and sends the CTO its next step; it forwards to the owner only what only a human can do.
- **No idle with work open**: a session that ends a turn while its chain has an open ticket arms a wake first (Claude CLI: `SendMessage` `notify_when_idle` on the session it waits on; Claude desktop has no idle notice, so the owner starts the CEO under `/loop` and the CEO sets `ScheduleWakeup` 1800s each turn as the fallback; a timer wake with nothing new ends silently). Woken by a silent child, it reads the child's transcript and resends the stalled step.
- **Per-ticket locks** (after OpenAI's Pando: serialize per ref, not per repo): `[loop] swe` goldfish run at once, never two on one ticket; branches are cut from `base` only (the gate refuses a stacked branch); a merge is compare-and-swap on `base` (the gate refuses a branch without the base tip).
- **Notes and stamps**: `[loop] notes` names a project file of facts the runbooks read after themselves; notes add facts and never override the protocol. Each runbook bigbang writes carries a stamp; an unedited one follows the template on the next `bigbang`, and each role rereads its runbook when the stamp changes.
- **Host tools**: Claude Code sessions (goldfish as subagents when the CTO's turn was message-woken), Codex `spawn_agent`, Cursor and Antigravity subagents. Pi and Zed run the light loop until their session tool is confirmed.

## Ledger: `.harness/sessions.jsonl`

Written only by `bigbang ledger`, one JSON row per call:

```json
{"ts": "2026-11-27T10:00:00Z", "op": "start", "role": "swe", "name": "swe-s5", "id": "<host session id>"}
{"ts": "2026-11-27T10:40:00Z", "op": "end", "name": "swe-s5", "sha": "e4f5a6b"}
{"ts": "2026-11-27T10:41:00Z", "op": "park", "name": "cto-1"}
```

- A name is **live** from its `start` until its `end` or `park`, unless its last row is older than `stale_hours`: then it is **stale** and no longer counts.
- `ledger start <role>` fails (exit 1, nothing written) while another live entry has that role and the role is `cto` or `swe`. Fix: `bigbang ledger end <name> <sha>` or `park <name>`.
- `end` requires a sha that `git cat-file -e` finds.
- The `loop` probe reports `live: cto-1, swe-s5` and fails on two live entries of one role (rows written by hand).

Ignored by git (`.gitignore` line added by `apply`): the ledger is per checkout.
