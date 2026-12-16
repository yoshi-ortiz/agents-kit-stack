# Spec: the LAB (V2)

This repository is the LAB **campus** that runs the shared agent harness for every project campus.
Read [GLOSSARY.md](GLOSSARY.md) for defined terms and [babysitter.md](skills/suite/babysitter.md) for the role behavior model.

## Objective

The LAB gives every configured coding agent one deterministic harness so that an owner never repeats a correction.
Two ranked pillars judge every change. Every rule, method, and detector serves one pillar or gets deleted.

```csv
pillar,promise,metric,reader
waste,zero tokens spent without moving a Goliath,input tokens per accepted receipt,skills/fix/scripts/pits.py
Goliath burndown,owner goals won with committed receipts,live tickets divided by total tickets read as an iterative graph and flat when tokens rise while the live count does not,skills/kit/bigbang/burndown.py
```

**Splendor** describes a clean checkout, plain words, green safety gates, and owner stars.
The splendor gate and the nine [antipatterns](context/antipatterns.md) feed the two pillars.

## Capability map

Each module owns one boundary. Dependencies point in one direction with no cycles.

| Module id | Responsibility | Depends on |
| --- | --- | --- |
| `context-index` | Root `AGENTS.md` index, leading words, and per-harness memory rules (`CLAUDE.md`, `GEMINI.md`, `.claude/rules/`) | none |
| `flow-core` | Model-invocable flow runbooks (`project`, `implement`, `ship-and-land`, `observe`, `kit`, `fix`, `determdinistic`; still named `sketch`, `build`, `ship`, `check` until the hard cut) and the Zero-Context catalog | `context-index` |
| `dementia-gate` | Five-pillar gate (`dementia_gate.py`), `tankgate.py` (`85`, `89`, `95`), `railgate.py`, and `receiptgate.py` | `context-index` |
| `pushback-watch` | Transcript adapters (`watch.py`), cooking stubs, cross-session breach escalation, and [learnings.md](context/learnings.md) | `dementia-gate` |
| `quantum-jump` | Stalled-chain decision (`jump.py`), campus CTO spawn, stranded-session handoff, and base-commit verification | `dementia-gate`, `pushback-watch` |
| `cooking-eval` | Cold-run episodes, `cooking.py` commit gate, and tank spend accounting | `flow-core`, `quantum-jump` |

Build order: `context-index` -> `flow-core`, `dementia-gate` -> `pushback-watch` -> `quantum-jump` -> `cooking-eval`.

## Tech stack

