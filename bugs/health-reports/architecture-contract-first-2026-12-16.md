# Architecture: make the behavior contract the one owner

Read 2026-12-16 from `python3 skills/fix/scripts/coverage.py table`, `preachgate.py runbooks`, and this session's record. It changes no code.

## What is failing, with numbers
- `coverage.py table`: 136 behavior rows, 80 have no observer (`none`). Fences 1 of 31 observed, rules 12 of 20, terms 33 of 70.
- `preachgate.py runbooks`: all 20 runbooks read `prose`, none has a gate checked.
- Every session loads about 27 KB of rules before work (`AGENTS.md` 7.6 KB, `babysitter.md` 13.4 KB, `learnings.md` 5.8 KB, plus global rules). Models follow a short, recent instruction and drop a long, old one. That fits the drift you see: agents patronize with questions and restate rules while the work stays flat.
- In this session the same mistakes repeated after each fix because the fix was a note, not a block (11 facepalms, none with a rule).

## Two shapes
- **A. Prose-first (today).** Rules live in prose files that every role loads. Gates are optional hooks. A role can know the rule and break it.
- **B. Contract-first.** One table owns behavior: row, role, check command, hook, status. A role loads only its rows (a brief under 2 KB). A row is "done" only when its check is registered and has failed on a real past mistake. Prose files become generated views of the table.

## Pick B, using what exists
`coverage.py` already is the table and `register_hooks.py` already registers gates. So this is not a new system. It is three changes:
1. **One owner per behavior:** the coverage row. Runbook gates cite row ids; prose cannot claim enforcement for a `none` row (`preachgate.py` already blocks that claim).
2. **One way to enforce:** a row's status moves `none` to `observed` to `gated` only with a test that failed first. Built so far: `spec_rows` gate, `babysitgate`. Next by cost to the owner: ask-instead-of-build, open owner questions ledger, Genius-under-LAB refusal.
3. **Least context:** generate a per-role brief from the table (LAB, CTO, goldfish), and load it instead of the three long files. Needs a cooking record because it edits `AGENTS.md` and `babysitter.md` loading.

## What this does not fix
Model bias (asking, restating, overreaching) cannot be removed by wording. It can only be blocked at the tool. Rows with no tool-level check will keep failing.

## Order
1. Gate #1, #2, #5 (each red test first).
2. Register `babysitgate` (`register_hooks.py --write`).
3. The role brief generator, with a cooking record, and your yes for the `AGENTS.md` and `babysitter.md` change.
