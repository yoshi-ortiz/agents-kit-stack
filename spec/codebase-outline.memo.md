---
title: "LAB codebase outline: what stays, what is junk"
date: 2026-12-18
status: proposed
---

# LAB codebase outline

Observed with `git ls-files` on `dev`: 842 tracked files, 30 worktrees, 51 branches (13 not in `dev`). Nothing was moved or deleted. Flow: observe (this table), then project (the owner approves a verdict), then implement.

```csv
entry,files,what it is,verdict
`skills/`,403,"the product: suite 191, fix 137, kit 60, the flow steps",keep; fix/ is the pit crew and the largest to thin
`.harness/`,238,"runtime state: evals, gates, handoff",clean: much is history
`releases/`,49,"president-approved deliveries",keep
`knowledge/`,46,"third-party and OKF knowledge",keep
`bugs/`,21,"health reports and incidents",clean: generated reports
`vendors/`,20,"vendor behaviors and docs",keep
`draft/`,17,"slop by AGENTS.md",remove after facts are recovered
`spec/`,10,"requirements, ADRs, briefs",keep
`.claude/`,5,"settings, rules, output style",keep
`rail/`,4,"eval evidence",keep
`.agents/`,3,"agent links",keep
`instincts/`,2,"owner instincts",keep
`.codex/`,2,"codex settings",keep
`context/`,1,"session start: resume.md",keep
`design/`,1,"design corpus readme",keep
`docs/`,1,"third-party source docs only",keep
`.gitignore`,1,"ignore list",keep
`AGENTS.md`,1,"the harness core",keep
`CLAUDE.md`,1,"imports AGENTS.md",keep
`GEMINI.md`,1,"host entry file",keep
`README.md`,1,"readme",keep
`CHANGELOG.md`,1,"changelog",keep
`GOAL.md`,1,"the root goal",keep
`GLOSSARY.md`,1,"the words",keep
`INCIDENTS.md`,1,"breaches",keep
`HALLUCINATIONS.md`,1,"recorded hallucinations",keep
`guardrail.toml`,1,"owner-owned project manifest",keep
`determdinistic.py`,1,"root gates",keep
`ontology.py`,1,"runbook view, not implemented per the owner",decide: finish or remove
`runbooks.command`,1,"launcher",decide
`decisions.tsv`,1,"agent decision rows",merge into ADRs or keep
`REPORT.md`,1,"goldfish report at the root",remove
`REPORT-genius-architecture.md`,1,"goldfish report at the root",move under rail/evals
`REPORT-cooking-pretooluse.md`,1,"goldfish report at the root",move under rail/evals
`.mcp.json`,1,"MCP server settings",keep
```
