---
type: Reference
title: "GSD Core"
description: "Fresh contexts, state on disk and gates that say when they could not look."
status: draft
sources:
  - id: features
    title: "open-gsd. GSD Feature Reference."
    resource: "https://github.com/open-gsd/gsd-core/blob/main/docs/FEATURES.md"
  - id: repo
    title: "open-gsd. gsd-core README."
    resource: "https://github.com/open-gsd/gsd-core"
---

# GSD Core

GSD repeats Discuss, Plan, Execute, Verify and Ship for each phase.[^repo] Read from [the local copy](gsd.spec.md), searched and read in parts.[^features]

## Context

- Every agent gets a fresh context window; orchestrators stay thin; agent results are written to disk before use.
- A monitor warns at 35% and 25% of context remaining, and a health check at 60% and 70% used. The warnings are advisory.
- Pause writes a handoff per session or role; resume surfaces blockers and pending human actions first.

## State and drift

- `.planning/state.json` is a versioned, derived snapshot written at each step boundary; readers never write it.
- A drift gate warns, or blocks if configured, when a plan would reuse research or a spec older than a later decision.

## Gates

- Four gate types: confirm, quality, safety and transition. Automatic mode never bypasses a safety stop.
- A plan states how its verify command fails; a deterministic probe checks that the statement is present, and the plan check blocks on it.
- Gate evidence is `found`, `none` or `unreadable`. An unreadable input is never passed as empty: status-mode verbs exit 0, 1, 66 or 69, and a blocking `check` verb still exits 0 with its verdict.
- Each enforcement hook declares whether it fails open or closed.

## Cost

A Claude Code advisor is inherited by every spawned agent, and each call re-sends that agent's transcript uncached; GSD prints one line saying so.

## What this LAB can take

| Pattern | Why |
| --- | --- |
| State how the command fails | A check that cannot fail proves nothing |
| `unreadable` is not `none` | Our hooks allow on a read error, so a blind gate looks like a pass |
| Block a plan older than a decision | The owner's newest words outrank an earlier spec |

These are proposals; none is built here. Pairs with [BMAD](bmad.okf.md).

## Bibliography

[^features]: [GSD Feature Reference](https://github.com/open-gsd/gsd-core/blob/main/docs/FEATURES.md). First-party requirements; no behavior was run or measured.
[^repo]: [gsd-core README](https://github.com/open-gsd/gsd-core). First-party description.
