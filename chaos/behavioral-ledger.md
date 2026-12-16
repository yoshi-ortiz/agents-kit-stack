# Behavioral ledger

The owner's requests from the "Behavioral" session (transcript `e4566faa`, 2026-11-29 to 2026-12-01) and its
handoff, each matched to what holds it on `dev`. Status `closed` means a tagged test is green. A behaviour
change stays `unproven` until a cold session runs it (rotten food).

Costs are input tokens that `fix pits` measured on the 40 most recent homelab transcripts, replayed in a scratch
copy of the campus on 2026-12-01. They are per session, not totals.

| # | Owner's words (date) | Holds it on dev | Test | Cost measured | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | "the tank emptied before delivery, we're on dementia" (11-30) | RAILS-10 derail ratio in `fix pits`; runbook step 4 "End state" | `test_RAILS_10_dropped_end_state_prints_derail_and_breaches_only_when_it_rises` | 156M, 66M, 53M, 31M, 17M input after the first turn that skipped the end state | closed, unproven cold |
| 2 | "we need a clear lab benchmark and behavioral model to stop drowning tokens" (12-01) | `spend:` input per live ticket in `bigbang brief`; `[budget]` gate in the burndown probe; pits failures ranked by cost (`contracts.py`) | `test_budget_gate_fails_over_per_ticket_and_flat_burndown`, `test_contracts_table_is_rendered_from_the_declarations` | LAB: 5.6M input per live ticket | closed, `[budget]` values are the owner's |
| 3 | "the tank emptied before delivery" (11-30) | RAILS-27 context cap, now read from the role spec in `vendors.toml` | `test_RAILS_27_cto_context_past_the_cap_must_hand_off` | 15.8M, 10.2M, 6.9M input above 250k | closed |
| 4 | "seems we're lacking some agentic graph to make progress" (11-30) | `bigbang brief` Load section: each role's `first: load` skills and the campus's domain skills | `test_campus_projection_compiles_once_and_brief_names_role_loads` | unmeasured | closed, unproven cold |
| 5 | "deliver at least one ponytail highlevel win" (11-30) | RAILS-13; ponytail is in the cto and goldfish `load` of the role spec | `test_RAILS_13_shot_first_load_ignored_fails` | unmeasured | closed; the homelab win is the campus's |
| 6 | "goldfishes must be sonnet low or haiku" (11-30) | RAILS-18 through the role spec tiers, now with Codex tiers (terra low, luna) | `test_RAILS_18_goldfish_above_sonnet_low_fails`, `test_contracts_table_is_rendered_from_the_declarations` | unmeasured | closed |
| 7 | "still blocking on me as human (wrong)" (11-30); "subordinates are still blocking on me" (11-30) | RAILS-2, RAILS-16, RAILS-21; RAILS-11 fails an owner question while a declared tool never ran | `test_RAILS_2_same_owner_question_twice_fails`, `test_RAILS_21_subordinate_asking_the_owner_fails`, `test_RAILS_11_declared_tools_report_and_unused_tool_owner_question_fails` | unmeasured | closed |
| 8 | "we need other kinds of formal receipts, like backend model upgrades, bug clearance" (11-30) | RAILS-17 receipt kinds | `test_RAILS_17_receipt_kinds_name_their_evidence` | none | closed |
| 9 | "wtf, an old ceo woke up" (11-30) | RAILS-20 zombie services | `test_RAILS_20_background_service_outliving_two_wakes_fails` | unmeasured | closed |
| 10 | "finis TODOs" (11-29): TODO.md RAILS-8 to 11 | RAILS-8 owner stars, RAILS-9 cold-run record, RAILS-10, RAILS-11 `[tools]` | `test_RAILS_8_brief_prints_owner_stars`, `test_RAILS_9_method_change_needs_a_passing_cold_run`, `test_declared_tools_read_installed_or_missing` | none | closed; `ROADMAP.md` rows are the owner's |
| 11 | Handoff "not done": Gemini names live only in the runbook | Template is the source; the LAB stamps its runbooks | `test_lab_runbooks_are_stamped_from_the_templates` | none | closed |
| 12 | Handoff "not verified": what `antipatterns/` on `codex/restructure` says | The file is empty (0 bytes); the branch's incidents are already on dev | none | none | closed, nothing to port |
| 13 | "close all gaps. full golliath win" (11-30, RAILS-23 commit) | RAILS-23 to 26 are scoped rows only: no code, no tagged test | none | unmeasured | open: Codex native rollouts; RAILS-24 and 26 need `bigbang --paid` |
| 14 | "coach the CEO to deliver the complete mvps" (11-30) | Campus fact: homelab burndown live 14/25 | homelab's own | 58M input for one ticket moved | open, the campus's |
| 15 | Handoff "not done": splendor drift, 6 of 8 base commits name no ticket | Codex's commits; no history rewrite | `test_drift_counts_base_commits_that_burn_no_ticket` | none | open; clears at the next burndown row |
| 16 | "the sidebar is fucked. we have required to make frontend fixes first" (12-01) | `kind: ui` receipts need `layout.txt` from `skills/suite/bigbang/overlap.js` reading `overlaps: 0` | `test_RAILS_17_receipt_kinds_name_their_evidence`, `test_overlap_probe_finds_a_covered_time_and_a_spilled_detail` | none | closed; the sidebar fix is homelab's |
| 17 | "CEO is focusing too much on quotes and not in grounded instinct" (12-01) | Babysitter "Grounded instinct"; ROADMAP and prototype templates drop quote mining | runbook stamp test | old chain: 8 (CEO) and 12 (CTO) quote edits | closed, unproven cold |
| 18 | "we just require to make substancial progress with each session tank shot" (12-01) | Babysitter "Every shot moves the burndown"; `[budget] flat_stop`; measured startup share in `spend:` | `test_brief_links_receipts_and_status_shots` | startup is 58 to 74% of each role's input | closed, unproven cold |
| 19 | Cold run 2026-12-01 | `shot ROADMAP.md` now reads as a CEO; `first: load` lines bind to their role; a cold shot that leaves the earlier chain open fails | `test_RAILS_13_shot_first_load_ignored_fails`, `test_cold_shot_leaving_the_earlier_chain_open_fails` | none | closed |

