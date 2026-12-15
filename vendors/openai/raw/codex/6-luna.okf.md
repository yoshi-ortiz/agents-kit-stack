---
type: Model Spec
title: Codex GPT-6 Luna
description: 272K small-tier Codex model for bounded boilerplate and CLI chores.
tags: [openai, codex, v6, luna, specs, biases]
status: stable
generated: { by: antigravity/gemini-4-hydrogen, at: 2026-12-14T15:00:00Z }
stale_after: 2027-03-14T00:00:00Z
sources:
  - id: openai-vendor-doc
    resource: ../../../openai.md
    title: OpenAI vendor specs and biases
---

# Specs

- **Context / Effort:** `gpt-6-luna` (272,000 / medium).
- **Prompting:** Small tier for repeatable CLI chores with exact output and a short check.

# Biases & Mitigations

- **Flat token burn:** Protected by `CodexAdapter` + `_check_flat_burn` in [behavioral_outcomes.py](../../../../skills/fix/scripts/behavioral_outcomes.py).
