# Runbook: migrate existing tooling

Projects often have screenshot scripts, GIF makers, golden diffs or rating ledgers. Wrap first, retire later.

1. **Inventory** what exists and what it outputs (for example a dev-build env hook that writes PNGs, a GIF script, a design-QA diff, a JSON ratings ledger).
2. **Wrap:** point Flow at it. An env-triggered PNG hook becomes the stack's journey command or a surface in the registry; an existing ratings entry moves to `.flow/ratings.json` with its note and a `migrated` field.
3. **Prove parity:** run both, then `flow.py diff` their frames and compare their verdicts. Record the result in `.flow/ledger.md`.
4. **Retire** each old tool in its own change, only after parity, and only with the user's go-ahead. Never delete a tool Flow does not yet reproduce.
