The project is failing because the behavior contract is mostly prose, and only a few of its rules are checked at the tool. The plan is in [architecture-contract-first-2026-12-16.md](/Users/bebote-pro/Development/cyber-skills/docs/health-reports/architecture-contract-first-2026-12-16.md). It changes no code.

**Numbers from the repo:**
- **Behavior rows:** `coverage.py table` shows 136 rows, and 80 have no observer.
- **Runbooks:** `preachgate.py runbooks` reads all 20 as `prose`, so no runbook has a gate checked.
- **Context load:** every session loads about 27 KB of rules before any work (`AGENTS.md`, `babysitter.md`, `learnings.md`, global rules). Long, old rules lose to short, recent instructions, which matches the patronizing and restating you see.
- **Repeats:** 11 facepalms have no rule at the tool. Each fix this session was a note, so the same mistake came back.

**Two shapes I weighed:**
- **A, prose-first (today):** rules live in files every role loads, and gates are optional hooks.
- **B, contract-first:** one table owns each behavior (role, check, hook, status). A row counts as done only when its check is registered and has failed on a real past mistake. Each role loads only its own rows, under 2 KB.

**I pick B.** It needs no new system, because `coverage.py` is already the table and `register_hooks.py` already registers gates. It adds one owner per behavior, one way to enforce, and a smaller context.

**Limit:** model bias can't be fixed by wording. It can only be blocked at the tool, so rows with no tool-level check will keep failing.

**Next, in order (all in the LAB, none touching the campus):**
1. Gates for the three open audit items, each with a red test first.
2. Register `babysitgate` in your settings (`python3 skills/fix/scripts/register_hooks.py --write`).
3. A per-role brief generated from the table. This edits how `AGENTS.md` and `babysitter.md` load, so it needs your yes and a cooking record.

Do you want me to start with step 3's yes, or build the gates first?

TLDR: Falla porque casi todo es prosa sin bloqueo; propongo una tabla de contrato por rol y puertas reales. Dime si aprobar el cambio de AGENTS.md.
