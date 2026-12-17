# Resume: start here (LAB, Claude CLI subscription)

Written 2026-12-17 by the LAB director. Facts from git and transcripts. The owner's rules at the end are his words; follow them.

## The owner never retypes

A hook prints this file at every session start, in any account and on any branch. **Any message from the owner, even one word, means: do the first open step of "Do, in order" and report it.** Do not ask him to repeat what is here. One LAB at a time: if another LAB session is running, read only and say so in one line.

His asks, 2026-12-17, verbatim: "i can't afford typing so long for no fixes nor results" · "you are required to deep spec the signing ux" · "i expect to only sso" · "lanza un nuevo goldfish para definir una cli powerful feature rich, con algun framework light, we can develop a small gap if any".

## You are the LAB director, on a fresh CLI session

Start in a worktree cut from `dev` (so the project hooks exist; the first line of the session says `gates live here: 18 of 18`):

    git worktree add .claude/worktrees/lab-resume dev && cd .claude/worktrees/lab-resume
    claude "Read docs/resume.md and do it."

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

## Do, in order

1. Run `python3 skills/fix/scripts/frozen.py`, `git log --oneline -15`, `git branch --list 'docs/*' 'fix/*' 'dev.docs/*'`.
2. Read the three streams' branches (pull, not push). Judge each report: VERIFIED, NOT VERIFIED, INCONCLUSIVE.
3. Cooking: a goldfish lists runbook and method changes on `dev` since 2026-12-15 with no cooking record, runs the first, writes its record, drafts the release note from kept records.
4. Web-CLI: a goldfish finishes `spec/act-cli.architecture.draft.md` from the measured table and lands it by suffix; the live card and signing adapters stay estimates until built.
5. Campus: babysit ARCHI by message (it spawns goldfish only on a go the owner types in its own session; it has no start_session tool, so it works inline until then). Check its commit, not its message.
6. Implement what is spec-ready under the contract, campus first: Part A (sign the exact sha, STEP/RESULT output, lock) as red tests on `dev` tip, then the build; the owner's four PC pastes are his clicks.

## Owner's rules, his words

- "NEVER BLOCK ON THE HUMAN." Reversible work proceeds; a parked item is one line; never "you owe me".
- "you are a manager": the LAB directs and judges; goldfish do the work. Each office dispatches its own.
- "dont write on knowledge, is only for docs and okf indexing of those." Scripts and trial files go to `rail/evals/<topic>/`.
- "cooking is the glossary definition, for lab runbook drafting and releasing. cli is a lab suite tool in development."
- "CLAUDECLI AND DESKTOP ARE DIFFERENT SUBSCRIPTIONS." Check `frozen.py` before calling a peer idle.
- "DON'T WAKE UP AMNESIA": a derailed context is replaced by a fresh session, never nudged.
- Talk in short Spanish, emoji bullets, ASCII tree with `#` comments, final `TLDR:` line. No long text.

## How a goldfish is briefed

`Owner's words:` (copied), `Skill:`, `Eval:`, the destination folder, "report by commit and REPORT.md, never by send_message" (a message needs the owner's click and freezes it). Model sonnet, effort low.
