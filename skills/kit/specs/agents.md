# Agents: discovery, invocation and commands

Moved out of AGENTS.md to keep every agent's startup context small.

## Host Discovery & Invocation Matrix

| Agent | Global Skills Dir | Catalog Mechanism | Explicit Invocation |
| --- | --- | --- | --- |
| `claude-code` | `~/.claude/skills/` | `@kit` plugins (`~/.claude/plugins/`) | `/publisher:skill` (`disable-model-invocation: true` → 0 tok) |
| `codex` | `~/.agents/skills/` | `@kit` plugins (`~/.codex/plugins/`); `dedupe_codex()` hides `~/.agents/skills/` stubs | `$publisher:skill` picker (**`$`**, not `/`; `allow_implicit_invocation: false` → 0 tok) |
| `cursor` | `~/.cursor/skills/` | Symlinks to `~/.agents/skills/<publisher>-<skill>` stubs | `/publisher-skill` |
| `pi` | `~/.agents/skills/` | `~/.agents/skills/<publisher>-<skill>` stubs | `/skill:publisher-skill` |
| `zed` | `~/.agents/skills/` | `~/.agents/skills/<publisher>-<skill>` stubs | `/publisher-skill` |
| `antigravity` | `~/.gemini/config/skills/` | Symlinks to `~/.agents/skills/<publisher>-<skill>` stubs | `/publisher-skill` |

Antigravity injects `AGENTS.md`/`GEMINI.md` but does not follow their links; see [vendors/google.md](vendors/google.md).

## Commands

- **Unit tests**: `python3 -m unittest skills/kit/packages_test.py skills/suite/determdinistic/determdinistic_test.py skills/suite/determdinistic/determdinistic_cli_test.py skills/kit/bigbang/modules_test.py skills/fix/scripts/pits_test.py`
- **Verify (gates + per-agent coverage)**: `python3 skills/kit/packages.py`
- **Local sync (all agents, default)**: `python3 skills/kit/packages.py dev-sync`
- **Push + sync (`dev` branch)**: `python3 skills/kit/packages.py dev-sync --push`
- **Codex startup context probe**: `codex debug prompt-input "hello"`
