---
type: Reference
title: "BMAD Method v7"
description: "One ticket as the spec at each level; planning sized to stakes."
status: draft
sources:
  - id: docs
    title: "BMad Method documentation: How BMad Works."
    resource: "https://docs.bmad-method.org/"
  - id: repo
    title: "bmad-code-org. BMAD-METHOD README."
    resource: "https://github.com/bmad-code-org/BMAD-METHOD"
---

# BMAD Method v7

BMAD keeps decisions in one place, the ticket, so each new coding session builds from the same specification. Its four activities are Clarify, Plan, Build and verify, and Learn and adjust. They are not a sequence: work starts where its inputs are.[^docs]

- **Ticket tree:** initiative, epic, story, with an optional program. A story is one capability a person can verify end to end.
- **Build session:** one focused goal, about 500 changed lines without tests, started in a fresh chat.
- **Depth:** stakes and risk decide the planning; scope decides the number of stories.
- **Assumptions:** flagged in the ticket for a person to check.
- **Done:** a build stops at `built`; a person, or a session the person directs, marks it done.
- **Learn:** each finished epic gets a verdict and is closed; changes go back to Plan.

Roles: Mary clarifies, John plans, Sofia slices, Sally designs, Winston settles architecture, Amelia builds.[^docs] BMad Loop is described as a deterministic orchestrator; how it enforces that was not read.[^repo]

Read from [the local copy](bmad.spec.md). Pairs with [GSD Core](gsd.okf.md).

## Bibliography

[^docs]: [BMad documentation](https://docs.bmad-method.org/). First-party; no outcome evidence.
[^repo]: [BMAD-METHOD README](https://github.com/bmad-code-org/BMAD-METHOD). First-party description.
