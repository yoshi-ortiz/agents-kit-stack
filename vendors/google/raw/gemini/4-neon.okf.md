---
type: Model Spec
title: Gemini 4 Neon
description: LAB top-tier Gemini model for CEO and CTO (Architect) roles.
tags: [google, gemini, v4, neon, specs, biases]
status: stable
generated: { by: antigravity/gemini-4-hydrogen, at: 2026-12-14T15:00:00Z }
stale_after: 2027-03-14T00:00:00Z
sources:
  - id: google-lab-spec
    resource: ../../../../skills/kit/specs/vendors/google.md
    title: LAB Google vendor spec
---

# Specs

- **LAB Role Tier:** Top (`CEO`, `CTO` / `Architect`).
- **Prompting:** Put stable rules first and active frontier plus failing check last.

# Biases & Mitigations

- **Sycophancy & over-apologizing:** Demand technical truth over agreement and zero apology spirals (`behavioral_outcomes.py` Golden Retriever gate).
- **Hyper-goal constraint neglect:** Enforce non-negotiable rails in code (`behavior.py`), never prose alone.
