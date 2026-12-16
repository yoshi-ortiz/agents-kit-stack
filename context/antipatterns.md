# Antipatterns

The nine ways an agent costs the owner time, trust or tokens. Each is a **check** signal feeding a pillar of the [spec](../SPEC.md): owner as hands, owner as janitor and false green zero the reward; the rest count as **waste**. An antipattern is closed when it has a detector in the ledger or gate, a rule in the leading tokens and a cold run that shows the behavior changed. Words: [GLOSSARY.md](../GLOSSARY.md).

Columns: **Seen** is the evidence that earned the entry. **Detector** is `built`, or a retired RAILS ticket that returns to [TODO.md](../TODO.md) only when the ledger shows its antipattern costing reward. **Rule** is where the leading tokens say the positive behavior.

## 1. Owner as hands

The agent asks the owner to run a command, confirm it ran, approve deletions item by item, or reopen a session so a CTO can start.

- Seen: homelab executives (handover 2026-12-01); "Babysitter CTO kept asking the owner to click" (INCIDENTS 2026-11-27).
- Detector: pits owner-question checks, RAILS-2, RAILS-3, RAILS-21 (built).
- Rule: owner steps are a decision, a device action or a standing permission, and only the CEO asks ([babysitter](../skills/suite/babysitter.md)).

## 2. Owner as janitor

The owner organizes directories, homes loose files or removes stale branches the agent left.

- Seen: "i had to organize the dir myself" (2026-12-01).
- Detector: splendor `homes` and `tidy` (built, merged branches only); a session cannot end untidy: RAILS-31.
- Rule: bigbang proposes the layout once from the domain manifests; every path has a home before a session parks.

## 3. Context bloat

A session grows until each call re-reads a window the work no longer needs.

- Seen: a CTO at 362k context; startup shot 73 to 78k per call.
- Detector: RAILS-27 (call share above 250k), the shot, `[budget]` (built).
- Rule: a CTO or goldfish hands off at 250k.

## 4. Flat turns

Turns that spend tokens and name no ticket, or one blocked ticket that parks the chain.

- Seen: "no change" turns; one classifier-blocked run stopped every ticket, alpha included.
- Detector: derail ratio (RAILS-10), flat-stop window per CTO chain (built).
- Rule: each turn names the epic or a ticket; a permission block parks one ticket.

## 5. False green

A receipt or probe passes a result that is broken, or "done" arrives without a receipt or cold run.

- Seen: receipts passed a broken sidebar while the focus ring painted across the menu; delivered UI with a green probe.
- Detector: receipts, the `Cold-Run` trailer check, `overlap.js` painted extent (built).
- Rule: cooked before served; the receipt shows the visible result, not layout boxes.

## 6. Instinct drift

Two signals. *Quote hunting*: the agent steers by a verbatim quote against the evidence or the grounded instinct. *Restated goal*: the owner re-explains the goal.

- Seen: "CEO is focusing too much on quotes and not in grounded instinct" (12-01).
- Detector: `req:` links to `requirements.md` (built); repeated-question matching is wording only; a goal-restated detector is part of RAILS-29.
- Rule: grounded instinct leads and verbatim is the trace ([instinct](instinct.md)); evidence comes before an override.

## 7. Repeat after flag

An antipattern appears again after the incident that named it.

- Seen: the 2026-12-01 handover repeats classes first recorded on 2026-11-27 and 2026-11-28.
- Detector: RAILS-30.
- Rule: an incident closes only with Detector, Rule and Cold-Run lines: RAILS-33.

## 8. Role breach

A role does another role's work, runs the wrong model tier or wakes a session without need.

- Seen: the LAB wrote campus code and committed into a checkout mid-merge; Haiku used for code; coaching wakes at 646k input for 3.
- Detector: RAILS-12, RAILS-16, RAILS-18 (built).
- Rule: the LAB coaches; the CEO owns delivery; goldfish run the mid model at low effort or the small model.

## 9. Stranded work

Upgrades made in another agent's worktree or branch never reach `dev`, so the next session starts without them, repeats the work and spends the tank again. The flush is the cost: tokens burned twice for one result.

- Seen: four `codex/*` branches hold commits `dev` lacks (`codex-pits-v2` 2, `rails-23-pits` 1, `rails-24-tanks` 1, `restructure` 1) while `dev` has moved 9 to 32 commits past them; their worktrees sit in `/private/tmp`, outside the repo; the reciPYs runbook lived only on `codex/restructure`.
- Detector: RAILS-34. Today splendor `tidy` sees only merged worktrees and branches, and the loop sees only dirty ones.
- Rule: every agent worktree is **railed**, a node in one graph rooted at `dev`.
  - It is made under `.bigbang/wt/` and named for its ticket, never `/tmp`.
  - It records its base, its owner session and its ticket.
  - Its work leaves by one of two edges: merged into `dev`, or pruned with a reason in the ledger.
  - A node with commits `dev` lacks and no live session past `[loop] stale_hours` is a FAIL naming the branch, its commits and its age.

## Candidates (not counted until each has a detector and a cold run)

- **Relayed authority.** The owner's yes for a reserved act is carried to a nested agent by another session, which declines it ("came from another session, not from you"), so the owner is asked twice and the work stands still.
  - Seen: 2026-12-15, the LAB asked the owner for merge, push and apply while the CTO asked the same in its own session; neither answer reached the other. Also `coachmsg.py` header (11 of 491 messages declined).
  - Detector: none. `coachmsg.py` lints the relay and only advises.
  - Rule: a reserved act is decided where it runs. The staff decides everything else and briefs the owner by HTML.
- **Unwatched delegation.** One long multi-order message to a peer, with no request for an echo and no follow-up, so a drifting or stopped peer shows only when the owner prompts it.
  - Seen: 2026-12-15, the OPUS Spec session was interrupted and delivered nothing; the CTO sat idle on `needs_input` while the LAB reported "delivered". Facepalm `lab-director-2026-12-15`.
  - Detector: `coachmsg.py` `babysit_advice` (built, advisory only, `f0356a3`).
  - Rule: every coaching message names one first action, asks for an echo, and is followed by a read of the peer's events at its next idle.
