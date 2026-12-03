# Cooking record: Codex and ChatGPT compatibility, 2026-12-01

Change: the compatibility spec in `skills/kit/specs/agents.md`, the OpenAI vendor index, and the Kit packaging
(`policy.products`, portable plugin manifests, plugin-cache coverage, duplicate-shortcut dedupe).
Verdict: **kept provisionally, not cooked.** No baseline episode and no change episode were run, so the rule's
reward comparison has no data.

## Measured

- Unit tests: `packages_test.py` 21 pass, including the new products, manifest, cache-coverage and dedupe tests.
- `python3 determdinistic.py`: index, hygiene, prompts ok.
- Startup probe (`codex debug prompt-input`): core skill description present, catalog bodies absent (vendors/openai.md).

## Not measured

- Same-fixture cold Codex CLI and desktop episodes against the previous method: Goliath burn, waste, breach.
- Startup token delta with and without the catalog.
- ChatGPT Work and Chat runs.
- A second campus.

## Decision

Keep the packaging fixes (they have tests). Treat the spec and coaching rows as unproven guidance. Cook them with a
cold episode on the fixture campus before claiming they lower waste; revert any row that does not beat its baseline.
