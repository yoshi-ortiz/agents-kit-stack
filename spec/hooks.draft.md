---
title: "Hooks: what each one runs, as expectations"
date: 2026-12-17
status: proposed
---

# Hooks specification (draft)

Rule (owner, 2026-12-17): "hacer el spec de los hooks y no implementarlos sin saber qué es lo que corren, porque va a pasar lo mismo de que estaban duplicando la respuesta." A hook is built or changed only after its row here says what it reads, what it does and whether it blocks. The rows below are read from the registered list in `skills/fix/scripts/register_hooks.py` and each script's own first docstring line; `effect` is `audit` when the docstring says so, `blocks` when it says block, deny or refuse, and `unstated` otherwise. Nothing was run to fill this table.

## Expectations for every hook

```csv
id,expectation,check,status
HOOK-1,A hook that blocks blocks once per stop; the retry passes,grep stop_hook_active skills/fix/scripts/*.py,built
HOOK-2,A blocking Stop hook never forces a full resend of a reply that already follows the owner's format,prosegate_test.py PROSE_4,built for prosegate only
HOOK-3,An audit hook only logs and returns 0 on every error,each gate's test,built for the audit gates
HOOK-4,A hook that writes a file writes only its own session's line and skips probe ids,shiftwrite_test.py,built for shiftwrite only
HOOK-5,Every hook has a row below before it is registered,register_hooks.py HOOKS against this table,proposed
HOOK-6,A probe of every hook must not write to the real checkout,register_hooks_test.py,proposed
```

## Registered hooks

```csv
event,matcher,command,effect,first docstring line
"PreToolUse","Edit|Write|NotebookEdit","proposalgate.py","blocks","proposalgate: the board changes only through the After state. PreToolUse hook on Edit, Write and NotebookEdit."
"PreToolUse","Edit|Write|NotebookEdit|Bash","drift_gate.py --claude-hook","blocks","from dataclasses import dataclass"
"PreToolUse","SendMessage|mcp__ccd_session_mgmt__send_message","babysitgate.py","blocks","babysitgate: a coaching message to a peer asks for an echo, or it is refused (owner facepalm, 2026-12-15)."
"PreToolUse","Edit|Write|NotebookEdit|Bash","railgate.py campus-work","audit","railgate: enforce a rail at the tool boundary, not in the model's discretion, from the contract list's checks."
"PreToolUse","mcp__ccd_session__start_session|mcp__ccd_session__hand_off_to_session","railgate.py session","audit","railgate: enforce a rail at the tool boundary, not in the model's discretion, from the contract list's checks."
"UserPromptSubmit","*","facepalm.py hook","blocks","facepalm: log each owner-named mistake in its own per-session file, count across sessions, and say when a rule is learned."
"Stop","*","facepalm.py stop","blocks","facepalm: log each owner-named mistake in its own per-session file, count across sessions, and say when a rule is learned."
"PreToolUse","mcp__ccd_turn__wrap_up","railgate.py brief","audit","railgate: enforce a rail at the tool boundary, not in the model's discretion, from the contract list's checks."
"PreToolUse","Bash","railgate.py release","audit","railgate: enforce a rail at the tool boundary, not in the model's discretion, from the contract list's checks."
"Stop","*","railgate.py curated","audit","railgate: enforce a rail at the tool boundary, not in the model's discretion, from the contract list's checks."
"Stop","*","uigate.py","blocks","uigate: a claim about what the board shows needs a passing UI test of the app as it is now."
"Stop","*","preachgate.py","blocks","preachgate: stop a claim that a behavior is enforced when `coverage.py` says nothing observes it."
"Stop","*","preachgate.py log","blocks","preachgate: stop a claim that a behavior is enforced when `coverage.py` says nothing observes it."
"Stop","*","askgate.py","blocks","askgate: count the assistant turns that end by asking, and block one that asks right after the owner gave the order."
"Stop","*","tankclaimgate.py","blocks","tankclaimgate: block a reply that states a tank percent the stored plan reading does not back, once."
"Stop","*","prosegate.py","blocks","prosegate: block a final reply that carries a long prose paragraph, once; the owner wants results, not prose."
"Stop","*","behavioral_outcomes.py hook --host claude","unstated","behavioral_outcomes: agent-agnostic behavioral model engine, vendor calibration, and host adapters."
"Stop","*","grantgate.py","blocks","grantgate: an approval the owner already typed is the confirmation. A reply that asks for it again is blocked, with his own words."
"Stop","*","handoffgate.py","audit","handoffgate: audit only. A reply that shares no word with the handoff's one `Goliath:` line is logged; nothing is ever blocked."
"Stop","*","lapgate.py hook","audit","lapgate: the lap gate's lost-goal check compiled from its fence, replayed on saved transcripts at $0."
"Stop","*","handoffsync.py","unstated","handoffsync: at session close, list this session's branch, worktree path and commits not in `dev`. Audit only: it lists, never deletes or merges."
"Stop","*","avalanchegate.py","audit","avalanchegate: audit only. With a spec in the project, a final reply over 120 words that names no artifact is logged as `avalanche`."
"Stop","*","shiftwrite.py","audit","shiftwrite: audit only. At a Stop it appends or updates this session's `Shift` line in .harness/handoff.md; it never blocks."
"PreToolUse","Bash","mergegate.py","audit","mergegate: audit only. A `git merge` run in a turn where the owner's last words do not mention merging is logged; nothing is blocked."
```

## Not known

- `unstated` rows: the script says neither audit nor block in its docstring; read the code before relying on them.
- Which hooks produced the extra duplicate reply seen in this conversation beyond `prosegate.py` is not measured; no transcript was replayed.
- `effect` is a keyword match on the first docstring, so it can be wrong: it marks `railgate.py` rows `audit` because the docstring says audit, and `drift_gate.py` shows a code line because that script has no docstring. Read the script before trusting a row; the owner confirms each `effect`.
