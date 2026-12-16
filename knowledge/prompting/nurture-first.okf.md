---
type: Reference
title: "Nurture-First agent development"
description: "Experience is crystallized into skills, with a person validating."
status: draft
sources:
  - id: zhang
    title: "Zhang, L. Nurture-First Agent Development: Building Domain-Expert AI Agents Through Conversational Knowledge Crystallization. arXiv:2603.10808v1."
    resource: "https://arxiv.org/abs/2603.10808"
---

# Nurture-First agent development

The paper grows an agent through use instead of writing it all up front.[^zhang]

| Layer | Holds | Loaded |
| --- | --- | --- |
| Constitutional | identity, principles, indexes, not detail | every session |
| Skill | one task per unit, with references and scripts | on demand |
| Experiential | logs, cases, error patterns | searched |

Crystallization promotes repeated experience into skills, run on a schedule, a threshold such as behavioral drift, or an event. A person validates each promotion. A development workspace edits files; a daily workspace uses them.[^zhang]

For this LAB it matches facepalm to gate: experience in a log, promotion only after a check.

The author's case study is one user with no control group, and the author says it shows feasibility only.[^zhang] The claim that value never decreases rests on the assumption that each promotion is correct.

Read from [the local copy](expert-cristallization.spec.md), in parts.

## Bibliography

[^zhang]: [Zhang, arXiv:2603.10808](https://arxiv.org/abs/2603.10808). Preprint; read from a local copy, not checked at arXiv.
