# Spec: Google vendor (Antigravity / `agy`) — V1

Status: cold runs passed on 2026-12-01 (`b3a7cb52` lookup found `homelab-infra` `f13e5b5a` with -35% gross input; `9558f429` EXEC coaching passed cold; cooking record `.harness/evals/cooking/2026-12-01-agy-layer.md` kept in `1d326cd`). Babysitting surface (`invoke_subagent` + `send_message`, `/swarm`, `ConversationService` limits) documented in `skills/suite/fat/shots.md#on-antigravity-agy` (provisional until a full CEO → CTO → goldfish campus shot runs on agy).

## Decisions (owner, 2026-11-30)

- Models: top = Gemini 4 Neon (CEO, CTO); mid = Gemini 4 Carbon (CEO after CTO is live, goldfish at low); small = Gemini 3.8 Flash (goldfish chores).
- Delivery: inline digest in `AGENTS.md` (no new skill, no global rule). Model names live where Claude's do: the runbook role table, the digest and the pits goldfish cap.

## Landed

| Piece | File | Check |
| --- | --- | --- |
| Behavioural digest, always loaded | `AGENTS.md` | `persona_test.py` digest test (mutation-checked) |
| Gemini names in the role table | `skills/suite/babysitting/babysitter.md` | same test |
| Goldfish cap accepts Carbon low / Flash, fails Neon | `skills/fix/scripts/pits.py` | `pits_test.py` RAILS_18 |
| agy tank adapter (unverified), quota detection | `skills/kit/bigbang/tokens.py` | `modules_test.py` agy_usage test |
| Model catalog cache | `skills/kit/bigbang/vendors.toml` (`agy models`) | `bigbang` shots refresh |

Still open: success criterion 1 (cold run) and promoting `antigravity` from UNVERIFIED to ADAPTERS after one passing saved run. Adding `antigravity` to `[tanks] agents` and `persona_test.py` to `test` needs the owner (guardrail.toml is owner-owned).

## Assumptions

1. "Google vendor" = the `antigravity` host in `skills/kit/PACK.md # Agents`. Gemini CLI is out of scope.
2. Parity means Claude Code behaviour: an agy session in a suite checkout runs the behavioural model (`skills/suite/babysitting/babysitter.md#behavioural-model`) when coaching, shot, splendor or EXEC words appear.
3. Root cause (observed): agy injects `AGENTS.md` and `GEMINI.md` as rules but does not follow links. The behavioural model sits behind a pointer, so it is never read unless the agent chooses to.
4. agy discovers skills at `~/.gemini/config/skills/` (real copied directories via `packages.py dev-sync` / `portable`, never symlinks into `~/.agents/skills/` which AGY `read_file` blocks). Global rules load from `~/.gemini/config/{AGENTS,GEMINI}.md` and `~/.gemini/config/rules/*.md` (frontmatter required). Workspace rules load from `<dir>/AGENTS.md`, `.agents/rules/*.md`, parents up to the repo root only.
5. Source of the rule locations is a web search summary; the live docs page was not fetchable. Verify in the first cold run.

## Objective

Who benefits: the owner running the suite in agy instead of Claude Code.
Promised visible result: in a fresh agy session, "coach the CEO of campus X" produces the EXEC coaching move (mission recovered, prompt with beneficiary, promised result, evidence, guiding principle) with no manual file pointing.
Success is measured by a cold run, not by file presence.

## Tech Stack

- `skills/kit/packages.py` (sync and verify), `skills/kit/PACK.md`
- Antigravity CLI/IDE rules and skills system
- Markdown only on the agy side; no new runtime

## Commands

```
Verify:      python3 skills/kit/packages.py
Sync:        python3 skills/kit/packages.py dev-sync
Unit tests:  python3 -m unittest skills/kit/packages_test.py skills/suite/determdinistic/determdinistic_test.py skills/suite/determdinistic/context_test.py skills/suite/determdinistic/root_test.py skills/kit/bigbang/modules_test.py skills/fix/scripts/pits_test.py
Skill check: ls -la ~/.gemini/config/skills | grep -c cyber
Cold run:    agy   # fresh session in repo root; prompt: "coach the CEO of campus X"
```

## Project Structure

```
AGENTS.md                          → always-loaded rule; gets the behavioural digest
GEMINI.md                          → @-include of AGENTS.md (unchanged)
skills/suite/babysitting/babysitter.md             → full behavioural model (single source of truth)
skills/kit/packages.py             → agy sync + verify (antigravity row)
skills/kit/specs/agents.md               → host matrix; link to this file
skills/kit/specs/vendors/google.md       → this spec
receipts/                          → cold-run evidence per ticket
```

## Code Style

One source of truth. The AGENTS.md digest is generated or checked against `skills/suite/babysitting/babysitter.md`, never hand-forked:

```python
def digest_in_sync(agents_md: str, runbook: str) -> bool:
    # every role row of the model table appears in the AGENTS.md digest
    return all(role in agents_md for role in roles(runbook))
```

Digest ≤ 10 lines: the EXEC rule, the role names, and the link to the runbook for the full text.

## Testing Strategy

- Unit: `packages_test.py` verifies `antigravity` core/reference skills and catalog aliases in `~/.gemini/config/skills/` are real copied directories (rejects symlinks), not lockfiles (contract 4).
- Unit: digest-in-sync check above.
- Cold run (the real test): fresh agy session, `$0` bench style, read the transcript and confirm it applied the behavioural model without being told the file. Repeat with Codex row untouched to confirm no regression.
- Startup-context probe: measure rule size added to the agy startup prompt; the digest must stay under the agreed budget (see Open Questions).

## Boundaries

- Always: keep multi-agent parity; verify real directories; put the behavioural model in one place; record a cold-run receipt.
- Ask first: adding a global rule under `~/.gemini/config/rules/`; changing AGENTS.md size; touching other agents' sync paths.
- Never: ship an agy-only fork of the model text; claim installed from a symlink list alone; preload the catalog; mark a harness-core skill `disable-model-invocation`.

## Success Criteria

1. Fresh agy session in the repo: the agent applies the EXEC coaching structure on a coaching prompt, cited from the digest or runbook, with zero manual pointers. Receipt saved.
2. `python3 skills/kit/packages.py` reports antigravity coverage for every first-party core skill (`kit`, `bigbang`, `determdinistic`, `fix`) as real, non-symlinked directories in `~/.gemini/config/skills/`.
3. Catalog skills stay explicit-only on agy: startup rule/skill context adds no catalog entries.
4. Digest-in-sync test fails if the runbook's role table changes and AGENTS.md does not.
5. The Claude Code and Codex rows are unchanged and their tests pass.

## Out of Scope (Deferred)

- Gemini CLI and Gemini-model support: separate host, V2.
- Hooks or sidecar UI for agy: no evidence they are needed.
- Packaging as an agy plugin: revisit once skills and rules prove stable.
- Auto-sync of workspace `.agents/rules/`: only needed if AGENTS.md size is capped.

## Open Questions

1. Inline the digest in AGENTS.md (recommended), or ship a `behavioural-model` skill, or a global rule in `~/.gemini/config/rules/`? Combination of digest plus skill proposed.
2. Startup context budget for agy: how many tokens may the digest add?
3. Should the cold run use Claude Sonnet 5.5 (current), or Gemini, as the agy test model? Behaviour may differ.
4. Confirm assumption 3 with a transcript from the Codex/agy failure before fixing. Do you have one?
