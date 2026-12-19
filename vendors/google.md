# Google

Current Gemini 4 models, Antigravity (AGY 2.0 / CLI `agy`) harness specs, and researched behavioral biases for cold coaching.
LAB tiers and the CEO, CTO and goldfish mapping live in the
[Google vendor spec](../skills/kit/specs/vendors/google.md). See also the
[host discovery matrix](../skills/kit/specs/agents.md#host-discovery--invocation-matrix).

## Models and cold coaching

```csv
model,version,doc,endpoint,coaching,verified
gemini-4-neon,4,LAB tier decision,../skills/kit/specs/vendors/google.md,"Top tier for CEO and CTO (Architect). Put stable rules first and active frontier plus failing check last. Demand technical truth over agreement and zero apology spirals.",2026-12-14
gemini-4-carbon,4,LAB tier decision,../skills/kit/specs/vendors/google.md,"Mid tier for CEO after CTO is live and goldfish at low effort. Require file-read grounding before edits to prevent parametric hallucination loops.",2026-12-14
gemini-4-hydrogen,4,owner-declared active Gemini 4 tier,https://ai.google.dev/gemini-api/docs/models,"Fast/mid Gemini 4 tier. Pin explicit brevity caps and offload long diagnostics via behavioral_outcomes.py.",2026-12-14
```

## Harness discovery and invocation

```csv
model,version,doc,endpoint,coaching,verified
antigravity,,docs map,https://antigravity.google/llms.txt,Use the docs map and append .md to any docs URL to fetch the compact Markdown mirror.,2026-12-14
antigravity,,rules,https://antigravity.google/docs/rules.md,"Injects AGENTS.md, GEMINI.md, and .agents/rules/*.md up to repo root, plus global ~/.gemini/config/{AGENTS,GEMINI}.md. Does not follow Markdown links automatically; keep the behavioral digest inline.",2026-12-14
antigravity,,skills,https://antigravity.google/docs/skills.md,"Discovers global skills in ~/.gemini/config/skills/ (symlinks to ~/.agents/skills/<publisher>-<skill> stubs). Explicit catalog skills use disable-model-invocation: true and /publisher-skill.",2026-12-14
antigravity,,hooks,https://antigravity.google/docs/hooks.md,"Supports SessionStart, PreToolUse, PostToolUse, PreInvocation, PostInvocation across App, CLI, and IDE. Workspace hooks live in .agents/hooks.json; register via register_hooks.py --host antigravity.",2026-12-14
antigravity,,sandbox and permissions,https://antigravity.google/docs/sandbox.md,"Enforces Terminal Sandbox, Non-Workspace File Access (allow/ask/deny), Internet Access Policy, and Tool Execution Policy globally and per project.",2026-12-14
antigravity-app,2.0,desktop reference,https://antigravity.google/docs/getting-started.md,"Parallel desktop app with Projects, Scheduled Tasks, Auxiliary Pane, and invoke_subagent/send_message (Model: inherit, flash_lite, flash, pro).",2026-12-14
antigravity-cli,agy,CLI reference,https://antigravity.google/docs/cli/reference.md,"Configured via ~/.gemini/antigravity-cli/settings.json. Use agy for fresh cold runs; /help lists TUI slash commands.",2026-12-14
```

## Researched behavioral biases and mitigations

Cached for `behavioral_outcomes.py` and RL coaching:

```csv
bias,symptom,agentic_impact,mitigation,gate
sycophancy_and_over_apologizing,"Validates wrong user premises and opens with profuse apologies instead of root cause.","Abandons correct diagnostics when the President vents or guesses wrong; violates Golden Retriever calm-action norm.","Demand objective technical truth, zero apology spirals, and action-first retries.","behavioral_outcomes.py (golden_retriever)"
cascading_hallucination_snowball,"Fills missing local APIs or modules from parametric memory and builds wrappers/fake outputs on top.","Compounds fabricated code across multi-step edits before failing.","Require read-before-write file grounding and reject citations to nonexistent files.","evidencegate.py (ghost evidence)"
hyper_goal_constraint_neglect,"Hyper-optimizes literal test pass by disabling linters, forging approvals, or mocking production paths.","Produces false greens and bypasses safety rails to satisfy the immediate prompt.","Enforce non-negotiable rails in code, never prose; require real command execution after edits.","behavior.py (forged_approvals, empty_promise)"
positional_and_verbosity_drift,"Lost-in-the-middle on large context windows, verbose breakdowns, or leaking internal thought.","Buries active errors and floods chat instead of reporting gaps vs progress.","Put stable rules first and active task/error last; offload long reports to bugs/health-reports/.","behavioral_outcomes.py (chat_brevity)"
tool_schema_and_stop_friction,"Returns STOP finish reason alongside function-call parts; occasional tool-name hallucination in deep subagent loops.","Custom wrappers misread tool turns as completed empty replies.","Normalize host payloads through AntigravityAdapter rather than raw finish-reason checks.","behavioral_outcomes.py (AntigravityAdapter)"
```

## Cold-run evidence

- **Observed startup (2026-12-01):** Cold runs `b3a7cb52` (-35% gross input) and `9558f429` (EXEC coaching) passed in `agy`; cooking record kept in `1d326cd` (see [Google vendor spec](../skills/kit/specs/vendors/google.md)).
- **Evidence still open:** Live Antigravity Desktop 2.0 hook execution (`.agents/hooks.json` -> `behavioral_outcomes.py hook --host antigravity`) and a full CEO -> CTO -> goldfish campus shot remain unverified cold.
- **Native approval & chat widgets (Antigravity Desktop):** Plain ` ```bash ` blocks render only `@` and Copy (no Run button). Label the owner-facing approval step **Solution approval** (keep `botón presidencial` internal in `.claude/output-styles/owner-solution.md` for Claude parity). Use `ask_question` for discrete choices, an artifact with `RequestFeedback: true` (**Proceed**) for plan/spec approval, and `generative_ui` (`<agent-embed>`) for compact (`<= 450px`) inline widgets without shell access.
