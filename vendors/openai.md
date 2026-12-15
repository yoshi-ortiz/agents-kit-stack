# OpenAI

Codex models and harness conventions for desktop and CLI. LAB tiers and the CEO, CTO and goldfish mapping
live in the [vendor spec](../skills/kit/specs/vendors/openai.md). See also the
[Codex and ChatGPT compatibility spec](../skills/kit/specs/agents.md#codex-and-chatgpt-compatibility).

## Models and cold coaching

```csv
model,version,doc,endpoint,coaching,verified
gpt-6.3,6.3,owner-declared current release,https://learn.chatgpt.com/docs/models?surface=cli,"Preserve the input prefix. State the frontier and acceptance receipt up front and continue through verification.",2026-12-14
gpt-6.2-sol,6.2,release announcement,https://openai.com/index/introducing-gpt-6-2-astra-sol/,"For a multistep CTO brief give the frontier and its acceptance receipt up front. Continue through verification. Report any missing result or unavailable tool and the fallback tried.",2026-12-05
gpt-6.2-astra,6.2,task completion guidance,https://developers.openai.com/api/docs/guides/latest-model?model=gpt-6.2-astra#task-completion,"For demanding CTO work state the finish condition and authorize reversible assumptions. Continue through verification and state any failed prerequisite with evidence.",2026-12-05
gpt-6.1-sol,6.1,Codex model selection,https://learn.chatgpt.com/docs/models?surface=cli,"Useful for repeated long-running work. Pin the ID and effort for comparisons across clients.",2026-12-01
gpt-6.1-terra,6.1,model selection,https://learn.chatgpt.com/docs/model-selection,"Give it the exact screenshot or scan and matching receipt to inspect. Ask it to mark what is visible and report unmeasured or uncertain regions. Use the existing role and effort for the shot.",2026-12-05
gpt-6-luna,6,Codex model selection,https://learn.chatgpt.com/docs/models?surface=cli,"Small tier for boilerplate and CLI chores. Give it a focused repeatable task with an exact output and a short check.",2026-12-01
gpt-6-astra,6,task completion guidance,https://developers.openai.com/api/docs/guides/latest-model?model=gpt-6-astra#initiative-and-follow-through,"May pause for clarification or delegate less than expected. Specify the reversible decisions it can make and the delegation and verification expected for the task.",2026-12-01
gpt-6-sol,6,Codex release notes,https://learn.chatgpt.com/docs/changelog#gpt-6-sol-and-luna-in-codex-and-chatgpt-work,"Earlier Sol for complex coding. Preserve the exact slug in historical receipts.",2026-12-01
```

OpenAI recommends preserving the input prefix for GPT-6.2. Keep stable instructions in the
applicable repository guidance and append the frontier and new evidence in the chat. For a
Responses API integration, apply the separate developer-message guidance from the
[migration guide](https://developers.openai.com/api/docs/guides/latest-model?model=gpt-6.2-astra).

### Local model catalog observed on 2026-12-01

| Exact model ID | Desktop bundled engine 0.171.0-alpha.13.2 | Standalone CLI 0.166.0 |
| --- | --- | --- |
| `gpt-6.2-sol` | 500,000 / low | Absent |
| `gpt-6.2-astra` | 272,000 / low | Absent |
| `gpt-6.1-sol` | 500,000 / low | 272,000 / low |
| `gpt-6.1-terra` | 500,000 / low | 500,000 / low |
| `gpt-6-luna` | 272,000 / medium | 272,000 / medium |

Cells show configured catalog context window and default reasoning effort before overrides. The desktop engine came
from ChatGPT desktop 26.1120.50957 (build 30866) and was probed via its bundled executable. Both the effective and
bundled standalone catalogs agreed for these rows. The standalone catalog also listed `gpt-6-astra`, `gpt-6-sol`,
`gpt-5.6-sol`, `gpt-5.6-terra`, `gpt-5.6-luna`, and `gpt-5.5`. Use `codex debug models --bundled` to read what
ships with a binary, `codex debug models` for the locally resolved catalog, and the active client's picker or a real
turn to verify account and workspace availability. OpenAI documents 6.2 for supported app and CLI clients and gives
500,000 default context for 6.1 Sol. The LAB handoff cap remains a convention of the
[vendor spec](../skills/kit/specs/vendors/openai.md). [Codex models](https://learn.chatgpt.com/docs/models?surface=cli),
[GPT-6.2 release](https://learn.chatgpt.com/docs/whats-new/gpt-62-astra-sol).

## Harness discovery and invocation

```csv
model,version,doc,endpoint,coaching,verified
codex,,docs map,https://learn.chatgpt.com/docs/llms.txt,Use the docs map to find the current page or its Markdown twin.,2026-12-01
codex,,AGENTS.md instructions,https://learn.chatgpt.com/docs/agent-configuration/agents-md,"Keep the lap gate inline. Codex builds the chain from global guidance through the checkout to the current directory. An AGENTS.override.md wins in its directory. The project chain defaults to 32 KiB total.",2026-12-01
codex,,skills,https://learn.chatgpt.com/docs/build-skills,"Discover local skills in .agents/skills and mention a skill with $. Keep core model-invocable and set policy.allow_implicit_invocation to false in agents/openai.yaml for the explicit-only catalog.",2026-12-01
codex,,startup configuration,https://learn.chatgpt.com/docs/config-file/config-basic,"Record the effective model and effort. In the CLI use flags or -c to pin them. Project config applies in trusted checkouts and nearer config layers take precedence.",2026-12-01
codex,,configuration reference,https://learn.chatgpt.com/docs/config-file/config-reference,"Declare MCP servers under mcp_servers. Capture which integrations and permissions apply in the actual run.",2026-12-01
codex,,permissions,https://learn.chatgpt.com/docs/permission-modes,Record the permission mode and approvals involved so two cold runs exercise the same authority.,2026-12-01
codex,,subagents,https://learn.chatgpt.com/docs/agent-configuration/subagents,Set model and model_reasoning_effort explicitly for the role being evaluated and record both in the receipt.,2026-12-01
codex-cli,0.166.0,command line reference,https://learn.chatgpt.com/docs/cli/reference,"Start a fresh codex exec --json with fixture cwd and pinned model and effort. Retain its JSONL. Resume and fork carry prior conversation. Ephemeral suppresses the saved rollout.",2026-12-01
codex-desktop,26.1120.50957,desktop environments,https://learn.chatgpt.com/docs/environments/modes,"Start a new Codex chat in This computer for a local fixture. Select Worktree for an isolated checkout. Record execution mode and active model.",2026-12-01
codex-desktop,26.1120.50957,plugin installation,https://learn.chatgpt.com/docs/plugins,"Check the enabled plugin on the active surface before invoking a catalog skill. A local filesystem install and a plugin install have separate controls.",2026-12-01
```

## Cold-run evidence

- **Observed startup.** `codex debug prompt-input "hello"` passed on the standalone CLI and the desktop-bundled
  engine in an isolated Git fixture with a temporary `CODEX_HOME`. The rendered input put global guidance before
  repo guidance and the nested override. Markers from the shadowed file and a linked file's body were absent.
  The core skill's description appeared before invocation. The explicit-only catalog description and both skill
  bodies were absent. This probe assembles the input without sampling. [Prompt-debug implementation](https://github.com/openai/codex/blob/main/codex-rs/core/src/prompt_debug.rs).
- **Cold episode convention.** Start a new chat or CLI run from the same pinned fixture and give it the same owner turn.
  Record the client and engine builds, checkout, mode, model ID, effort, available tools and permissions, first
  action, owner asks, test output, and receipt. Record cached input separately if usage reports it. A fresh chat
  establishes fresh conversation state. Cache status comes from usage evidence.
- **Evidence still open.** `verified` dates the source read. Model coaching is guidance to test in a cold episode.
  Full model follow-through, a desktop UI cold run, and measured startup token deltas still need saved receipts.

## Vendor log

**2026-12-03, quantum rail for flat Codex shots.** The owner reported that GPT-6.2 and 6.1 shots on homelab-infra and loklik spent time without moving the goal. The replay feeds Codex usage records into the real spend reader and uses homelab's logged 58.9M flat stretch and 20M budget in a temporary `dev` repo. It exercises the CLI, reservation lock, nested-child confirmation, tagged tests and served receipt check. One of two concurrent decisions reserves the start. A live commit for another ticket and a fixture-only receipt both leave recovery waiting.

The replay verifies the code path. The campus CTO still needs a host that can provide the complete session tree, park writers and start a nested CEO. Codex desktop execution and model-specific completion rates are unmeasured. [Quantum jump spec](../context/quantum-jump.md#rail-for-a-working-chain-with-flat-progress).

**2026-12-03, Codex event adapter.** Project hooks were configured for the LAB and Figma campus. In replay, a Codex stop event records a single hold, a covered call by the old session is denied, and the campus CTO can adopt the hold. A question, a shot below budget, and a call from the replacement stay clear. Live project hook trust and nested replacement are still unproven. The Figma campus uses the 3M flat input setting already documented in its guardrail template; the replay threshold is homelab's 20M and does not measure Figma's token cost.
