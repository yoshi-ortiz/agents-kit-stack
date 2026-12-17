My usage limit was reached, so this ends here with the last gate unfinished and nothing from this stretch committed.

**Done:**
- **Hook registered:** `babysitgate` is now written into `.claude/settings.json` and the registration check passes. That file is modified and not committed.
- **Earlier commits:**
  - `a356bed`: spec gate in `determdinistic.py`.
  - `003be59`: babysit gate.
  - `66b5509`: reverted the antipattern entries after your "rather a facepalm".
- **Plan doc:** `docs/health-reports/architecture-contract-first-2026-12-16.md` has the contract-first plan.

**In progress, not committed:** the gate that refuses a Genius started from the LAB into a campus (audit item #5). I added the rule to `skills/fix/scripts/railgate.py` and a red test to `skills/fix/scripts/watch_test.py`. Running `watch_test` and `pits_test` together gave 135 tests with 1 failure and 2 errors.
- **2 errors:** both are in `ManagerNeverUnderLab`, my new test and the existing Manager test. I did not diagnose them. The likely cause is that my test sits in a class without the setup it needs, but I haven't confirmed it.
- **1 failure:** `test_REF_21` says `guardrail.toml` doesn't list `babysitgate_test.py`. It fails on the committed code too, so it came from `003be59`. The fix is to add that test to the REF-10 list in `guardrail.toml`. Your "yes, go" covers it, but I haven't made the edit.

**Not started:**
- The ask-instead-of-build Stop gate (audit item #1).
- The open owner-questions ledger (item #2).
- Adding `[spec_rows]` to the campus `guardrail.toml` (item #4).
- The per-role brief that replaces the long `AGENTS.md` and `babysitter.md` loading, with its cooking record.

**CTO and goldfish:** the CTO is still waiting on its two goldfish cards, which need your click in its session, and on its install and Portal-rule S2 questions. I stopped the two goldfish I wrongly started, and their worktrees remain.

TLDR: Se acabó el límite de uso: dejé la regla de goldfish a medias con 3 pruebas fallando y sin commit; faltan cuatro piezas.
