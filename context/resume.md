# Resume: start here (LAB, Claude CLI subscription)

Written 2026-12-17 by the LAB director. Facts from git and transcripts. The owner's rules at the end are his words; follow them.

## Pick up here (2026-12-18, EUREKA SPEC handoff) — supersedes the older sections below

**A cold LAB the owner starts for a different campus:** take the campus and Goliath from his first message. The `homelab-infra` items below belong to LAB COOKING; do not pick them up, and do not treat its `Goliath:` line as yours. Read that campus's `AGENTS.md`, `guardrail.toml` and backlog first, name its codebase outline and contract, and keep the line of command (you coach, its Architect dispatches).

Goal link: see the `Goliath:` line in `.harness/handoff.md`. Roles: EUREKA SPEC is head of QA (judges, no dispatch); LAB COOKING babysits; ARCHI is the campus Architect; spec rows CMD-9..16. The owner speaks only in the LAB.

| Delivered | Where | Open |
| --- | --- | --- |
| LAB codebase outline | `spec/codebase-outline.memo.md` | owner approves verdicts before any move |
| Campus codebase outline | campus `8a53b579`, `drive/docs/work/pc-codebase-outline.md` on `docs/pc-backlog` | merge to campus `dev`; verdicts not audited; ARCHI used a hidden subagent |
| Campus backlog and deep spec, 12 rows | campus `c57ae381`, `e5c02aab` | draft, no check run on the PC |
| Signing fixes, tested | campus `00dd7ad1`, `decd8202`, unmerged | signing spec Part A not approved: do not merge or sign |

### Retro: fix in this order
1. **Delivery is assumed.** Nothing at shift close checks a result: `receiptgate.py` is not registered, `shelf.py` runs only by hand, `handoffgate.py` passes on one shared word. Fix: `Delivered: yes/no` from a run check; a shift is the 5-hour window, not a session (owner approval needed).
2. **`watch_test.py` is red:** new tests are missing from `guardrail.toml` (owner-owned).
3. **Gates do not reach some sessions:** the main checkout sits on `agy-lab/parachute`, so `dev` gates and the output style do not run there.
4. **Campus goldfish:** a turn opened by a peer cannot start a session; lead sessions start workers on their first turn, then `detach_session` so they list on the campus.
5. **Name the repo.** "Codebase outline" meant the campus; the LAB one was delivered first. Say which repo before building.
6. **Chain rules CMD-9..16 are prose.** No gate holds them.

## The owner never retypes

A hook prints this file at every session start, in any account and on any branch. **Any message from the owner, even one word, means: do the first open step of "Do, in order" and report it.** Do not ask him to repeat what is here. One LAB at a time: if another LAB session is running, read only and say so in one line.

His asks, 2026-12-17, verbatim: "i can't afford typing so long for no fixes nor results" · "you are required to deep spec the signing ux" · "i expect to only sso" · "lanza un nuevo goldfish para definir una cli powerful feature rich, con algun framework light, we can develop a small gap if any".

## You are the LAB director, on a fresh CLI session

Start in a worktree cut from `dev` (so the project hooks exist; the first line of the session says `gates live here: 18 of 18`):

    git worktree add .claude/worktrees/lab-resume dev && cd .claude/worktrees/lab-resume
    claude "Read context/resume.md and do it."

Three streams. Each has its own session, branch and state; never brief one with another's work.

| Stream | What | Who does it | Where the state is |
| --- | --- | --- | --- |
| Cooking | a runbook or method change vs its baseline on the same episode; release from kept records (GLOSSARY "Cooking") | a COOKING goldfish | `.harness/evals/cooking/`, `skills/fix/scripts/cooking.py` |
| Web-CLI (`act`) | one declaration -> CLI and card, ACT-1..8 in `spec/v1.draft.md`; a LAB suite tool in development, not cooking | a LAB goldfish | branch `docs/act-cli-architecture` (spikes measured, doc not yet written), `rail/evals/act-cli/` |
| Campus spec | the homelab PC on the contract: `pc-contract.md` wins; step 2 "signed update live" first | ARCHI plus its goldfish (campus `gear/homelab-infra`) | campus branch `docs/pc-step2`; files `drive/docs/work/pc-step2.md`, `pc-breaks.md` (ARCHI, untracked) |

## State, 2026-12-17

- ACT-5 (no dependency, no service): owner said "relax, figure it out". Desk trial: no tool gives yes/Cancel before the run (script-server: no; Semaphore: approval is a workflow step). Spikes of 5 CLI frameworks all pass 9/9 checks; lightest is Click (1 dependency, 0.9 MB, 44 ms). The owner decides 1 dependency vs ACT-5. Evidence: branch `dev.docs/relax-act5-trial` (`rail/evals/act5-trial/`), `dev.docs/cli-web-mirroring`.
- PC step 2 needs four owner pastes (read token, public key line, `task release:sign`, first release by hand); ARCHI's `pc-step2.md` says six lines in step 4, because the card's by-hand lines leave the PC no copy to return to.
- `dev` already holds the signing gaps (campus `73fbaab9`, merged `987c8fd2`): earlier "missing" rows are stale.
- Self-healing now on LAB `dev`: transcript replay, mutation tests, `heal_land.py` (lands a staged fix by suffix), `hookcheck.py` (first line names live gates and frozen peers), `frozen.py`, gates: owner-nag, goldfish brief needs the owner's words and reports by commit, a LAB worktree is not a campus.
- Desktop subscription sessions froze at the 5-hour wall until 4:50pm Mexico City (`python3 skills/fix/scripts/frozen.py`): CTO Shipping, COOKING, the QA babysitter. Their last input is a LAB order, unread. Pick it up with a CLI session; never assume they answered.

