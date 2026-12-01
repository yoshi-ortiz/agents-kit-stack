# Contracts

Principles hold only when something checks them. Each contract is a rule, the test or probe that fails when
it breaks, and what a breach looks like in a shot. Words are defined in [GLOSSARY.md](../GLOSSARY.md).
A principle with no check is a wish: it stays out of this table until it has one.

| Contract | Rule | Check | Breach |
| --- | --- | --- | --- |
| Splendor | Every top-level path has a home, no live ticket leaves a TODO, every receipt has a capture, no drift, no worktree or branch left over once merged | `test_RAILS_1_splendor_gate_fails_on_strays_leftovers_and_bare_receipts`, `test_tidy_fails_on_merged_worktrees_and_branches` | a checkout with stray files or a live ticket nobody can see |
| Agent context spec | `AGENTS.md` names **Cyber Yoshi**; `GLOSSARY.md` defines each method word with an `_Avoid_` line and a **plain word** | `test_agent_context_names_the_persona_and_plain_words` | a session loses the persona or hands slang to an end user |
| Pushback is logged | Each **pushback** leaves an **incident**, a **hallucination** if a false fact caused it, and a **ticket** for its rail | runbook: fix pits "Pushback" | the same pushback in two shots |
| Live means proven | A **ticket** is live only when its tagged test is green on base and its **receipt** is committed | `test_live_needs_a_committed_receipt` | a brief calls a ticket done from a report |
| Deterministic spend | Token numbers in a **brief** come from the **pits** ledger, never an estimate | `test_brief_links_receipts_and_status_shots` | a brief states tokens with no `spend:` line |
| Owner stars | `bigbang brief` prints `splendor: <mean>/5` from the owner's `receipts/<id>/stars.json`; a rating by anyone else is ignored and listed | `test_RAILS_8_brief_prints_owner_stars` | an agent grading its own delivery |
| Spend budget | A campus `[budget]` stops dispatch when input per live ticket passes `per_live_ticket` or the burndown stays flat for `flat_stop` input tokens | `test_budget_gate_fails_over_per_ticket_and_flat_burndown` | a chain keeps spending while the burndown is flat |
| Cooked before served | A base commit that changes a skill, a runbook, a template or the glossary carries `Cold-Run: <path>` to a committed `evals/cold/` record with `verdict: pass` | `test_RAILS_9_method_change_needs_a_passing_cold_run` | a runbook change lands with no cold session behind it |
| Measured waste | A runbook change is kept only if its **pits** numbers drop | `test_pareto_splits_startup_from_growth_and_counts_wakes` | a change lands with no before and after |
| One contract list | Each contract is declared once in `skills/fix/scripts/contracts.py`; this table and the pits breaches come from it | `test_contracts_table_is_rendered_from_the_declarations` | a rule edited in one file and stale in another |
| Codex transcript visibility | Response-item messages and tool calls feed Pits without counting injected context or duplicate user events as wakes | `test_RAILS_22_codex_turns_tools_and_repeated_questions_are_visible` | measured Codex calls with zero owner turns and no tool results |
| No drift | Base commits during an **epic** name its **tickets**; a harness rollout carries `Bigbang-Rail: <suite sha>` instead | `test_drift_counts_base_commits_that_burn_no_ticket` | `drift:` above 0 while tickets are open |
| One writer per worktree | A **goldfish** writes from its own **worktree**; the main checkout stays on base | `test_worktree_graph_one_writer_per_worktree`, `test_shared_checkout_stays_on_base_while_sessions_run` | two agents edit one checkout |
| Nested goldfish | Goldfish start as nested sessions the owner can see; a subagent only after a refused start | `test_RAILS_6_goldfish_subagents_without_a_refused_start_fail` | goldfish missing from the session tree |
| Progress never dropped | No worktree holds uncommitted work without a live session; `end` and `park` need a clean worktree | `test_RAILS_7_worktree_progress_is_never_dropped` | a worktree left dirty after its session ended |
| Per-ticket locks | Goldfish run in parallel up to `[loop] swe`, never two on one **ticket** | `test_goldfish_run_in_parallel_per_ticket_up_to_the_cap` | two sessions report the same ticket |
| Compare-and-swap landing | A branch lands only on the base tip it was tested on, never stacked | `test_stacked_branch_and_stale_merge_fail` | a merge without the current base tip |
| Fixes travel | An unedited **runbook** follows its template on the next run; the LAB stamps its own runbooks too | `test_unedited_runbooks_follow_the_template_and_edited_ones_stay`, `test_lab_runbooks_are_stamped_from_the_templates` | a project runs a stale protocol |
| Flow umbrellas | Every **runbook** sits under one **flow** and one eval skill | `test_every_runbook_sits_under_one_flow_and_one_eval_skill` | a runbook nobody owns |
| Notes are facts | Project **notes** exist when named and never override a runbook | `test_loop_notes_must_exist` | a notes file carries protocol |
| Headless, few browsers | Browser MCP servers run headless, at most `[devenv] browsers` at once | `test_browser_mcp_gets_headless_and_browsers_are_capped` | windows pop up during a shot |
| Domains reach every agent | A campus's domains compile once into each agent's MCP config; `bigbang brief` names each role's `first: load` skills and the domain skills | `test_campus_projection_compiles_once_and_brief_names_role_loads` | a domain skill no session ever loads |
| Never block on the owner | Reversible work proceeds; only **owner steps** are asked, once, then parked | `test_RAILS_2_same_owner_question_twice_fails` | the same question in two briefs |
| Gates ask for experiments | A blocked **safety gate** gets the smallest non-destructive experiment | `test_RAILS_3_owner_asked_for_evidence_a_safety_gate_names_fails` | a request for evidence an experiment could produce |
| Sharpened briefs | Every brief down the chain answers sharpen's four questions | `test_RAILS_4_unsharpened_goldfish_brief_fails` | a brief with no raw evidence or outside check |
| Wake budget | One **wake** per delivery; nobody messages a running role from outside the chain | `test_RAILS_5_peer_wakes_above_deliveries_fail` | `peer` wakes dominate a pits report |
| CEO delegates | A CEO shot starts a CTO and never merges, commits or pushes itself | `test_RAILS_12_ceo_doing_build_work_fails` | a CEO transcript with `git merge` |
| Shot loads its skills | Each `first: load /<skill>` that `bigbang brief` prints is loaded and named in every brief | `test_RAILS_13_shot_first_load_ignored_fails` | a shot that never loads the printed skill |
| Armed wake | A CEO or CTO that starts a session arms a wake before its turn ends | `test_RAILS_14_chain_started_without_a_wake_fails` | a chain that stalls on a silent child |
| Parallel goldfish | A CTO keeps up to `[loop] swe` goldfish running, subagent fallbacks included | `test_RAILS_15_cto_running_goldfish_one_at_a_time_fails` | one goldfish per turn while swe allows more |
| No owner cards | A refused start retries in the next turn a goldfish report wakes; no role proposes a card | `test_RAILS_16_start_card_left_for_the_owner_fails` | the owner asked to click a card |
| Receipts fit the work | `journey.md` names `kind:` ui, cli, fix or upgrade, and the gate checks that kind's evidence; a ui receipt adds `layout.txt` from `skills/suite/bigbang/overlap.js` reading `overlaps: 0` at each width | `test_RAILS_17_receipt_kinds_name_their_evidence`, `test_overlap_probe_finds_a_covered_time_and_a_spilled_detail` | a backend or bug ticket proved by a screenshot; a sidebar whose menu covers its time, passed by a screenshot |
| Cheap goldfish | Goldfish run at the role spec tier: the mid tier with effort low; the small tier only for CLI chores | `test_RAILS_18_goldfish_above_sonnet_low_fails` | an Opus or high-effort goldfish |
| Progress is visible | Child tickets under an epic ticket count in the burndown; an id outside `[ids] pattern` fails | `test_RAILS_19_child_tickets_count_and_hidden_ids_fail` | `live 0/4` while children ship |
| One chain, no zombie services | A cold CEO shot archives the earlier chain; services run under the campus task runner | `test_RAILS_20_background_service_outliving_two_wakes_fails` | a day-old chain wakes when its tunnel dies |
| Cold shot archives the old chain | A CEO that starts a chain while a listing shows sessions of an earlier chain archives them | `test_cold_shot_leaving_the_earlier_chain_open_fails` | the old CTO wakes beside the new one |
| The tank is context | A CTO or goldfish hands off to a fresh session at its role spec `context_cap` input tokens per call | `test_RAILS_27_cto_context_past_the_cap_must_hand_off` | a CTO growing to 360k over 200 calls |
| End state restated | Each turn names the epic or a ticket id from the campus `ROADMAP.md`; the derail ratio (input after the first turn that skips it) may not rise above the previous pits row of the same role | `test_RAILS_10_dropped_end_state_prints_derail_and_breaches_only_when_it_rises` | a CTO polishing a logger for 100 turns while the epic waits |
| Tools before the owner | A role asks the owner nothing while a tool the campus declares under `[tools]` never ran in that session; bigbang reports each declared tool installed or missing | `test_RAILS_11_declared_tools_report_and_unused_tool_owner_question_fails`, `test_declared_tools_read_installed_or_missing` | the owner asked for a reading a declared CLI gives |
| Only the CEO asks the owner | A CTO or goldfish never sets an owner question; owner-only steps go up in its report | `test_RAILS_21_subordinate_asking_the_owner_fails` | the owner answers a CTO's box |

