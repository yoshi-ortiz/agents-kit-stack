---
type: Reference
title: "Elephant-Goldfish Model"
description: "Draft with context, review with fresh eyes, the owner approves."
status: draft
sources:
  - id: readme
    title: "google/elephant-goldfish-model README."
    resource: "https://github.com/google/elephant-goldfish-model"
---

# Elephant-Goldfish Model

The Elephant holds the project context and drafts the specification. Goldfish reviewers read the draft and its sources without the earlier conversation, to expose unstated assumptions. The person makes the trade-offs and approves before implementation. Review runs in stages, each writes a report file and waits. A drift report compares documents with the code. A review does not replace tests.[^readme]

It adds the review step that [BMAD](bmad.okf.md) and [GSD](gsd.okf.md) leave to the author. Pattern taken: a fresh reader, a report file per stage, approval by the owner. No plugin dependency. Read from [the README copy](egm.spec.md).

## Bibliography

[^readme]: [google/elephant-goldfish-model](https://github.com/google/elephant-goldfish-model). Read from a local README copy; its one worked example is the maintainers' own. Not an officially supported Google product.
