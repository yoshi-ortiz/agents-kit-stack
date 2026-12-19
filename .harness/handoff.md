# Handoff: any agent picks up here

Written 2026-12-17 by the LAB (desktop session 1d0de25d). Facts from git, receipts and session reports. No session transcript is needed.

## LAB COOKING close (2026-12-18, session 13aa8205)

Campus = `gear/homelab-infra`. Facts from this session; items marked unverified were not checked.

| Campus item | State |
| --- | --- |
| Codebase outline | `8a53b579` on `docs/pc-backlog`, 43 top-level entries present; verdicts not audited |
| Docs merge into campus `dev` | asked of ARCHI (`local_e29aadf6`) on the owner's "commit to dev" relayed by Head QA; result unverified |
| Signing code | the owner typed the row 9 approval in ARCHI's chat at 21:58Z; `dev` took `161c4d56` (sign-seen) and `796b154d` (Part A). Older "unmerged, not approved" lines are stale; confirm with ARCHI |
| Deep spec, 12 rows | draft; no check run on the PC |
| Touch ID alerts give no reason | asked of ARCHI, not built; the process raising them not found |
| Helpers on the campus sidebar | proven: a fresh Architect session starts its own two, then is detached to top level |

ARCHI's next step: report the docs merge commit and which signing commits are in `dev`, on whose words. Then the Touch ID notice test through `cpu/platform/scripts/pc-ssh.sh`.

Retro, environment fixes by severity:
1. No check that a delivery landed: `notify_when_idle` is refused for these peers, so a babysitter must set its own background wait.
2. A rail gate now blocks the LAB's read-only git in the campus, so it cannot verify what it coached. Allow reads.
3. A peer relay of an approval reads as hearsay or goes stale; the campus should record the owner's approval in a file.
4. Briefings used row numbers; say what the thing does for him first.
Facepalms: nine logged with `facepalm.py log`; eight have no gate.

## One goal now (2026-12-17, context limit)

Goliath: 2026-12-18 a clean, clear context and codebase to burn down the homelab PC architecture contract and deep spec it (owner's words; the one line every session and `context/resume.md` points at)

**The PC is migrated to the contract** (owner: "fix this first"), and you babysit CTO Shipping (desktop session `local_5d161dc2-aae9-4784-b864-96e906a234ed`) by message until it is. Everything else waits.

- Done on the PC, by the owner: 190 GB freed; root disk 84%; step 1 (guests blocked, plain root keys out, SSH passwords off; `ssh refri-pc` uses Touch ID); homelab certificate installed.
- Open step: CTO Shipping owes the signing UX spec (no code) in the campus `drive/docs/specs/`. Read it, give it to him in few lines.
- Next on the PC, each on his click (`pc.md`): read token made on the PC from the web console; `task release:sign` (card); move the PC to the first tag; backups on the USB disk (not yet seen by the PC).
- Later: SSO for Proxmox (keep root as break-glass); clean shutdown with notice; the LAB's `ACT-1..8` (`spec/v1.draft.md`), spec only until he says code.
- He talks by voice too: answer short, do not interrupt, do not prototype when he asked for a spec.

Branches with work not yet in `dev` (one line each, rewritten at session close): `.harness/handoff-branches.md`.

## The LAB (start here if you were asked to pick up the LAB)

You are the LAB director in `cyber-skills`, branch `dev`, not pushed. The LAB's only focus is **self-healing**: when the owner facepalms, a test and a gate stop the same mistake from returning. You coach campus CTOs by message; you do not write in a campus.

Run these first:

    git log --oneline -20
    python3 skills/fix/scripts/replay.py          # facepalm classes: total, caught, missed, returned
    python3 skills/fix/scripts/coverage.py gates  # each rule and whether its hook is registered

Built 2026-12-16/17 (tests green except the one old failure below):

| Gate | Stops |
| --- | --- |
| `askgate.py` | asking again after his order; handing him staff errands; a progress brief with no tree or table |
| `tankgate.py` / `railgate.py` | a CTO using hidden subagents (also from a terminal); a CTO typing code with no goldfish; a goldfish brief with no `Skill:` and `Eval:` |
| `babysitgate.py` | the LAB ordering nesting or a card |

Open LAB work, in order:

0. Owner, 2026-12-17: one declaration per action that runs as a CLI and as a web card, cooked in the LAB, then passed to the campus (ship and sign, shut down, connect). Start from `runbooks.py` and the campus release card. Spec first; not built.
1. `replay.py` only counts which facepalm rows carry a gate label. It does not run the gates on the real transcripts, so no number proves a mistake stopped returning. Build that: red test first.
2. Require this handoff before a session ends (the amnesia cure). A change to `AGENTS.md` or a runbook needs a cooking record (`skills/fix/scripts/cooking.py`).
3. `replay_test.py` is not listed in `guardrail.toml` (the one failing suite test, `REF_21`); his file, needs his yes.
4. `receiptgate.py` blocks a campus report of a repo test because it wants a screenshot.

## Campus state

| Stream | State | Where |
| --- | --- | --- |
| Shipping (priority) | signed path built, stub tests only, never run on the PC; **do not sign yet** | campus `dev`: `drive/docs/specs/pc.md`, `change-and-deploy.md` |
| PC read | done, read-only, raw logs | campus `receipts/pc-read-2026-12-17/` |
| Disk (urgent) | thin pool 701/794 GiB, root disk 11 GiB left; ranked free-up list ready in `pc.md#freeing-space` (dev 07a2bb74), nothing deleted | campus |
| Signing blocker | PC `origin` is GitHub, `task release:sign` pushes to Gitea | `pc.md` |
| GPU | parked; fixes on `dev`, nothing on the PC; `fix/gpu-menu` WIP unmerged | `drive/docs/specs/gpu-service.md` |
| LAB self-healing | gates on `dev`, unpushed; suite has one old failure | `skills/fix/scripts/` |

Campus = `/Users/bebote-pro/Development/gear/homelab-infra`. The LAB coaches its CTOs and does not write there.

## Next, in order

1. Run the safe lines of `pc.md#freeing-space` (container trim, host caches) on the owner's yes; the rest one line at a time.
2. Repoint the PC's `origin` to Gitea (PC change: owner's typed yes).
3. Only then the first signed release (`pc.md`, ordered steps).
4. LAB: make this handoff a gate (a session with commits or a campus order ends with it fresh), test first.
5. LAB: register `skills/fix/scripts/replay_test.py` in `guardrail.toml` (owner-owned, needs his yes). `replay.py` counts labels, it does not run the gates.

## Owner's rules, from today

Buddy, not president. Short, emoji bullets, ASCII trees with `#` comments for progress. No errands about campus sessions: the LAB is the next line of command. Context before a decision. Contract `pc-contract.md` wins. Delivered is only what he accepts.

## Known limits

- The app starts a goldfish from a peer-opened turn only with the owner's click.
- Not read by anyone: `session_013EJFuAtFbPNeEEw2gM3eJb`, `session_013EJFuBJLvbU7FpStF8cgJV` (no local transcript). Treat their work as lost unless git shows it.
- A stale Codex worktree (`~/.codex/worktrees/4660`) has 27 uncommitted changes: do not delete.

## Pick up with

In a terminal or any agent, from `/Users/bebote-pro/Development/cyber-skills`:

    Read .harness/handoff.md. You are the LAB. Run its three commands, then start open LAB work 1.
Shift 13aa8205: missing
Shift b5d9410b: missing
Shift 489f2800: missing
Shift ffb65976: missing
