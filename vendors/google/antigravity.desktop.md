# Antigravity Desktop

Host-specific overrides for Antigravity Desktop (`GEMINI.md` imports this alongside `AGENTS.md` and `.claude/output-styles/owner-solution.md`). Keep `.claude/output-styles/owner-solution.md` untouched for Claude parity.

- **Solution approval (native — overrides `owner-solution.md`):** Ignore `owner-solution.md`'s bare-code-block `botón presidencial` on Antigravity Desktop (plain ` ```bash ` blocks show only `@` and Copy, no Run button). Label the owner-facing approval step **Solution approval** (keep `botón presidencial` internal) and use `ask_question` or Artifact `RequestFeedback: true`.
- **Interactive controls:** Use `ask_question` for discrete choices, an artifact with `RequestFeedback: true` (**Proceed**) for plan/spec approval, and `generative_ui` (`<agent-embed>`) for compact (`<= 450px`) inline widgets (no shell access).
- **Kit skills:** `packages.py portable()` copies real directories (never symlinks into `~/.agents/skills/`, which AGY `read_file` blocks) into `~/.gemini/config/skills/` while keeping `disable-model-invocation: true` (`CTX-1`). `packages.py verify` fails if any AGY catalog alias is a symlink.
- **Surfaces & A2A messaging (measured across all 47 local `send_message` calls: 39/39 same-project ok, 0/8 cross-project ok):**
  - **Left sidebar** = `ConversationService/CreateConversation` (**one-shot spawn** only: accepts any `projectId` + initial `prompt`; never a follow-up message channel). **Right Auxiliary Pane** = `invoke_subagent` (nested subagent). Never spawn a right-pane `invoke_subagent` when the owner asks for a left-sidebar thread.
  - **`send_message` is a same-project mailbox only:** delivers follow-ups to `invoke_subagent` and left-sidebar threads inside the **same `projectId`**. Cross-project calls always fail with `cross-project messaging is not allowed`. Do NOT call `ConversationService/SendMessage` HTTP (`404`) or `agy -r <desktop_id>` (separate CLI store).
  - **One-way rule (no duplicates, no guessing):** when the target is in another `projectId` and already has an open thread (e.g. a CTO session), call `send_message` first if asked, quote the exact host error, and hand the owner one paste-ready line — **never** spawn a second top-level thread unless the owner asks for `--new`. (CTO inside that project owns spawning any extra goldfish.) Only for a genuinely empty target project (0 open threads) or explicit `--new`, run `python3 skills/fix/scripts/agy_wait.py dispatch [--new] <project_id> <title> <prompt_file> [model]`, which lists existing threads, refuses duplicates, waits at 0 LLM tokens until `RUN_STATE_IDLE`, and returns the reply for QA.
- **Reply shape (President briefing):** Lead with 1 crisp context line (Goliath + what just happened), then the **architecture status table** (babysitting), then the **golden solver table** (`Solution` / `Root scope` / `Stretch` / `Optional + Overkill` — for LAB & CTO productivity consideration, never forcing the President to pick only one; agree on Goliath and solution focus first), native **Solution approval** only when an owner decision is actually needed (`ask_question` or Artifact `RequestFeedback: true`, never a bare ` ```bash ` block — skip on direct owner imperatives with a reversible path), and one `TLDR:` line. No filler prose.

## Rules & enforcers

| Rule | Enforced by |
| --- | --- |
| AGY catalog & core skills are copied dirs (no `~/.agents/skills/` symlinks) | `skills/kit/packages.py` (`agent_coverage`, `dev_sync`, `canary`, `portable`) + `packages_test.py` |
| No duplicate cross-project top-level thread when project already has open threads | `skills/fix/scripts/agy_wait.py dispatch` (`list_open` refuses unless `--new`) + `agy_wait_test.py` |
| Dead cwd stops tool execution before editing/running | `.harness/hooks/antigravity-drift-gate.py` + `skills/kit/bigbang/guardrail.py` |
| Coaching `send_message` obeys echo/run-now/no-hidden-goldfish rules | `.agents/hooks.json` (`PreToolUse:send_message` → `babysitgate.py`) + `babysitgate_test.py` |
| No closing ask on ordered step, no re-ask after grant, no prose walls | `.agents/hooks.json` (`PostInvocation` → `askgate.py`, `grantgate.py`, `prosegate.py`) + tests |
| Cross-project `send_message` vs `CreateConversation` distinction | **Doc only** (host owns `send_message`; cannot wrap in repo hook) |
