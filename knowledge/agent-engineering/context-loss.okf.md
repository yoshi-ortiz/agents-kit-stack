---
type: Reference
title: "Context loss in long agent work"
description: "Position effects, context rot and the common remedies."
status: draft
sources:
  - id: liu
    title: "Liu, N. F. et al. Lost in the Middle: How Language Models Use Long Contexts. TACL."
    resource: "https://arxiv.org/abs/2307.03172"
  - id: context
    title: "Anthropic (2025). Effective context engineering for AI agents."
    resource: "https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents"
  - id: harness
    title: "Anthropic (2025). Effective harnesses for long-running agents."
    resource: "https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents"
---

# Context loss in long agent work

Models used information worse when it sat in the middle of a long input.[^liu] That study does not examine agent sessions. Anthropic describes three remedies for long work: compaction, notes kept outside the window, and subagents that return short summaries.[^context] For work across sessions, it describes a progress file, a feature list with a pass field and git history, read at each start.[^harness]

Whether context length causes this LAB's derailing is a hypothesis. The test is in [the context lifecycle spec](../../context/context-lifecycle.md).

## Bibliography

[^liu]: [Liu et al., Lost in the Middle](https://arxiv.org/abs/2307.03172). Measured position effect, not session drift.
[^context]: [Anthropic, context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents). Vendor engineering guidance.
[^harness]: [Anthropic, long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents). Vendor engineering report.
