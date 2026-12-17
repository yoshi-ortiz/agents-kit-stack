# Handoff: any agent picks up here

Written 2026-12-17 by the LAB (desktop session 1d0de25d). Facts from git, receipts and session reports. No session transcript is needed.

## State

| Stream | State | Where |
| --- | --- | --- |
| Shipping (priority) | signed path built, stub tests only, never run on the PC; **do not sign yet** | campus `dev`: `drive/docs/specs/pc.md`, `change-and-deploy.md` |
| PC read | done, read-only, raw logs | campus `receipts/pc-read-2026-12-17/` |
| Disk (urgent) | thin pool 701/794 GiB, root disk 11 GiB left; CTO Shipping asked for a free-up list, no delete | campus |
| Signing blocker | PC `origin` is GitHub, `task release:sign` pushes to Gitea | `pc.md` |
| GPU | parked; fixes on `dev`, nothing on the PC; `fix/gpu-menu` WIP unmerged | `drive/docs/specs/gpu-service.md` |
| LAB self-healing | gates on `dev`, unpushed; suite has one old failure | `skills/fix/scripts/` |

Campus = `/Users/bebote-pro/Development/gear/homelab-infra`. The LAB coaches its CTOs and does not write there.

## Next, in order

1. Read the CTO Shipping disk list; bring the owner the safe deletions as exact commands.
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

`Read .harness/handoff.md and continue the first open step.`