## Value contracts (declared, checks pending)

These are the promises the suite makes to every **campus**. Each names its check. An item stays here, not in the
table above, until its check is a test or a probe.

- **Splendor.** Promise: Each **delivery** is a **live** result the owner can show: a committed **receipt**, a neat checkout, a lean token cost, plain words, held **safety gates**, and **stars**. Check: structure: the splendor gate (done). Receipt: `test_live_needs_a_committed_receipt` (done). Tokens: `spend:` line (done). Stars: `bigbang brief` prints `splendor: n/5` or `unrated` (done, RAILS-8). Plain words: `persona_test.py` (done). Gates: each campus's own (done). Breach: rotten food.
- **Rotten food.** Promise: A skill, runbook or glossary change is done only when a cold run passes. A breach opens an **incident** and a fix **ticket** in the LAB campus in the same **shot**, and the session is **decontaminated**. Check: the splendor gate's `cold` check: a `Cold-Run:` trailer to a passing `evals/cold/` record (done, RAILS-9). Breach: a change merged with no cold run.
- **Dementia.** Promise: Recover the campus goal, context and acceptance walk from the roadmap and cached handoff. Re-rail when progress stays flat or a flagged breach persists. Close the shot as soon as functional before-and-after evidence passes. Check: `fix pits` detects a rising derail ratio (RAILS-10) and owner questions with an unused declared tool (RAILS-11). Cold review checks functional proof and recovery across handoffs (RAILS-9). Breach: loss of the goal or its campus context, or persistence of an evidence-backed antipattern after it was flagged.
- **Light engine.** Promise: The always-loaded context is small and deterministic. Code does the repeatable work. Check: the `shot:` lines per vendor (done), compared with the previous shot. Breach: a vendor's startup tokens rise with no stated reason.
- **Invokable catalog.** Promise: `PACK.md` is curated and loads nothing cold; any entry loads by name. Check: `verify` per agent (done). Breach: a catalog skill in a cold context window.
- **Tools are declared.** Promise: A campus declares the MCP servers and CLI tools its sessions use, and `verify` reports each as declared, installed or missing. Check: `[tools]` in `guardrail.toml`, one source that `kit` writes into each vendor's own config (`.mcp.json`, `.codex/config.toml`, the Antigravity file) (done, RAILS-11). CLI commands stay in the campus's `AGENTS.md` under Commands. Breach: a session picks a tool the campus never declared, or opens desktop windows.

Baselines come from the campus's own previous delivery, never an invented floor: tokens must not rise and
stars must not fall without a stated reason.
