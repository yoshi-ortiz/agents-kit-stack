Status: proposed

# Spec Delta: Interoperable context for the agent-agnostic spec — 0preview

Extends [SPEC.md](v1.draft.md) and [non-negotiable 1 to 4](../AGENTS.md). It adds one thing the spec lacks: a rule for which context is portable, which is private, and a probe that proves a new agent inherits the portable part.

## Assumptions

1. The teaser is a design principle, not a protocol to implement. We adopt MCP, AGENTS.md, Agent Skills and Agent Plugins as they are and invent no format.
2. The six agents in [PACK.md](../skills/kit/PACK.md) stay the parity set; a seventh agent is added by one PACK.md row and must pass the same probe.
3. Waste ranks above Goliath: nothing here may add startup tokens to any agent.
4. Conversation history, memories and personalization stay private to each agent and are never copied between hosts.

## Objective

An owner adds or swaps an agent and it already knows the campus: its instructions, skills, plugins, MCP servers, specs, receipts and handoffs, with zero re-explaining and zero extra startup tokens. Success is a fresh agent that passes the same probe as the incumbent.

## Current behavior

- Instructions, skills and plugins are already one source with per-agent installs ([agents.md](../skills/kit/specs/agents.md), `packages.py`).
- Specs, receipts, learnings and handoffs are plain files in the repo, so any agent can read them, but nothing says they are portable context or checks that each agent finds them.
- Claude auto-memory lives under `~/.claude/projects/.../memory`; no rule says it stays private or what from it must be promoted into the repo.

## New behavior

Two classes, one table in context/README.md:

| Class | Members | Rule |
| --- | --- | --- |
| Portable | `AGENTS.md`, skills and plugins, MCP server list, `context/*.md`, `SPEC*.md`, receipts, handoffs, `learnings.md`, vendor rows | One canonical file in the repo. Per-agent copies are generated, never hand-edited. Loaded on demand, never at startup beyond the digest. |
| Private | transcripts, agent memory, personalization, tokens and keys, vendor system prompts | Never copied across agents. A fact in private memory the owner wants shared is promoted into a portable file by a committed change. |

A promotion step moves a durable fact from agent memory into `context/learnings.md` or the campus context, so a new agent gets it. Nothing moves the other way automatically.

## Commands

```
python3 determdinistic.py
python3 skills/kit/packages.py --verify   # per-agent installs match the canonical source (confirm flag name before implementing)
```

## Project structure

```
context/README.md   portable/private table and the promotion rule
skills/kit/PACK.md  the agent list; one row adds an agent
skills/kit/specs/agents.md  per-agent discovery matrix (already exists)
rail/evals/receipts/INTEROP-*/  one receipt per agent probe
```

## Testing strategy

One tagged test per ticket, `test_INTEROP_<n>_<behavior>`, beside `packages_test.py`. A green test on base plus a committed receipt makes a ticket live. Live probes for hosts the owner runs are receipts, not unit tests, and each names product, client and mode.

## Tickets (frontier only)

- INTEROP-1: `context/README.md` carries the portable/private table; a test fails when a listed portable file is missing or a private path is referenced by a portable file.
- INTEROP-2: a generated per-agent copy that differs from its canonical source fails `determdinistic.py` (extends the existing skill-match check to `AGENTS.md` and the MCP list).
- INTEROP-3: a probe: a fresh session of each agent answers three fixed campus questions from portable files alone, with startup tokens equal to the baseline. Receipt per agent.
- INTEROP-4: the promotion rule: a durable fact in agent memory reaches `learnings.md` through a committed change; a gate flags a repeated owner correction that exists only in private memory.

## Boundaries

- Always: reuse MCP, AGENTS.md, Agent Skills and Agent Plugins as they are; keep campus facts in the campus; one canonical source per fact.
- Ask first: adding a dependency; changing `AGENTS.md`, `guardrail.toml` or `skills/suite/*.md` (Owner-Approved trailer and a cooking record); registering new hooks.
- Never: copy transcripts or memory between agents; put secrets in a portable file; add startup tokens to any agent; write a new format where a standard exists.

## Success criteria

1. The portable/private table exists and INTEROP-1 is green on base.
2. A hand-edited per-agent copy fails INTEROP-2.
3. A newly added agent row in PACK.md passes INTEROP-3 with zero startup-token increase.
4. No private path appears in any portable file.

## Out of scope (deferred)

- A shared knowledge-base server for several agents: no standard yet, revisit when one lands.
- Syncing artifacts one agent creates into another's workspace: needs a format; the receipts folder covers the repo case.
- Cross-host memory sync: private by rule.

## Open questions

1. Does the owner want INTEROP-4 (memory promotion) in V1, or only the table and the two gates?
2. Which agents does the owner run live, so INTEROP-3 has real receipts? Codex, Cursor and Antigravity need the owner's sessions.
3. May `AGENTS.md` and the MCP list be generated from one source? That edit needs the owner's yes and a cooking record.
