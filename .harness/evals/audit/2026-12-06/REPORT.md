# Claims audit report, 2026-12-06

Branch `docs/claims-audit`. Bar and rules: [PREREG.md](../PREREG.md), committed before any result. Raw outputs sit beside this file.

## Per step

| Step | Ran | Result |
| --- | --- | --- |
| 1 Pre-register | yes | `PREREG.md` is the first audit commit |
| 2 Claim ledger | yes | `context/claims.csv`, 91 rows (65 contract, 26 claim). Verdicts: 61 backed, 17 refuted, 13 unfalsifiable. `claims.py check` still fails on 4 `GOAL.md` lines that say "cured" |
| 3 Raw evidence | yes | 105 transcripts since 2026-11-27, 8.8k calls, 1.9G input tokens. Owner repeats by the pre-registered exact rule: 1 in 165 homelab-infra owner turns (a re-sent `CEO shot ROADMAP.md`), 0 in 282 cyber-skills turns. The looser overlap rule, not pre-registered: 3 and 0. The incident text "the owner repeated the order four/five times" is not reproduced by either rule |
| 4 Gate audit | yes | see `gates/verdicts.md`: 22 seeded fixtures (18 as expected, 4 misses, 0 false fires), 1,587 replayed calls, 301 sessions through the drift gate |
| 5 `[cured]` | yes | implemented as `claims.py probe cured`, read-only, a measure and not a gate. Last 10 homelab-infra sessions: owner-as-hands 3, owner-as-janitor 0 (proxies, raw rows in `ledger/raw/G-1.txt`). Bar missed, so refuted on a tuned campus |
| 6 Cold proof | **not run** | the tank read 79% of 5 hours with 3h left and the careful line is 89; a cold CEO chain burned 33 to 92 in 5h before (incident 17). The campus is also the tuned one, so it could only return `not refuted` |
| 7 Other-vendor labeling | **not run** | you declined; no transcript content left the machine |
| 8 Doc text | partly | three false statements corrected (`railgate.py`, `receiptgate.py`, `SPEC.md` criterion 4). `GOAL.md` headline untouched; a patch is in `owner-patches/` |

## Findings that change what the docs may say

- Headline: `probe:cured` and `probe:flat-waste` both refute "cured" as a fact today; `pits.jsonl` shows 61% of its input in sessions with derail at or above 0.5.
- `drift_gate --claude-hook` always allows (retired 2026-12-03), so "Dementia is gated" holds on Antigravity only.
- `railgate session`: detach and LAB-message rules allow every call because `~/.claude/tree.json` does not exist here.
- `receiptgate` only looks in `<cwd>/receipts/`: inert for this repo's `rail/evals/receipts`.
- `railgate brief`: patronizing detector is 3 regexes; a short English brief to a Spanish owner passes.
- 8 contract checks fail when run one test at a time (the project's own `-k _<id>_` selection) and pass in the whole file: `ModuleNotFoundError` for a sibling module.
- `Agent context spec` check (`persona_test.py`) fails against the current `AGENTS.md` and is outside the guardrail test command, so no gate sees it.
- 12 of 16 cooking records are `provisional`, 1 `kept provisionally`: `probe:cooking-kept` refutes "kept only on a better measured reward".
- 1 of 5 commits to `guardrail.toml` has no `Owner-Approved` trailer (`d5b35f1`).
- `packages.py` verify fails on this machine (5 problems, codex missing @kit plugins).

## Tests

Full `guardrail.toml` test command: 285 tests, 1 failure (`test_REF_21`), which exists only because `guardrail.toml` does not yet list `claims_test.py`. With `owner-patches/guardrail.toml.patch` applied, that coverage check returns ok (checked on a copy). Not re-run end to end with the patch in place.

## Left to the owner

- Keep "cured for life" as a goal or a fact; the headline wording; the final scope. Evidence: `G-1`, `G-2`, the findings above.
- Apply `owner-patches/*.patch` (guardrail, contracts, GOAL headline) with an `Owner-Approved` trailer.
- Start the cold proof after the window resets.
