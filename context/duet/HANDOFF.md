# Handoff, 2026-12-08

Repo `~/Development/cyber-skills`, branch `dev`. `kit`, `ora` and `dev.runbook` are converged into it. **Not pushed.**
Owner style: plain words, result first, say "broken" when broken, end with a Spanish `TLDR:` line. No subagents.

## Where things are

- **Editor:** `./runbooks.py` serves `http://127.0.0.1:8766/` (`skills/suite/determdinistic/editor.py`, page in `app/`).
  Views: Audit, Context, Map, Blocks. A server started by the old session may have stopped.
- **Edit commands:** `runbooks_cmd.py`, shared with the MCP server `runbooks_mcp.py` (not registered).
- **Duet loop:** [spec](workflows/idea-to-runbook.md), marked buildable; [notes](NOTES.md).
- **Poka-yoke check:** `skills/fix/scripts/preachgate.py log`, log only. Replay with `preachgate.py replay <transcripts>`.
- **Canary:** `python3 skills/kit/packages.py canary` installs only skills whose tests pass.

## Waiting on the owner

1. Register the `preachgate.py log` Stop hook. It is not registered.
2. Add `claims_test.py`, `oragate_test.py` and `preachgate_test.py` to `guardrail.toml`. REF-21 fails until then, and
   the canary holds `fix` and `build`.
3. Push `dev`.

## Broken or open

- Canary holds `kit` (REF-21 and a stale assertion in `skills/kit/bigbang/persona_test.py`), `check` and `ship` (no
  test). Held skills still point at `.bigbang/wt/ora-goal`; do not delete that worktree.
- No runbook gate blocks a move. The gate brief (classify every fence line first) is not started.
- Shared state, found and not fixed: the editor and MCP share one undo history; MCP edits send no file revision; MCP
  `get_graph` returns board drawings; the editor audit and MCP `lint` disagree; `preach-log.jsonl` would be shared by
  all sessions.
- The editor's new tests (`editor_test.py`, `context_map_test.py`, `runbooks_cmd_test.py`) are not in the
  `guardrail.toml` test command.
- The glossary, the prompts ontology and tickets STATE-4, 5 and 7 still describe the removed HTML page and edit log.
- `knowledge/` (the duet's research cache) does not exist yet.
