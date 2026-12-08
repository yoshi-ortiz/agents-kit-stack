# Observable audits, v0.0.8 spec

An observable audit is a check whose verdict a third party can read. v0.0.8 replaces the behaviors an agent only claims to follow with audits that print their result. This file holds the deprecation notice, the migration and the proof each step needs. Words are the [glossary](../GLOSSARY.md)'s.

Status: decided, not built. Every line below is either checked by a named test or marked `unproven`. Nothing is removed yet.

## Definitions

**Observable audit.** A check run by code, never by the model. It prints one line, `audit: <gate> pass|fail <evidence>`, into the session transcript or the ledger. Anyone can read that line without trusting the agent.

**Prose gate.** A `python` fence that opens with `# Interpret as instructions; do not execute`. The model plays the interpreter and reports what it decided. Nothing observes the result.

## Deprecation notice: prose gates

**Status:** advisory, as of 2026-12-07.

**Replacement:** a gate compiled from its own fence by the pseudoCODER generator, with an observable audit line.

**Removal condition:** zero fences carry the marker `# Interpret as instructions; do not execute`. `determdinistic` then fails any fence that does.

**Reason:** a gate the model interprets can be skipped, misread or reported as passed. Months of owner pushback came from rules that were only prose. A hallucinated "I checked" and a real check read the same in a transcript. An audit line does not.

### Migration guide, per fence

1. Find the fence in the inventory (AUDIT-1). It reads `prose`.
2. Run its compiled check in shadow. The check prints audit lines. The model still follows the prose.
3. Replay saved transcripts. The check's verdicts must match what the fence decided. A mismatch means the fence or the check is wrong, and the fence is fixed first.
4. Switch. The fence becomes the source of the check, the marker line goes, and the inventory reads `audited`.
5. Cook the change. It is a method change, so it needs a cooking record.

## The five questions

| Question | Answer |
| --- | --- |
| Does a prose gate still give unique value? | One: it works on a host with no hooks. A fence is still the source, so that value stays. |
| How many consumers? | 16 fences in 14 files. Three are in `skills/suite/worktrees.md`, two in `skills/suite/babysitter.md`, one each in the other twelve. |
| Does a replacement exist? | Not yet. The generator is unbuilt, so this deprecation stays advisory. |
| What does migration cost per fence? | Small. One check, one replay, one cooking record. |
| What does keeping it cost? | Pushback, and tokens spent on an agent that says a gate passed when nothing ran. |

A compulsory date is set only after the first fence has migrated and its replay matches.

## What stays

- The `HALLUCINATIONS.md` log. It records false facts, and each entry names the rail that now checks it. Audits make that rail observable.
- `csv` rule tables. They are data, and the model reads them as data.
- The prose mission line of each method. Prose says why. Code says when.

## What changes in the other specs

- The babysitter header says `reciPYs`: "the model plays the interpreter, nothing runs". That sentence is deprecated. A fence is the source of a check. This is a method file, so the change is a proposal for cooking and is not edited here.
- The `# Interpret as instructions; do not execute` marker moves from "how to read this fence" to "this fence has not migrated yet".

## Release v0.0.8

The release is tagged when the inventory reads `prose: 0`, or when the owner accepts a lower bar.

`python3 skills/fix/scripts/versiongate.py --tag v0.0.8` fails today: `tag v0.0.8 regresses or duplicates highest release v1.2.0`. The old tags `v1.0.0` to `v1.2.0` and `v0.8.0` date from 2026-08-16, before the v2 reset. `v0.0.4` fails the same check and exists only because it was tagged first. The owner picks how to clear this. See the choices below.

The changelog entry is written with the change, under `Deprecated` and `Added`.

## Proof

Tickets: epic AUDIT-0 in [TODO.md](../TODO.md). `unproven`: every behavior above.

## Owner choices

An experiment cannot settle these.

- **How to clear the tag blocker.** Recommended: archive the pre-reset tags (`v0.8.0`, `v1.0.0` to `v1.2.0`) as `archive/<name>`, so `v0.0.x` is monotonic. It touches local tags only if nothing was pushed, and the remote needs a separate check. The alternatives are a floor setting in `guardrail.toml`, or continuing from `v1.3.0`.
- **The version jump.** `v0.0.4` to `v0.0.8` skips three numbers. The gate accepts any higher number. Recommended: accept the skip, and say so in the changelog.
- **The date for compulsory removal.** Recommended: after the first fence migrates and its replay matches.
