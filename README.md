# Yoshi Stack

Set up a checkout without loading an entire skill catalog into agent context.

- [Kit](skills/kit/SKILL.md) provides skills on demand and configures MCP servers for named domains.
- [Bigbang](skills/kit/bigbang/SKILL.md) sets up a checkout, checks that its stdio MCP servers start, and verifies Kit.
- [deterMDinistic](skills/suite/determdinistic/SKILL.md) audits and normalizes Markdown so tools can read its values.
- [Fix](skills/fix/SKILL.md) diagnoses agent setup failures and token waste through its Pits runbook. The existing `bigbang pits` command remains compatible.
- [OTA CI](skills/suite/internal/ota-ci/SKILL.md) (`/internal:ota-ci`, internal dev-env tooling, explicit-only) refreshes every repo skill and the Kit catalog on this machine from `dev`. Pass `--push` to push committed changes first. Syncing from `main` requires `--allow-main`.

See [Goal and scope](GOAL.md) for the project spec.
