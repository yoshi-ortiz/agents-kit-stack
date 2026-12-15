---
type: Model Spec
title: Gemini 4 Carbon
description: LAB mid-tier Gemini model for post-CTO CEO and low-effort goldfish tasks.
tags: [google, gemini, v4, carbon, specs, biases]
status: stable
generated: { by: antigravity/gemini-4-hydrogen, at: 2026-12-14T15:00:00Z }
stale_after: 2027-03-14T00:00:00Z
sources:
  - id: google-lab-spec
    resource: ../../../../skills/kit/specs/vendors/google.md
    title: LAB Google vendor spec
---

# Specs

- **LAB Role Tier:** Mid (`CEO` after `CTO` is live; `goldfish` at low effort).

# Biases & Mitigations

- **Cascading hallucination snowball:** Require file-read grounding before edits; block nonexistent file citations via `evidencegate.py`.
