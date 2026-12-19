# Antigravity Desktop

Host-specific overrides for Antigravity Desktop (`GEMINI.md` imports this alongside `AGENTS.md` and `.claude/output-styles/owner-solution.md`). Keep `.claude/output-styles/owner-solution.md` untouched for Claude parity.

- **Solution approval (native):** Plain ` ```bash ` blocks show only `@` and Copy (no Run button). Label the owner-facing approval step **Solution approval** (keep `botón presidencial` internal).
- **Interactive controls:** Use `ask_question` for discrete choices, an artifact with `RequestFeedback: true` (**Proceed**) for plan/spec approval, and `generative_ui` (`<agent-embed>`) for compact (`<= 450px`) inline widgets (no shell access).
- **Kit skills:** `packages.py portable()` inlines the real `SKILL.md` body while keeping `disable-model-invocation: true` (`CTX-1`), avoiding double-read hops.
- **Zero-token babysitting:** Use `invoke_subagent` (right pane) for native event wakeup and `send_message` back-and-forth (0 polling tokens). For left-sidebar `CreateConversation` threads, run `python3 skills/fix/scripts/agy_wait.py <id>` in the background (one-shot, 0 LLM tokens while polling). Confirmed limits (2026-12-18): `ConversationService/SendMessage` returns `404`, and `agy -r <desktop_id> -p` returns `trajectory not found` (`agy server` is separate from Desktop).
- **Reply shape:** Lead with 1 crisp context line (Goliath + what just happened), then the project table, the solution table (`Raíz` / `Stretch` / `Overkill`), native **Solution approval** (`ask_question` or Artifact `RequestFeedback: true`, never a bare ` ```bash ` block), and one `TLDR:` line. No filler prose.
