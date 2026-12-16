---
type: Reference
title: "ADK graph and loop workflows"
description: "Fixed control flow in code, model judgment only inside nodes."
status: draft
sources:
  - id: docs
    title: "Agent Development Kit documentation."
    resource: "https://adk.dev/"
---

# ADK graph and loop workflows

ADK composes work as a graph of nodes and edges. A node is an agent, a tool or plain code. Router nodes choose branches, and a default route catches the rest. Each node's output is the next node's input. The documentation says long instructions become less reliable to follow, and that a graph defines the process in code.[^docs] It offers sequential, parallel and loop workflow agents, and dynamic workflows for loops and recursion.[^docs] The copy read names the loop agent; it does not describe its exit rule.

Pattern taken: the order of steps is code, not prose. No ADK dependency. Read from [the local copy](adk.spec.md).

## Bibliography

[^docs]: [Agent Development Kit](https://adk.dev/). First-party documentation; its reliability claim has no measurement in the copy read.
