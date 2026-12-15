---
type: Attested Computation
title: Behavioral outcomes gate check
description: Runs the agent-agnostic behavioral outcomes unit suite to attest all bias mitigations pass.
tags: [attestation, behavioral-outcomes, gates]
status: stable
runtime: python
parameters: []
executor:
  resource: ../../../skills/fix/scripts/behavioral_outcomes.py
  receipt: [command, exit_code, tests_run, result]
attester:
  resource: ../../../skills/fix/scripts/behavioral_outcomes_test.py
generated: { by: antigravity/gemini-4-hydrogen, at: 2026-12-14T13:32:00Z }
stale_after: 2027-03-14T00:00:00Z
sources:
  - id: behavioral-outcomes-impl
    resource: ../../../skills/fix/scripts/behavioral_outcomes.py
    title: Agent-agnostic behavioral outcomes module
---

# Computation

    python3 -m unittest skills/fix/scripts/behavioral_outcomes_test.py

Executes the deterministic behavioral outcomes suite against the current checkout.[^behavioral-outcomes-impl]

[^behavioral-outcomes-impl]: Agent-agnostic behavioral outcomes module
