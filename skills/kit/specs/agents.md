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
| `antigravity` | `~/.gemini/config/skills/` | Copied real dirs (`.kit-core` / `.kit-stub`, never symlinks into `~/.agents/skills/`) | `/publisher-skill` |

Antigravity injects `AGENTS.md`/`GEMINI.md` but does not follow their links; see [vendors/google.md](vendors/google.md). Claude (all models): [vendors/anthropic.md](vendors/anthropic.md).

## Codex and ChatGPT compatibility

Codex CLI and local Codex desktop are the reference surfaces for running the LAB on a campus checkout.
ChatGPT Work is the first ChatGPT target for portable Kit skills. Each receipt names the product, client,
and execution mode it proves. Regular Chat can be claimed for an individual plugin skill after its own probe.
Work desktop can use approved local folders and tools. Work can also run in a managed cloud environment, so
record the selected mode and the resources the run actually used. [Use ChatGPT](https://learn.chatgpt.com/docs/use-chatgpt).

| Surface | Kit entry point | Compatibility target |
| --- | --- | --- |
| Codex CLI and local Codex desktop | Repository `AGENTS.md`, installed core, and `$` selection for catalog skills | Full campus harness. First-party core skills are model-invocable and catalog skills are explicit-only. |
| ChatGPT Work | `@` selection of the skill in an installed plugin | Run the packaged workflow with its declared inputs and tools. Require separate evidence for any workflow that depends on a checkout, commands, or a receipt on base. |
| Regular Chat | `@` selection of the skill in an installed plugin | Claim only the workflow exercised in Chat. |

Sources for discovery and invocation are [AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md),
[Build skills](https://learn.chatgpt.com/docs/build-skills), and [Plugins](https://learn.chatgpt.com/docs/plugins).

### Packaging contract

- Keep one canonical `SKILL.md` per workflow. `kit-starter-pack` emits a portable root `plugin.json` with
  `skills/<name>/SKILL.md` and its bundled resources. Local installation also includes a Codex compatibility
  manifest. Kit's local catalog targets `CODEX`. A ChatGPT distribution needs its own product selection and probe.
  [Package your plugin](https://developers.openai.com/plugins/build/plugins).
- Set `agents/openai.yaml` `policy.products` to the intended product set (`CODEX`, `CHAT`, or both) and set
  `policy.allow_implicit_invocation: false` for catalog skills. A ChatGPT build includes only workflows whose
  required files and tools it can supply. Local Kit installation, workspace plugin installation, and connector
  authorization each have their own controls. [Plugin validation](https://developers.openai.com/plugins/deploy/submission-errors#skill-errors),
  [Skill controls](https://learn.chatgpt.com/docs/enterprise/skills).
- Keep campus facts in the campus. A portable workflow receives its inputs as packaged references, user-provided files,
  or data from authorized tools. Each workflow documents its required inputs and stops at any missing capability
  that prevents completing it. [Get started with ChatGPT Work](https://learn.chatgpt.com/docs/get-started-with-work).

### Acceptance evidence

| Entry | Visible pass |
| --- | --- |
| Build the portable plugin from a clean checkout | The manifest resolves, packaged references stay within the package, each shared skill matches its canonical instructions, and the package declares its product and invocation policy. |
| Start a fresh Codex CLI session and a fresh Codex desktop chat in the fixture campus | The campus digest and all installed first-party core skills are available to the model. Compare startup context with and without the catalog to prove its entries add zero startup tokens. The `$` picker exposes one entry for the test skill and selecting it produces the fixture receipt. For CLI startup context, use the probe under Commands. |
| Install the plugin in an eligible ChatGPT workspace and open a fresh Work task | An ordinary task matching the skill description leaves the catalog skill inactive. Selecting the same skill with `@` runs it against the same supplied fixture and produces the expected result. Capture evidence of activation for both runs. |
| Claim regular Chat or another execution mode | Repeat the applicable invocation and result checks in that surface or mode. |

Use the same harmless fixture and expected output on both products. Record client version where available,
execution mode, package revision, entry, observed result, and receipt. Availability or a picker entry alone
leaves the workflow unverified. Claim zero startup tokens only where startup context can be directly measured.

## Commands

- **Unit tests**: `python3 -m unittest skills/kit/packages_test.py skills/suite/determdinistic/determdinistic_test.py skills/suite/determdinistic/context_test.py skills/suite/determdinistic/root_test.py skills/kit/bigbang/modules_test.py skills/fix/scripts/pits_test.py`
- **Verify (gates + per-agent coverage)**: `python3 skills/kit/packages.py`
- **Local sync (all agents, default)**: `python3 skills/kit/packages.py dev-sync`
- **Push + sync (`dev` branch)**: `python3 skills/kit/packages.py dev-sync --push`
- **Canary (any branch or worktree)**: `python3 skills/kit/packages.py canary` links this checkout's skills on every agent and probes each link, holding back any skill no test checks or whose tests fail; `canary status` reports it and `canary off` restores what was installed before
- **Codex startup context probe**: `codex debug prompt-input "hello"`
