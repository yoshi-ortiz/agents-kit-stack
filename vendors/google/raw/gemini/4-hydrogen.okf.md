---
type: Model Spec
title: Gemini 4 Hydrogen
description: LAB mid/fast Gemini 4 model for responsive coding and tool execution.
tags: [google, gemini, v4, hydrogen, specs, biases]
status: stable
generated: { by: antigravity/gemini-4-hydrogen, at: 2026-12-14T16:55:00Z }
stale_after: 2027-03-14T00:00:00Z
sources:
  - id: google-vendor-doc
    resource: ../../../google.md
    title: Google vendor specs and biases
---

# Specs

- **LAB Role Tier:** Fast/Mid (`goldfish` / `Antigravity` execution).
- **Prompting:** Keep stable rules first and active frontier plus failing check last.

# Biases & Mitigations

- **Sycophancy & over-apologizing:** Blocked by `_check_golden_retriever` in [behavioral_outcomes.py](../../../../skills/fix/scripts/behavioral_outcomes.py).
- **Verbosity drift:** Offload long diagnostics via `_check_chat_brevity`.