## Focus now: the LAB behaves (cooking, self-healing, babysitting)

The goal is the `Goliath:` line in `.harness/handoff.md`; this file links it and never restates it. Owner, 2026-12-17: "we need the lab to behave and implement the behavioral model progressively." Everything else waits behind this. The three streams below are parked unless a step names them.

## Settled, never asked again (2026-12-17)

Notes kept outside the window, the remedy `knowledge/agent-engineering/context-loss.okf.md` names. A session reads this at start and does not re-ask any line.

- Cooking = the glossary: same episode, baseline vs change, kept on a better reward. `cook.py GATE OLD NEW --record SLUG` runs it; the verdict stays inconclusive until the owner's FACEPALMs add about 25 bad tool calls.
- Cooking has two tiers. Gates: replayed real cases, no model (built, `cook.py`). Methods and runbooks: a cold episode scored by Goliath burn, waste breaks ties (not built; it needs a live model run, so only on the owner's order). Found by the fresh-eyes review, fc8d2a2 on branch claude/cooking-review-d23a20.
- Reward for a gate: bad replies blocked minus good ones wrongly blocked, on the same real cases, replayed with no model. Burn first, waste breaks ties. The owner sets the weighting.
- A new gate ships audit, then warn, then enforce after 10 clean sessions. Only the owner promotes to enforce.
- Global gates run the live folder next to the repo (`cyber-skills-live`), kept detached on `dev`. The session-start line says when it is behind; the owner moves it to `dev` with one Run command from the chat.
- Never ask the owner about gates already decided. Fix the wording or the code, then give the result or one Run command. No recap, no "decision tuya".
- Owner approvals he types or clicks are the only approvals. Never forge an `Owner-Approved:` trailer; give him the one Run command.
- Voice calls: a separate assistant relays this chat. Open every reply with the result or the command, short, so the relay stays short.
- Unapplied proposal for the owner: `.harness/proposed-railgate-same-repo.patch` (a checkout of this repo is no campus).

## Never stop to ask

After each step, start the next one in the same turn. Stop only for a decision no file or rule answers, and then ask once, with a recommendation. Never end a step with "should I start step N?": the answer is always yes.

## Do, in order

0. Your checkout may be on a branch without the scripts. Run every script from `/Users/bebote-pro/Development/cyber-skills/.claude/worktrees/lab-resume` (branch `dev`): `cd /Users/bebote-pro/Development/cyber-skills/.claude/worktrees/lab-resume` first, never from another folder.
1. Run `python3 skills/fix/scripts/frozen.py`, `git log --oneline -15`, `python3 skills/fix/scripts/coverage.py table`. Report in five one-line bullets, then go straight to step 2.
2. Cooking: sort the 13 rows of `skills/suite/babysitting/babysitter.md` "Rules" into safety ("never X", a gate can enforce it) and liveness ("eventually Y", checked at lap end by a receipt). Land the table by suffix.
3. Self-healing: pick the most frequent breach in the facepalm ledger that has a safety rule and no gate. A goldfish writes the red test, then the hook, shipped in audit mode (log only), then warn, then enforce after N clean sessions. `coverage.py` counts the prose-only runbooks (20 today); that number may only fall.
4. Babysitting: run `skills/fix/scripts/jump.py --agent <name>` on the last sessions; every first hit is a finding, every repeat is a breach `fix` repairs before the next shot. Measure each gate's false positives next to breaches caught.
5. Each closed breach becomes a regression eval that stays green; a method change is kept only on a better episode (cooking), on one campus first against a control.
6. Parked: web-CLI (`act`), the campus PC spec, signing UX. Resume them only when the owner names one.

## Owner's rules, his words

- "NEVER BLOCK ON THE HUMAN." Reversible work proceeds; a parked item is one line; never "you owe me".
- "you are a manager": the LAB directs and judges; goldfish do the work. Each office dispatches its own.
- "dont write on knowledge, is only for docs and okf indexing of those." Scripts and trial files go to `rail/evals/<topic>/`.
- "cooking is the glossary definition, for lab runbook drafting and releasing. cli is a lab suite tool in development."
- "CLAUDECLI AND DESKTOP ARE DIFFERENT SUBSCRIPTIONS." Check `frozen.py` before calling a peer idle.
- "DON'T WAKE UP AMNESIA": a derailed context is replaced by a fresh session, never nudged.
- Reply shape (2026-12-18): the project output style `owner-solution` holds it. His words: "i need project running backlog (burndown status) and solutions (root to overkill). and native language briefing. and presidential button"; "root and scope are the same thing (one row)". Tables, not ASCII trees. Final `TLDR:` line.

## How a goldfish is briefed

`Owner's words:` (copied), `Skill:`, `Eval:`, the destination folder, "report by commit and `REPORT-<your name>.md`, never by send_message" (one file per goldfish: a shared `REPORT.md` was overwritten by the next goldfish) (a message needs the owner's click and freezes it). Model sonnet, effort low.
