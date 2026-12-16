# Thesis: babysit the artifacts and gates, not the persona's memory

Written 2026-12-16 from the local copies of [BMad](bmad.spec.md), [GSD](gsd.spec.md) (searched and read in parts), [ADK](adk.spec.md) and [EGM](egm.spec.md). The patterns are taken; no plugin or library is a dependency. Status: a hypothesis with a test, not a result.

## Claim

A persona derails when the goal, the next step or the check lives only in its context. Reminding it adds more context. Put each of the three outside it:

| What drifts | Where it must live | Pattern from |
| --- | --- | --- |
| The goal | A ticket the session reads first and trusts | BMad: the ticket is the spec |
| What the session can see | One goal, a fresh context, a handoff on disk | GSD |
| The order of steps | Code: nodes, routes and capped loops | ADK |
| The judgment of the draft | A reader who did not hear the conversation | EGM |

## Why the four fit

BMad keeps decisions in one place so later sessions need no transcript. It starts work where the inputs are, flags assumptions in writing, and lets only a person, or a session that person directs, mark a story done. It does not by itself keep a long build small.

GSD does: each executor gets a fresh 200k-token context, agent results go to disk before the orchestrator reads them, and a handoff restores position, blockers and pending human actions after a reset. It warns on context use: at 35% and 25% remaining, and in a health check at 60% and 70% used. These warnings are advisory. GSD also names four gate types (confirm, quality, safety, transition); safety stops are not bypassed by automatic mode, and some newer gate commands answer with a process exit code.

ADK adds that the process itself can be code. A router picks the branch, a default route catches the unknown case, and a model works only inside a node.

EGM adds the second pair of eyes: an Elephant with context drafts, Goldfish without it review, each stage writes a report and waits, and the person decides.

## Persona babysitting

A persona is a hat with a contract: what it reads, what it writes, who checks it, and when its loop ends.

| Persona | Reads | Writes | Checked by | Loop ends when |
| --- | --- | --- | --- | --- |
| LAB director | facepalm log, campus reports | gates and coaching with an echo request | the owner | the mistake has a gate |
| Manager | the owner's words | the Goliath and its done check | a role that reruns the command | the owner accepts |
| Architect (Elephant) | requirements, spec | tickets with a command each | a Goldfish review | the owner approves the design |
| Genius (executor) | one ticket | commit and receipt | the ticket's command | it passes, or the step cap |
| Genius (Goldfish) | the draft and its sources only | a findings file | the Architect | each finding is settled |

The babysitter's work is then three looks, in order:

1. **Did the artifact appear?** No file means no work, whatever the reply says.
2. **Did its check run?** Read the exit code, not the summary.
3. **Did the same mistake return?** If so the gate is missing or wrong; fix the gate, not the prompt.

A persona may be tailored with standing facts, team rules and startup hooks, as BMad's customization does. Such text guides; it does not enforce.

## What this LAB has and lacks

| Part | Here |
| --- | --- |
| Gates at the tool | Present for a few rules (`coverage.py gates`) |
| Fresh executor | Enforced for a Genius; the LAB and Architect sessions run long |
| Handoff and resume | Partial: a burn guard stops a reply; nothing writes or loads a handoff |
| Goldfish review of specs | Proposed |
| Order of steps in code | Lacking: the flow is a table in [context lifecycle](../../context/context-lifecycle.md) |
| Learning from derailing | `facepalm.py`, not yet tried live |

## Test that can refute it

Run one ticket twice: in a long session with reminders, and in a fresh session that reads only the ticket, with a Goldfish review and the gates. Record tokens per newly live ticket, repeated mistakes and owner interruptions. The thesis fails if the fresh run is no better. One pair is weak evidence.

## Limits

- The sources are first-party descriptions; none measures that its method reduces drift.
- [Lost in the Middle](https://arxiv.org/abs/2307.03172) measures position effects in long inputs, not persona derailing.
- The earlier brief is [bmad-gsd.draft.md](bmad-gsd.draft.md). It says the pages read show no tool enforcement by GSD; the full GSD reference shows some exit-code gates.
