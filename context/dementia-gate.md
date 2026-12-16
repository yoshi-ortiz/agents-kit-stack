# Spec: Dementia gate (V1)

This specification defines the **dementia** gate, **tank** thresholds, progress cadence, thread autonomy, and persona rules in `skills/fix/scripts/dementia_gate.py`.
It implements module `dementia-gate` from [SPEC.md](../SPEC.md) and pairs with [quantum-jump.md](quantum-jump.md) and [learnings.md](learnings.md).

## Objective

Prevent context drift, repeated mistakes, silent stalls, and unverified progress claims across the LAB and every project campus.
Give every supported agent harness one deterministic check (`dementia_gate.py`) and tool-boundary hooks (`tankgate.py`, `railgate.py`, `receiptgate.py`).

## Pillar 1: Per-harness context and auto-cure

The gate checks both the LAB (`lab`) and campus roles (`ceo`, `cto`, `swe`).
When a session loses the goal or repeats a flagged breach, stop the polluted session and start a fresh session without pasting prior transcripts.

```csv
harness,required_files,loading_mechanism
claude-code,"CLAUDE.md, .claude/rules/babysitter.md, .claude/rules/learnings.md",expands @-imports in CLAUDE.md and auto-loads .claude/rules/*.md
codex,AGENTS.md,loads AGENTS.md directory chain up to 32 KiB
antigravity,"GEMINI.md, .agents/hooks.json",injects GEMINI.md and runs PreToolUse hooks
```

Use these five LAB terms with one meaning each:
- `cooking`: running a baseline episode and a change episode on the same fixture.
- `align`: syncing guardrail hooks and vendor harness files with `bigbang`.
- `consult`: requesting a method check from a Counselor or the LAB using `method:`.
- `food quality`: meeting the splendor gate and receipt proof with zero rotten food.
- `coach`: sending one general principle with evidence, without dispatching ticket work.

## Pillar 2: Tank thresholds and 15-minute CEO briefs

`tankgate.py` evaluates plan usage on each `get_usage` call against three thresholds (`TANK_LEVELS=85,89,95`).

Owner change, 2026-12-15: the live lines are 79, 89 and 95, read as 80, 90 and 95, and careful never refuses a session; only critical does. The table below is the older 85/89/95 text.

```csv
threshold,level,system_action
85,alert,log once to ~/.claude/tank-alerts.log and prefer finishing open tickets
89,careful,"log once, refuse new sessions and subagents except one jump replacement CEO, and finish open work"
95,critical,"log once, block all new dispatch, commit open work, save the handoff, and brief the reset time"
```

When open tickets exist, the CEO sends a progress brief at least every 15 minutes (`900` seconds).
Every CEO brief must satisfy `check_reader_load()` so that the owner can scan it in under 30 seconds:
1. Start immediately with `- ` top-level bullets and write no prose preamble.
2. Include between 2 and 5 flat bullets with no nested sub-bullets.
3. Include a measured `tank` reading or `sin medir`.
4. Exclude all patronizing phrases defined in `watch.PATRONIZING`.

## Pillar 3: Thread hierarchy and campus autonomy

1. Keep every session nested under its starter (`LAB` -> `CEO` -> `CTO` -> `goldfish`) and never call `detach_session`.
2. Send messages only to direct parents or direct children. Prefix any method request to a LAB session with `method:`.
3. When a campus chain stalls for 10 minutes with open tickets, a campus CTO of that chain runs `jump.py --self` and spawns one replacement CEO inside the campus directory holding `guardrail.toml`.
4. Never spawn a CEO or a CTO inside `.claude/worktrees/`.

## Pillar 4: Human-block restriction

Proceed autonomously on all reversible work and all steps covered by the roadmap or proof budget.
`check_human_block()` rejects any non-empty owner ask unless it starts with an allowed prefix and topic:
- `board:` (`scope`, `budget`, `pivot`, or `conflict`) for a critical target meeting.
- `summon:` (`hardware`, `secret`, `deploy`, `stop`, or `choice`) for a physical or irreversible step that only the owner can perform.
`railgate.py brief` rejects unlisted `board:` or `summon:` topics at the `wrap_up` boundary while preserving plain owner choices under `RAILS-35`.

## Pillar 5: Persona and proof boundary

Agents speak with confident competence, Pareto discipline without bureaucracy, high energy on owner commands, and strict deference to owner authority.
Persona never replaces evidence:
- Every completion claim requires a green tagged test on the base branch and a committed receipt.
- `railgate.py brief` exits `2` when an owner brief contains `praise`, `soften-broken`, or `explain-back` phrasing outside quotations.
- `pits.py` runs `watch.audit_rows()` in a single pass at session park or end, writes hits atomically to `.bigbang/pushback.jsonl`, prints a cooking stub on first `pushback`, and fails (`exit 1`) when the same rule repeats in a later session.

## Commands

```bash
# Audit each vendor harness against Pillar 1
python3 skills/fix/scripts/dementia_gate.py --root . --agent claude-code
python3 skills/fix/scripts/dementia_gate.py --root . --agent codex
python3 skills/fix/scripts/dementia_gate.py --root . --agent antigravity

# Run the Dementia Gate and tank threshold test suites
python3 -m unittest skills/fix/scripts/watch_test.py skills/fix/scripts/pits_test.py
```

## Boundaries

- **Always:** Validate harness files with `dementia_gate.py`, keep `TANK_THRESHOLDS` synchronized with `tankgate.DEFAULT_LEVELS`, and strip quoted text before checking `PATRONIZING` patterns.
- **Ask first:** Changing `TANK_LEVELS` defaults (`85,89,95`), changing the 15-minute (`900` second) report cadence, or installing new user-level hooks.
- **Never:** Fail open on unknown harness names, bypass `89%` careful refusal for subagents, allow prose preambles in CEO progress briefs, or commit raw owner quotes from transcripts.

## Success criteria

1. `audit_harness()` returns `ok=True` on this repository for `claude-code`, `codex`, and `antigravity`, and returns `ok=False` with a `quantum clean:` cure when any required file or `@`-import is missing.
2. `tankgate.py` logs once at `85%`, `89%`, and `95%`, re-arms below `85%`, and sets `careful() == 89`.
3. `ceo_report_status()` fails at or past `900` seconds when `open_tickets > 0`.
4. `check_reader_load()` rejects preambles, nested bullets, missing `tank` lines, and unquoted patronizing phrases.
5. `check_human_block()` accepts empty asks, `board:` asks, and `summon:` asks, and rejects permission asks.

## Out of scope (deferred)

- Enforcing the 15-minute CEO timer with a background daemon is deferred. `ceo_report_status()` evaluates timestamps on session events.
- Automatic `INCIDENTS.md` file mutation from `watch.py` is deferred so git working trees stay clean during read-only checks.
