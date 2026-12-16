# BMAD and GSD as complements, checked against industry sources

Read 2026-12-16. Inputs: [the unverified bibliography](bmad-gsd.memo.md) and the owner's summary of IBM Technology's "BMAD vs. GSD" video (the video itself was not fetched). Pages were read once through a fetch agent; long pages only partly.

## Verdict

BMAD and GSD fix different halves of drift. BMAD fixes **what to build** (a shared spec before code). GSD fixes **what the agent can still see** during the build (state on disk, fresh context per task). Use both, sized to the change.

"Dementia is context rot" is a hypothesis for this LAB, not a finding: no experiment here compared a fresh context with a long one.

## The complement

| Stage | Takes from | Artifact | Source |
| --- | --- | --- | --- |
| Triage: small change or full planning | BMAD | Fast Lane or Full Depth | [docs](https://docs.bmad-method.org/) |
| Decide what to build, slice into tickets | BMAD | the ticket is the spec | [repo](https://github.com/bmad-code-org/BMAD-METHOD) |
| Carry state across sessions | GSD | `STATE.md`, `CONTEXT.md` | [gsd-core](https://github.com/open-gsd/gsd-core) |
| Execute each task in a fresh context | GSD | one clean subagent per executor | [gsd-core](https://github.com/open-gsd/gsd-core) |
| Verify, then ship | both | verify step, fix plans | both repos |

## What the industry commonly does

| Practice | Who documents it |
| --- | --- |
| Spec files before code (requirements, design, tasks) | [Spec Kit](https://github.com/github/spec-kit), [Kiro](https://kiro.dev/docs/specs/), BMAD |
| Notes or progress file outside the context window | [Anthropic context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents), [Anthropic harnesses](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents), GSD |
| Each session starts fresh and reads progress file, git log and a feature list with a `passes` field | [Anthropic harnesses](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) |
| Compaction, and subagents that return short summaries | [Anthropic context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) |
| Approval gates between planning phases | [Kiro](https://kiro.dev/docs/specs/) (not in Quick Spec) |
| One plain instruction file per repo | [AGENTS.md](https://agents.md/) |
| Deterministic block of a tool call or a stop | [Claude Code hooks](https://code.claude.com/docs/en/hooks-guide) |

On the pages read, only the hooks guide documents tool-enforced checks. BMAD, GSD, Spec Kit, Kiro and AGENTS.md describe verification but show no enforcement. That is absence on those pages, not proof the tools have none.

## What it means for this LAB

| Practice | Here today |
| --- | --- |
| Tool-level gates | Present (`coverage.py gates`). |
| Spec rows tied to tickets and commands | Built, not enabled on the campus. |
| Fresh context per ticket | Ruled for Genius sessions. The LAB session itself is never reset. |
| State file read at session start | `TODO.md` exists. Not checked whether it carries live state or whether any hook loads it. |
| Learning from a mistake | `facepalm.py`, built 2026-12-16, not yet tried live. |

Recommended next step: a session-start hook that loads a short state file, and a handoff to a fresh session at a context limit. Measure it with one cooking record (same episode, long session against fresh) before keeping it.

## Checks on the bibliography

- Confirmed at source: BMAD v7, the `bmad` Chief of Staff, Sofia as Product Owner, BMad Loop, Fast Lane and Full Depth, the [open-gsd/gsd-core](https://github.com/open-gsd/gsd-core) repo, `STATE.md` and `CONTEXT.md`, 200k-token executors.
- Confirmed: [Lost in the Middle](https://arxiv.org/abs/2307.03172), Liu et al., accepted to TACL. It shows position effects in long inputs; it does not study agent sessions or "context rot" by that name.
- Not confirmed: that gsd-core succeeds `gsd-build/get-shit-done`. The page does not name it.
- Not checked: the other citations. The mappings from papers to BMAD or GSD steps are the memo's own reading; none was seen in BMAD or GSD docs.
