# Root Context Economy

Minimizing always-loaded startup tokens in `AGENTS.md`, `CLAUDE.md`, and `GEMINI.md` eliminates **waste** (tokens spent without moving a **Goliath**) while preserving high-reliability behavior and **kaizen** across every **campus**. Every rule or skill outside the minimal root loads on demand via progressive disclosure or deterministic gates.

## 1. Startup Budgets & Limits by Harness

| Harness / Spec | Always-Loaded Root | Size / Line Limits | Lazy / Conditional Mechanism | Primary Source |
| --- | --- | --- | --- | --- |
| **Claude Code** | `CLAUDE.md` (reads `AGENTS.md` only if `CLAUDE.md` absent, v2.1.277+); first 200 lines / 25 KB of `MEMORY.md` | `< 200` lines recommended per file; `MEMORY.md` truncated at 200 lines / 25 KB | `@path` imports; `.claude/rules/*.md` with `paths:` globs; `disable-model-invocation: true` on skills | [code.claude.com/docs/en/memory](https://code.claude.com/docs/en/memory), [code.claude.com/docs/en/skills](https://code.claude.com/docs/en/skills), [vendors/anthropic.md](../vendors/anthropic.md) |
| **OpenAI Codex** | Global + repo chain of `AGENTS.md` (`AGENTS.override.md` wins per dir) | `32 KiB` default total chain (`project_doc_max_bytes`) | `.agents/skills/` (`$` mention); `policy.allow_implicit_invocation: false` in `agents/openai.yaml` | [learn.chatgpt.com/docs/agent-configuration/agents-md](https://learn.chatgpt.com/docs/agent-configuration/agents-md), [vendors/openai.md](../vendors/openai.md) |
| **Google Antigravity** | `AGENTS.md`, `GEMINI.md` up to repo root; `.agents/rules/*.md` with `trigger: always_on` | Keep behavioral digest inline (does not follow Markdown links) | `.agents/rules/*.md` (`glob`, `model_decision`, `manual`); `.agents/skills/` (`disable-model-invocation: true`) | [antigravity.google/docs/rules.md](https://antigravity.google/docs/rules.md), [antigravity.google/docs/skills.md](https://antigravity.google/docs/skills.md), [skills/kit/specs/vendors/google.md](../skills/kit/specs/vendors/google.md) |
| **Agent Skills Spec** | Skill YAML frontmatter (`name` + `description`) | `name` <= 64 chars, `description` <= 1,024 chars (~30–100 tok); body `< 500` lines / `< 5,000` tok | 3-stage progressive disclosure: metadata -> `SKILL.md` body -> `scripts/`, `references/`, `assets/` | [agentskills.io](https://agentskills.io) |
| **`cyber-skills` (LAB)** | `AGENTS.md` (via 1-line `@AGENTS.md` shims in `CLAUDE.md`, `GEMINI.md`) | `AGENTS.md` <= 60 lines; core `SKILL.md` <= 60 lines; `PACK.md` <= 30 lines; `depth <= 3` | Explicit-only catalog (`0` startup tok); `SKILL.md` router -> `runbooks/`; `context.py` gate | [guardrail.toml](../guardrail.toml), [CLAUDE.md](../CLAUDE.md), [GEMINI.md](../GEMINI.md) |

## 2. Proven Architectural Patterns

1. **Single Canonical Root + One-Line `@`-Shims**
   - Keep `AGENTS.md` as the single canonical root file and set `CLAUDE.md` and `GEMINI.md` to `@AGENTS.md` (`1` line each).
   - **Why:** Prevents multi-file drift and ensures Claude Code (which skips `AGENTS.md` when `CLAUDE.md` exists) loads the canonical digest first ([CLAUDE.md](../CLAUDE.md), [GEMINI.md](../GEMINI.md), [vendors/anthropic.md](../vendors/anthropic.md)).

2. **Three-Stage Progressive Disclosure (`SKILL.md` Router + Runbooks)**
   - **Stage 1 (Discovery, always loaded):** Only `name` and `description` frontmatter (~30–100 tokens) load at startup ([agentskills.io](https://agentskills.io)).
   - **Stage 2 (Activation, on match):** `SKILL.md` acts as a thin router (`intent -> runbook id`), kept `< 60` lines in LAB (`< 500` lines / `< 5,000` tokens in spec) ([skills/kit/specs/skills.md](../skills/kit/specs/skills.md), [guardrail.toml](../guardrail.toml)).
   - **Stage 3 (Execution, on demand):** Heavy procedures live in `runbooks/`, shared sub-steps in `skills/kit/runbooks/_*.md`, and deterministic code in `scripts/` ([skills/kit/specs/skills.md](../skills/kit/specs/skills.md)).

3. **Zero-Context Catalog (Explicit-Only Invocation)**
   - Keep model-invocable startup descriptions strictly to the core harness loop; mark all catalog/domain skills explicit-only (`disable-model-invocation: true` in Claude Code/Antigravity; `policy.allow_implicit_invocation: false` in Codex `agents/openai.yaml`).
   - **Why:** Prevents dozens of unused skill descriptions from consuming startup tokens; `codex debug prompt-input "hello"` verifies `0` startup tokens added ([AGENTS.md](../AGENTS.md), [skills/kit/specs/agents.md](../skills/kit/specs/agents.md)).

4. **Path-Scoped & Triggered Rules (Lazy Injection)**
   - Offload stack-, directory-, or file-specific invariants from root into conditional rules: `.claude/rules/*.md` with `paths:` globs in Claude Code ([code.claude.com/docs/en/memory](https://code.claude.com/docs/en/memory)), `.agents/rules/*.md` with `trigger: glob` or `model_decision` in Antigravity ([antigravity.google/docs/rules.md](https://antigravity.google/docs/rules.md)), and nested subdirectory `AGENTS.md` / `CLAUDE.md` files that load only when descending into that directory ([learn.chatgpt.com/docs/agent-configuration/agents-md](https://learn.chatgpt.com/docs/agent-configuration/agents-md)).

5. **Host-Aware Inline Digests (Link-Skipper Resilience)**
   - Antigravity and Codex do **not** automatically follow Markdown links inside `AGENTS.md` or `GEMINI.md` ([skills/kit/specs/agents.md](../skills/kit/specs/agents.md), [skills/kit/specs/vendors/google.md](../skills/kit/specs/vendors/google.md), [vendors/openai.md](../vendors/openai.md)).
   - Keep a compact, self-contained behavioral digest inline in `AGENTS.md` (with a `<!-- bigbang:index -->` pointer table to deeper specs), and use host-native auto-import (e.g., `.claude/rules/*.md` `@`-imports) where critical rails must load unconditionally ([AGENTS.md](../AGENTS.md), [context/contracts.md](../context/contracts.md)).

6. **Tool-Surface Pruning**
   - Unused MCP servers and built-in tools bloat startup context. In Claude Code, `kit tools` writes bare-name deny rules in `~/.claude/settings.json` to exclude unused tools from context entirely ([skills/kit/PACK.md](../skills/kit/PACK.md)).

7. **Deterministic Context Gates & Leading-Word Indexing**
   - Enforce root economy in code, not prose: `skills/suite/determdinistic/context.py` checks `max_lines` caps (`AGENTS.md = 60`), verifies every indexed file is reachable within `depth = 3` links from `AGENTS.md` (no broken links/anchors or orphans), and asserts every file front-loads its `leading-words.csv` trigger terms in `description` or `head:4` ([guardrail.toml](../guardrail.toml), [skills/suite/determdinistic/context.py](../skills/suite/determdinistic/context.py), [context/contracts.md](../context/contracts.md)).

8. **Prefix-Preserving Context Ordering**
   - Place stable repository rules first (preserving KV/prompt cache prefixes) and append the active frontier, task, and failing check last to avoid lost-in-the-middle degradation on large context windows ([vendors/openai.md](../vendors/openai.md), [vendors/google.md](../vendors/google.md)).

## 3. Anti-Patterns (Exclude from Root Context)

- **Generic programming advice** (e.g., "write clean code", SOLID principles): models already know standard patterns; repeating them wastes startup tokens and dilutes project-specific rules ([code.claude.com/docs/en/memory](https://code.claude.com/docs/en/memory)).
- **Procedural walls of prose in `AGENTS.md` / `SKILL.md`**: move multi-step workflows to `runbooks/` and repeatable checks to `scripts/` ([skills/kit/specs/skills.md](../skills/kit/specs/skills.md)).
- **Unbounded catalog auto-discovery**: leaving `disable-model-invocation` / `allow_implicit_invocation` unset on domain skills leaks descriptions into every turn ([vendors/anthropic.md](../vendors/anthropic.md), [skills/kit/specs/agents.md](../skills/kit/specs/agents.md)).
- **Relying on unfollowed Markdown links for mandatory rules**: hosts that skip links will miss any non-negotiable rule not summarized inline or auto-imported ([context/contracts.md](../context/contracts.md), [skills/kit/specs/vendors/google.md](../skills/kit/specs/vendors/google.md)).
