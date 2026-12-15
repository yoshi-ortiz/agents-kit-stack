---
type: Reference
title: "Gated Japanese quality methods"
description: "Overview of the five structural gates and three invariants."
status: draft
sources:
  - id: meadows
    title: "Meadows, Donella H. (1999). Leverage Points: Places to Intervene in a System."
    resource: "https://donellameadows.org/archives/leverage-points-places-to-intervene-in-a-system/"
---

# Gated Japanese quality methods

## Thesis

A quality program becomes extractive when output gains get rewarded and adverse feedback about slack, truthfulness, or autonomy cannot pause the next decision. A hard structural gate gives that feedback consequences. Meadows explains how feedback, rules, and system goals shape outcomes.[^meadows] See the [Lean field study](antipatterns/zero-slack.okf.md) and the [Daihatsu investigation](antipatterns/metric-chasing.okf.md) for documented failure mechanisms. Each gate below is proposed policy with evidence required before adoption.

## Gated architecture index

| Method | Antipattern | Proposed structural gate |
| --- | --- | --- |
| [Kaizen](nippon/kaizen.okf.md) | [Unpaid optimization and moving goalposts](antipatterns/unpaid-optimization.okf.md) | Reciprocity Gate |
| [Lean / TPS](nippon/lean-tps.okf.md) | [Zero slack and brittle flow](antipatterns/zero-slack.okf.md) | Mandatory Slack Gate |
| [5S](nippon/5s.okf.md) | [Performative 5S](antipatterns/performative-5s.okf.md) | Local-Utility Gate |
| [Quality Circles / TQM](nippon/quality-circles-tqm.okf.md) | [Coercive voluntarism and suppressed dissent](antipatterns/coercive-voluntarism.okf.md) | Paid-Dissent Gate |
| [Hoshin Kanri](nippon/hoshin-kanri.okf.md) | [Metric chasing and diffused accountability](antipatterns/metric-chasing.okf.md) | Counter-Metric & Single-Owner Gate |

## Three invariants

1. **Keep the tool bound to the social contract.** Record paid time, local decision rights, and who receives the gain before collecting performance data. Put protections against gain-driven job cuts and workload escalation into that agreement. [Sociotechnical work design](theory/work-design.okf.md) and [Toyota's labor declaration](nippon/kaizen.okf.md) ground the rationale.
2. **Measure the system.** Use quality data to find queues, defects, rework, and broken operating conditions. Block punitive individual rankings. Sample the work to check the metrics. Target pressure can distort reporting. [Metrics and decision accountability](theory/metrics-and-accountability.okf.md) explains the mechanism and evidence limits.
3. **Protect Andon.** Allow anyone exposed to the process to stop work on a credible abnormality and receive help. Acknowledge the report, protect the reporter, and require a recovery check before restart. [Toyota's TPS](nippon/lean-tps.okf.md) describes the signal and stop mechanism. Protection and restart evidence are proposed governance requirements.

## Bibliography literacy

Sources were consulted on 2026-12-14. Open the [domain theory index](theory/index.md) for the annotated bibliography, evidence limits, and methods that rely on each theory. Implementation guidance describes a practice. A field study establishes what happened in its setting. Models make predictions under specified assumptions. Decide whether a proposed gate works using the local acceptance evidence. Within a note, footnote IDs resolve to the source entries in its OKF frontmatter.

## Bibliography

[^meadows]: [Meadows, Donella H. (1999). Leverage Points: Places to Intervene in a System.](https://donellameadows.org/archives/leverage-points-places-to-intervene-in-a-system/) Systems essay on buffers, feedback, rules, and goals.
