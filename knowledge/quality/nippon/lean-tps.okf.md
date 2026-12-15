---
type: Method
title: "Lean / TPS"
description: "Method, ideal, and proposed Mandatory Slack Gate."
status: draft
sources:
  - id: toyota
    title: "Toyota Motor Corporation. Toyota Production System."
    resource: "https://global.toyota/en/company/vision-and-philosophy/production-system/"
---

# Lean / TPS

## Ideal

Remove muda and synchronize replenishment with demand. Toyota describes Just-in-Time, minimum stock in advance, and jidoka to stop work on abnormalities.[^toyota]

## Failure mode

[Zero slack and brittle flow](../antipatterns/zero-slack.okf.md)

## Mandatory Slack Gate

Set a hard ceiling in the **80–85% band** as a proposed local starting policy. Define the window, workload mix, staffed capacity and machine capacity separately. Lock a protective buffer register for time, capacity, and critical stock. At the scheduling or change-approval step, hold increases in committed work or removals of buffers when the ceiling, queue-delay limit, or recovery reserve would be breached. Calibrate locally from delay and recovery evidence. The queueing result supplies no universal percentage or human safety threshold.

## Domain theory

[Flow and resilience](../theory/flow-and-resilience.okf.md).

## Bibliography

[^toyota]: [Toyota Motor Corporation. Toyota Production System.](https://global.toyota/en/company/vision-and-philosophy/production-system/) Toyota's account of jidoka, Andon, Just-in-Time, and the minimum parts stocked in advance.