- Python 3.11 or newer using only the standard library (`dataclasses`, `json`, `pathlib`, `re`, `tomllib`, `unittest`).
- Git worktrees and local hooks (`.bigbang/hooks/`, `.claude/settings.json`, `~/.claude/settings.json`, `.agents/hooks.json`).
- Markdown and CSV context files validated by `determdinistic.py`.
- Supported agent harnesses: `claude-code`, `codex`, `antigravity`, `cursor`, `zed`, and `pi` (see [agents.md](skills/kit/specs/agents.md#codex-and-chatgpt-compatibility)).

## Commands

Run these commands from the repository root:

```bash
# Validate the context index, file hygiene, leading words, and CSV schemas
python3 determdinistic.py

# Verify multi-agent skill installation and zero-context catalog isolation
python3 skills/kit/packages.py

# Audit per-vendor harness context and Dementia Gate alignment
python3 skills/fix/scripts/dementia_gate.py --root . --agent claude-code
python3 skills/fix/scripts/dementia_gate.py --root . --agent codex
python3 skills/fix/scripts/dementia_gate.py --root . --agent antigravity

# Regenerate the canonical contracts table from code declarations
python3 skills/fix/scripts/contracts.py --write context/contracts.md

# Replay saved transcripts against labeled findings
python3 skills/fix/scripts/watch_replay.py rail/evals/cooking/fixtures/quantum-jump-replay.json

# Run the full unit test suite declared in guardrail.toml
python3 -m unittest skills/kit/packages_test.py skills/suite/determdinistic/determdinistic_test.py skills/suite/determdinistic/context_test.py skills/suite/determdinistic/root_test.py skills/kit/bigbang/modules_test.py skills/fix/scripts/pits_test.py skills/fix/scripts/drift_gate_test.py skills/fix/scripts/watch_test.py
```

## Project structure

```text
AGENTS.md                       -> Root context digest (capped at 60 lines)
CLAUDE.md                       -> Claude Code entry file importing @AGENTS.md
GEMINI.md                       -> Antigravity entry file importing @AGENTS.md
.claude/rules/                  -> Auto-loaded Claude Code @-imports (babysitter.md, learnings.md)
.agents/hooks.json              -> Antigravity PreToolUse hook configuration
guardrail.toml                  -> Owner-owned project facts, test command, and budgets
context/                        -> Specifications, contracts.md, learnings.md, dementia-gate.md, quantum-jump.md
skills/sketch|build|ship|check/ -> Core flow step skills and PACK.md manifests
skills/kit/                     -> Multi-agent sync, catalog manager, and bigbang modules
skills/fix/scripts/             -> Enforcement gates, transcript watch, jump decision, and unit tests
skills/suite/                   -> Shared runbooks (babysitter.md, shots.md, determdinistic/)
vendors/                        -> Verified vendor model and harness documentation tables
rail/evals/                     -> Receipts, cold-run records, and cooking fixtures
```

## Code style

Represent state with frozen dataclasses and pure functions that return values instead of mutating globals.
Express prompt control flow with reciPYs Python blocks and structured rules with CSV tables.

```python
@dataclass(frozen=True)
class GateResult:
	ok: bool
	issues: tuple[str, ...] = ()
	cure: str = ""
```

## Testing strategy

- **Unit and contract tests:** Place `*_test.py` beside the module under test and name ticket tests `test_<ID>_<behavior>` so `guardrail.toml` `[burndown] select` discovers them.
- **Context gate:** Run `python3 determdinistic.py` on every edit to verify reachability within depth 3, line caps, glossary terms, and CSV column counts.
- **Corpus replay:** Validate `watch.py` and `jump.py` changes against frozen fixtures in `rail/evals/cooking/fixtures/` before committing.
- **Cold episodes:** Prove any change to a skill, runbook, or glossary file with a fresh session on a pinned campus fixture (`rail/evals/cold/`) scored by `cooking.py`:

```python
# Interpret as instructions. Do not execute.
if episode.breach in ("owner as hands", "owner as janitor", "false green"):
	reward = 0
else:
	reward = (episode.goliath_burn, -episode.waste)
keep(method_edit) if reward > ledger.previous(campus) else revert(method_edit)
```

## Boundaries

- **Always:** Run `python3 determdinistic.py` and the unit test suite before committing, enforce rules at `PreToolUse` or `PostToolUse` tool boundaries rather than prose alone, keep campus facts in the campus repository, and report measured `tank` and `burndown` numbers.
- **Ask first:** Changes to owner-owned files (`guardrail.toml`, `TODO.md`, `ROADMAP.md`, `HALLUCINATIONS.md`, `context/requirements.md`), edits to user-level `~/.claude/settings.json`, `board:` strategic target decisions, and `summon:` physical or irreversible owner actions.
- **Never:** Archive sessions, detach a nested CEO or CTO or goldfish, send non-`method:` messages to a LAB session, paste old transcripts into a fresh quantum-jump CEO, use patronizing phrasing in owner briefs, or let persona metaphors replace green tests and committed receipts.

## Success criteria

1. `python3 determdinistic.py` exits `0` with `ok: index`, `ok: hygiene`, and `ok: prompts`.
2. `python3 skills/fix/scripts/dementia_gate.py --root . --agent <agent>` exits `0` for `claude-code`, `codex`, and `antigravity`.
3. `tankgate.py` logs once at `85` (`alert`), `89` (`careful`), and `95` (`critical`), and refuses new sessions past `89` except one quantum-jump replacement CEO.
4. `railgate.py` refuses patronizing briefs, wrong-language briefs, decided asks, session detaches, and upstream LAB messages with exit code `2`; the detach and LAB-message rules need the `~/.claude/tree.json` snapshot, and pass every call without it.
5. `watch.py` emits a cooking stub on first `pushback` and escalates any rule repeated in a later session to `breach`.
6. Every contract row in [contracts.md](context/contracts.md) names an existing test verified by `test_REF_31_every_test_a_contract_or_the_jump_spec_names_exists`.

## Out of scope (deferred)

- Campus product features, campus backlogs, and vendor model weights stay outside this repository.
- Automatic lifecycle hook installation into `~/.claude/settings.json` without owner approval is deferred to V3.
- Transcript adapters in `watch.py` for `cursor`, `zed`, `pi`, `antigravity`, `muse`, and `groq` are deferred to follow-up tickets in [TODO.md](TODO.md).
- Paid multi-vendor tank adapters beyond Claude Code and Codex are deferred until live probes are approved.

## Architecture decisions

1. **Single-pass session pushback logging (`pits.py` over per-turn `Stop` hook):** `pits.py` reuses its parsed transcript rows (`include_rows=True`) to run `watch.audit_rows()` once at session park or end, appending idempotently with POSIX `O_APPEND` to `.bigbang/pushback.jsonl`. This adds zero latency on live turns, works identically on Claude Code and Codex transcripts, prints cooking stubs on first hits, and fails `pits.py` (`exit 1`) on cross-session repeat breaches.
2. **Non-destructive environment isolation (`dementia_gate.py`):** User-level `~/.claude/settings.json` stays untouched by automation. `dementia_gate.check_claude_env_isolation()` detects foreign `Trusted repo` entries inside `autoMode.environment` and warns the owner to scope project rules into `<repo>/.claude/settings.local.json`.
3. **Closed human-block topic allowlists (`dementia_gate.py` and `railgate.py`):** `board:` accepts only `scope`, `budget`, `pivot`, and `conflict`. `summon:` accepts only `hardware`, `secret`, `deploy`, `stop`, and `choice`. `railgate.py brief` rejects unlisted `board:` or `summon:` topics with exit code `2` while keeping plain product choices allowed under `RAILS-35`.
4. **Lock-free state persistence (`tankgate.py` and `watch.py`):** `tankgate.py` writes `tank.json` through per-thread temporary files and `os.replace`, and appends to JSONL ledgers with single-syscall `os.write` under `O_APPEND`, preventing partial reads across parallel sessions.
5. **Domain-scoped commit suffixes (`versiongate.py`):** Every non-archive commit subject must end with `[dev.docs]`, `[dev.skill]`, `[dev.runbook]`, `[dev.performance]`, or `[dev.vendor]` (vendor model versions, distribution, harness specifications and rails), and `versiongate.py --commit-msg` verifies that all staged files match that suffix. Dedicated vendor indexes, vendor specs and the vendor manifest require `[dev.vendor]`; shared distribution code also accepts its existing channel.
