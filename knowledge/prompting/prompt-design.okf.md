---
type: Reference
title: "Prompt design strategies"
description: "Clear instructions, examples, context, decomposition and agent behavior."
status: draft
sources:
  - id: google
    title: "Google AI Studio. Prompt design strategies."
    resource: "https://aistudio.google.com/docs/prompting-strategies"
---

# Prompt design strategies

State the task, the input, the constraints and the response format. Give the context the model needs instead of assuming it has it. Break complex work into one prompt per instruction, chained steps or parallel parts that are aggregated. Iterate by changing phrasing. For Gemini 3, be direct and use one consistent delimiter style.[^google]

The guide recommends always including a few consistent examples, and warns that too many can overfit.[^google]

For agents, choose how thoroughly it analyzes, how far it keeps trying, how it adapts to new facts, and treat reads as lower risk than writes.[^google]

Read from [the local copy](prompt-design.kb.md), in parts.

## Bibliography

[^google]: [Google AI Studio, Prompt design strategies](https://aistudio.google.com/docs/prompting-strategies). Vendor guidance for Gemini; it says to test against observed responses.