## Confirmed coaching changes, 2026-12-01

The owner confirmed evidence-backed coaching, a prompt matched to the receiver's next action, Cooking against a strong working baseline, and natural Spanish with campus domain terms. Prompts carry the goal, change, evidence and the decision or acceptance step. LAB waits for a CEO message only in a `fix pits` dementia intervention, until the next action shows whether recovery worked.

The [babysitter runbook](../skills/suite/babysitter.md) owns the message and Cooking rules. The [fix skill](../skills/fix/SKILL.md) owns the diagnostic wait and cold acceptance. Status: implemented in the working tree, unproven cold. Verify the receiver's action, functional result and spend, including Spanish terminology after an English internal handoff.

The shot handoff records the accepted scope, checkout state, exact checks and last result. The reader rechecks evidence when its inputs change and gets the next acceptance action last. The brief shows the cached handoff status and requires a burndown snapshot for the current base and roadmap.

## Attempts

| Idea | Baseline → result | Verdict | Why |
| --- | --- | --- | --- |
| Derail compared with the previous pits row of any role | 1-turn goldfish rows set the CTO baseline to 0% | changed | A goldfish row is no baseline for a 92-turn CTO. Now compared with the previous row of the same role. |
| Cold CEO measured from the goldfish transcript `7864c22f` | 5.6M reported as the CEO | corrected | The ledger names `7864c22f` swe-mvp0a-18; the CEO is `840958d6` at 2.09M. |
| Domain skills made model-visible per campus | contract #2 conflict | not built | `first: load` lines in the brief reach the same skills at zero startup tokens. |
