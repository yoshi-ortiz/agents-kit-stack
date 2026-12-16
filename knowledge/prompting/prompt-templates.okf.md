---
type: Reference
title: "Prompt templates for agents"
description: "Templates that fix output shape, rules and approval points."
status: draft
sources:
  - id: zapier
    title: "Zapier. 16 AI prompt templates."
    resource: "https://zapier.com/blog/ai-prompt-templates/"
---

# Prompt templates for agents

The templates most useful to a harness:[^zapier]

| Template | Use |
| --- | --- |
| Standing instructions | Rules that hold on every run |
| Output schema | Output that feeds another step |
| Flipped interaction | The model asks until it has the requirements |
| Self-critique | Grade the draft against named criteria before showing it |
| Trigger and action | What an agent does on each event |
| Guardrail | Actions it never takes |
| Approval checkpoint | Stop after a stage until a person approves |

A guardrail or checkpoint written in a prompt is an instruction, not enforcement. A tool gate enforces.

Read from [the local copy](outputs.tip.md), in parts.

## Bibliography

[^zapier]: [Zapier, AI prompt templates](https://zapier.com/blog/ai-prompt-templates/). A vendor blog from the author's experience; no measurements.
