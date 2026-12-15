"""contracts: every suite contract declared once. A contract is a rule, the check that enforces it and the breach
a shot shows. A contract that a transcript can prove also has a detector, which fix pits runs, and a cost in input
tokens when the transcript measures one.

`context/contracts.md` holds the table this module renders: `python3 contracts.py --write <contracts.md>`.
The role spec (model tier, effort, context cap, skills to load) is read from skills/kit/bigbang/vendors.toml.
"""
import re
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

VENDORS = Path(__file__).absolute().parent.parent.parent / "kit" / "bigbang" / "vendors.toml"
TABLE_HEAD = ["| Contract | Rule | Check | Breach |", "| --- | --- | --- | --- |"]


def role_spec(path=VENDORS):
    """(roles, tiers): roles from `[roles]`; tiers merged across vendors, {tier: [model substrings]}."""
    data = tomllib.loads(Path(path).read_text())
    tiers = {}
    for entry in data.values():
        if isinstance(entry, dict) and isinstance(entry.get("tiers"), dict):
            for tier, names in entry["tiers"].items():
                tiers.setdefault(tier, []).extend(n.lower() for n in names)
    return data.get("roles", {}), tiers


ROLES, TIERS = role_spec()


def tier_of(model):
    model = str(model).lower()
    return next((t for t in ("small", "mid", "top") if any(n in model for n in TIERS.get(t, ()))), None)


def within_cap(role, model, effort, effort_known=True, brief=""):
    """True when `model` at `effort` sits at or under the role's tier. A tool that takes no effort
    (`effort_known=False`, the Agent tool) passes the effort check; an unknown model fails."""
    spec, tier = ROLES.get(role, {}), tier_of(model)
    if tier == "small" and spec.get("small_for"):
        return bool(re.search(spec["small_for"], brief, re.I))  # Haiku is for CLI chores, not design or code
    order = ["small", "mid", "top"]
    if tier is None or order.index(tier) > order.index(spec.get("tier", "top")):
        return False
    want = spec.get("effort")
    return not want or effort == want or (not effort_known and not effort)


def context_cap(role="cto"):
    return int(ROLES.get(role, {}).get("context_cap", 250_000))


@dataclass(frozen=True)
class Contract:
    name: str
    rule: str
    check: str
    breach: str
    detect: Callable[[dict, dict], list] | None = None  # (measure, settings) -> [(message, tokens or None)]

    def row(self):
        return f"| {self.name} | {self.rule} | {self.check} | {self.breach} |"


def _k(n):
    return f"{n / 1000:.1f}k" if n < 1e6 else f"{n / 1e6:.2f}M"


def _goldfish_subagents(m, s):
    g = m.get("goldfish") or {}
    n = g.get("subagent", 0) - g.get("refused", 0)
    return [(f"goldfish: {n} ran as subagents without a refused session start, so the owner can't see them · "
             "fix: start each goldfish as a nested session (babysitter runbook)", None)] if n > 0 else []


def _repeated(m, s):
    return [(f"owner: asked twice: \"{q}\" · fix: ask once, park the ticket, take the next one (babysitter "
             "\"Never block on the owner\")", None) for q in m.get("repeated", [])]


def _gate_asks(m, s):
    return [(f"safety gate: asked the owner for evidence the {gate} gate names: \"{q}\" · fix: run the smallest "
             "non-destructive experiment that produces it (loop step 8)", None) for gate, q in m.get("gate_asks", [])]


def _unsharp(m, s):
    return [(f"brief: goldfish brief \"{b}\" is unsharpened, it needs `Raw evidence:` and `Outside check:` · "
             "fix: sharpen every brief (babysitter runbook)", None) for b in m.get("unsharp", [])]


def _peer_wakes(m, s):
    peer = m.get("wakes", {}).get("peer", 0)
    if peer <= m.get("deliveries", 0):
        return []
    return [(f"wake budget: {peer} peer wakes for {m.get('deliveries', 0)} deliveries · fix: one wake per "
             "delivery; a supervisor changes runbooks instead of messaging a running role",
             m.get("by_wake", {}).get("peer", 0))]


def _built(m, s):
    return [(f"ceo: did build work itself: `{c}` · fix: the CEO delegates; the CTO merges, commits and pushes "
             "(bigbang SKILL \"Cold shot entry\")", None) for c in m.get("built", [])]


def _unloaded(m, s):
    return [(f"shot: `first: load {x}` was never loaded or passed down · fix: load it, and name it in each "
             "brief", None) for x in m.get("unloaded", [])]


def _unarmed(m, s):
    failures = [(f"wake: the {m['role']} started a session and armed no wake · fix: use the host wait or delivery event "
                 "(babysitter runbook)", None)] if m.get("unarmed") else []
    if m.get("repeated_polls"):
        failures.append((f"wake: {m['repeated_polls']} repeated Codex status polls with unchanged active children · "
                         "fix: use wait_threads for all outstanding thread IDs and reuse the returned cursors", None))
    return failures


def _serial(m, s):
    swe = s.get("swe", 1)
    if not m.get("serial") or swe <= 1:
        return []
    return [(f"goldfish: the cto started {m['serial']} with none running while [loop] swe allows {swe} · fix: "
             "start up to swe goldfish at once on tickets whose files don't overlap (babysitter runbook)", None)]


def _cards(m, s):
    return [(f"card: the {m['role']} left a start card for the owner: \"{c}\" · fix: start it in the next turn "
             "a goldfish report wakes; a card is never an owner ask (babysitter runbook)", None) for c in m.get("cards", [])]


def _heavy(m, s):
    goldfish = ROLES.get("goldfish", {})
    want = f"{goldfish.get('tier', 'mid')} tier with effort {goldfish.get('effort', 'low')}"
    return [(f"model: goldfish \"{h}\" runs above the cap · fix: the {want}; the small tier only for a CLI chore "
             "(role spec in skills/kit/bigbang/vendors.toml; babysitter runbook)", None) for h in m.get("heavy", [])]


def _services(m, s):
    return [(f"background: `{c}` outlived two wakes, so it will wake this session when it dies · fix: run "
             "services through the campus task runner, or stop the task before the turn ends (babysitter runbook)",
             None) for c in m.get("services", [])]


def _context(m, s):
    cap = context_cap(m.get("role") or "cto")
    calls = m.get("calls", [])
    over = [c for c in calls if c > cap]
    if not over or not m.get("capped_role"):
        return []
    return [(f"context: {len(over)} of {len(calls)} calls re-read over {cap // 1000}k tokens, "
             f"{100 * sum(over) // sum(calls)}% of the input · fix: at {cap // 1000}k write the handoff "
             "(state, open tickets, next step), end the turn, and let a fresh session continue (babysitter runbook)",
             sum(c - cap for c in over))]


def _derail(m, s):
    before, now = s.get("previous_derail"), m.get("derail")
    if before is None or now is None or now <= before:
        return []
    total = sum(m.get("calls", []))
    return [(f"dementia: derail {round(100 * now)}% rose from {round(100 * before)}% in the previous {m.get('role') or 'unknown-role'} pits row, "
             f"{m['unstated']} of {m['turns']} turns never named an epic or ticket id · fix: open every turn and "
             "brief with the end state (the epic, the next ticket, its visible result); at the cap, hand off "
             "(babysitter \"Dementia\")", int((now - before) * total))]


def _unused_tools(m, s):
    tools = s.get("tools") or {}
    used = set(m.get("tools", {}))
    idle = [f"mcp {x}" for x in tools.get("mcp", []) if not any(n.startswith(f"mcp__{x}__") for n in used)]
    idle += [f"cli {x}" for x in tools.get("cli", []) if x not in m.get("commands", ())]
    if not idle or not m.get("questions"):
        return []
    return [(f"owner: asked \"{m['questions'][0]}\" while declared {', '.join(idle)} never ran · fix: try the "
             "campus's own tools first; ask the owner only what no tool can answer (babysitter \"Dementia\")", None)]


def _earlier(m, s):
    chain = m.get("earlier", [])
    return [(f"cold shot: started a chain while {len(chain)} session(s) of an earlier chain stayed open "
             f"({', '.join(x[:14] for x in chain[:4])}) · fix: archive the earlier chain once its worktrees are committed "
             "(babysitter cold shot); each open one can wake and re-read its whole context", None)] if chain else []


def _asks_up(m, s):
    return [(f"owner: a subordinate asked the owner \"{a}\" · fix: proceed on reversible work, and send only "
             "owner-only steps up in the report; never a wrap_up ask (babysitter \"Never block on the owner\")", None)
            for a in m.get("asks_up", [])]


DECIDED = re.compile(r"\b(approve|apruebas?|allow|permit|autoriza|should i|ok to|lanzo|corro|arranco|run the)\b", re.I)


def _unshown(m, s):
    if not m.get("capped_role") and m.get("owner_briefs", 0) >= 1 and not m.get("shown"):
        return [(f"brief: {m['owner_briefs']} owner brief(s) and 0 receipt screenshots attached · fix: open each receipt "
                 "screenshot, attach it with SendUserFile, and brief only what you looked at (ora skill)", None)]
    return []


def _owner_asks(m, s):
    asks = m.get("owner_asks", [])
    return [(f"owner: the CEO asked \"{a}\" · fix: a decided or proof-budget action is the CEO's call; the owner "
             "gets a product choice or a physical step, and a widget label is the action (ora skill)", None)
            for a in asks if DECIDED.search(a)] + (
        [(f"owner: the CEO put {len(asks)} asks to the owner in one shot · fix: batch them into one, or proceed "
          "(babysitter \"Ask once\")", None)] if len(asks) > 1 else [])


ES = set("el la los las de del que y en un una es por con para se no su al lo como más pero sus le ya o este sí porque esta entre cuando muy sin sobre también me hasta hay donde quien desde todo nos durante todos uno les ni contra otros ese eso ante ellos e esto mí antes algunos qué unos yo otro otras otra él tanto esa estos mucho quienes nada muchos cual poco ella estar estas algunas algo nosotros pasada está sólo ahora quedó corrió falta".split())
EN = set("the of and to in is that for it as with was on be by this are or from at an but not have has had were been will would can which their if more when also than into its only no one all other new some them these its after before because there what about out up so over then just each".split())


def spanish_share(text):
    words = re.findall(r"[a-záéíóúñü]+", text.lower())
    es, en = sum(w in ES for w in words), sum(w in EN for w in words)
    return None if es + en < 6 else es / (es + en)


def _language(m, s):
    if m.get("owner_lang") != "es":
        return []
    bad = [t for t in m.get("owner_texts", []) if (spanish_share(t) if spanish_share(t) is not None else 1.0) < 0.5]
    return [(f"language: {len(bad)} of {len(m['owner_texts'])} owner brief(s) are not in Spanish, the owner's language · fix: "
             "write every owner-facing message in Spanish, peer- and tool-woken turns too (ora skill)", None)] if bad else []


CONTRACTS = [
    Contract('Splendor', 'Every top-level path has a home, no live ticket leaves a TODO, every receipt has a capture, no drift, no worktree or branch left over once merged', '`test_RAILS_1_splendor_gate_fails_on_strays_leftovers_and_bare_receipts`, `test_tidy_fails_on_merged_worktrees_and_branches`', 'a checkout with stray files or a live ticket nobody can see'),
    Contract('Agent context spec', '`AGENTS.md` names **Cyber Yoshi**; `GLOSSARY.md` defines each method word with an `_Avoid_` line and a **plain word**', '`test_agent_context_names_the_persona_and_plain_words`', 'a session loses the persona or hands slang to an end user'),
    Contract('Pushback is logged', 'Each **pushback** emits a cooking stub (`INCIDENTS.md`, `HALLUCINATIONS.md`, `context/learnings.md`) and a rule hit recurring in a later session escalates to a `breach`', '`test_REF_34_pushback_emits_cooking_stub_and_repeat_escalates_to_breach`', 'the same pushback in two shots'),
    Contract('No patronizing briefs', '`railgate.py brief` refuses patronizing phrasing (`praise`, `soften-broken`, `explain-back`) outside quotations at the `wrap_up` tool boundary', '`test_REF_34_railgate_refuses_patronizing_brief_and_allows_quoted_reports`', 'an owner brief that softens a broken result or praises the owner'),
    Contract('Harness loads learnings and rules', 'Claude Code auto-loads `babysitter.md` and `learnings.md` via native `.claude/rules/*.md` `@`-imports, checked by `bigbang` index', '`test_REF_34_claude_rules_auto_import_babysitter_and_learnings`', 'Claude skips Markdown links in `AGENTS.md` and never loads the behavioral model or learnings'),
    Contract('Live means proven', 'A **ticket** is live only when its tagged test is green on base and its **receipt** is committed', '`test_live_needs_a_committed_receipt`', 'a brief calls a ticket done from a report'),
    Contract('Deterministic spend', 'Token numbers in a **brief** come from the **pits** ledger, never an estimate', '`test_brief_links_receipts_and_status_shots`', 'a brief states tokens with no `spend:` line'),
    Contract('Owner stars', "`bigbang brief` prints `splendor: <mean>/5` from the owner's `receipts/<id>/stars.json`; a rating by anyone else is ignored and listed", '`test_RAILS_8_brief_prints_owner_stars`', 'an agent grading its own delivery'),
    Contract('Spend budget', 'A campus `[budget]` stops dispatch when input per live ticket passes `per_live_ticket` or the burndown stays flat for `flat_stop` input tokens', '`test_budget_gate_fails_over_per_ticket_and_flat_burndown`', 'a chain keeps spending while the burndown is flat'),
    Contract('Cooked before served', 'A base commit that changes a skill, a runbook, a template or the glossary carries `Cold-Run: <path>` to a committed `evals/cold/` record with `verdict: pass`', '`test_RAILS_9_method_change_needs_a_passing_cold_run`', 'a runbook change lands with no cold session behind it'),
    Contract('Measured waste', 'A runbook change is kept only if its **pits** numbers drop', '`test_pareto_splits_startup_from_growth_and_counts_wakes`', 'a change lands with no before and after'),
    Contract('One contract list', 'Each contract is declared once in `skills/fix/scripts/contracts.py`; this table and the pits breaches come from it', '`test_contracts_table_is_rendered_from_the_declarations`', 'a rule edited in one file and stale in another'),
    Contract('Codex transcript visibility', 'Response-item messages and tool calls feed Pits without counting injected context or duplicate user events as wakes', '`test_RAILS_22_codex_turns_tools_and_repeated_questions_are_visible`', 'measured Codex calls with zero owner turns and no tool results'),
    Contract('No drift', 'Base commits during an **epic** name its **tickets**; a harness rollout carries `Bigbang-Rail: <suite sha>` instead', '`test_drift_counts_base_commits_that_burn_no_ticket`', '`drift:` above 0 while tickets are open'),
    Contract('One writer per worktree', 'A **goldfish** writes from its own **worktree**; the main checkout stays on base', '`test_worktree_graph_one_writer_per_worktree`, `test_shared_checkout_stays_on_base_while_sessions_run`', 'two agents edit one checkout'),
    Contract('Nested goldfish', 'Goldfish (Genius) start as sessions nested in the sidebar under their starter, the last level: the tank gate hook refuses a writing `Agent` from a LAB, CEO or Architect session or from any session working in the LAB checkout, and anything a goldfish starts', '`test_RAILS_6_goldfish_subagents_without_a_refused_start_fail`, `test_REF_33_the_lab_and_the_ceo_nest_their_goldfish_too_and_only_read_only_agents_pass`', 'goldfish missing from the session tree', _goldfish_subagents),
    Contract('QA before relaying', 'The LAB is a quality assurance manager too: a delivery is relayed to the owner only after a second role ran its deciding command, and the author never reviews itself', '`test_QA_2_the_author_cannot_review_itself_and_a_failed_check_does_not_count`', 'an unreviewed delivery reaches the owner'),
    Contract('Quantum jump on a stall', 'A campus chain idle for ten minutes with a ticket open and no owner ask gets one fresh CEO on `shot ROADMAP.md`, at most once an hour; `jump.py` decides and a campus CTO runs it (`--self`: the caller is never the stall); the LAB runs nothing', '`test_REF_22_a_stalled_chain_with_an_open_ticket_gets_the_jump`, `test_REF_22_a_due_jump_waits_for_the_owner_the_reading_and_the_hour`', 'a stalled campus waits on a human to notice, or a role jumps itself', None),
    Contract('Nesting is the hierarchy', 'Chain sessions nest as they start and never detach (the LAB starts no Manager): the campus CTO that runs a jump starts the new CEO in the campus folder and the CEO nests under it; `jump.py` breaches a CEO started after a logged jump that is top-level, and the session gate refuses `detach_session` of a CEO, CTO or goldfish', '`test_REF_25_a_ceo_started_after_the_jump_and_detached_is_a_breach_one_nested_or_owner_started_is_not`, `test_REF_25_the_jump_line_names_the_campus_cto_as_the_starter_and_never_detaches`, `test_REF_33_the_session_gate_refuses_a_detach_a_lab_message_and_a_misplaced_shot`', 'a detached CEO whose starter is never woken by its turns (2026-12-03, ceo-demo5); the 2026-12-01 incident 18 repair "detach the CEO" was the mistake'),
    Contract('Bubbling and placement', 'A message goes to its parent or child, never skipping a level and never to a LAB session unless it opens with `method:`; a CTO nests under a CEO, a goldfish under a CTO, nothing under a goldfish, a Manager never under the LAB (the gate refuses the LAB starting one, `test_REF_33_the_lab_cannot_start_a_manager_as_its_nested_session`), and a `shot ROADMAP.md` start belongs in a campus folder: `jump.py` prints `misplaced:` and `bubble:` lines and the session gate refuses the call at the tool boundary', '`test_REF_33_misplacement_in_the_tree_is_named_and_a_clean_tree_is_not`, `test_REF_33_a_message_that_skips_a_level_or_climbs_to_the_lab_is_a_bubble_breach`, `test_REF_33_the_snapshot_holds_roles_and_parents_for_the_session_gate`, `test_REF_33_the_session_hook_mode_reads_stdin_and_the_tree_snapshot`', 'reports skipping the CEO or climbing to an out-of-context LAB, a CEO shot started outside its campus (2026-12-03)'),
    Contract('One tank line', '`tankgate.careful()` is the one careful line for the alerts, the gate, `tankgate.py status` and `jump.py`; every reading is appended to `tank-ledger.jsonl`, repeats included, and a reading older than an hour reads `unread`, never `ok`', '`test_REF_26_one_careful_line_for_the_alerts_the_gate_and_the_status`, `test_REF_26_every_reading_is_logged_and_the_status_line_is_the_same_at_every_level`, `test_REF_25_the_jump_and_the_tank_gate_name_careful_at_the_same_line`', 'the jump says go and `start_session` is refused, a shot decides on a percent it misread, or a reading is lost between alerts'),
    Contract('The jump survives the tank', 'Past the careful line the one replacement CEO a quantum jump starts is never refused for the tank: `jump.py` goes with a careful note (no new CTO or goldfish until the reset), an owner-ordered jump skips the owner-ask wait and the idle minutes, and `jump.allow_start` passes only the jump\'s own `start_session` once (prompt `shot ROADMAP.md`, a campus logged in the last ten minutes); the tank gate\'s call to it is the owner\'s edit', '`test_REF_22_a_due_jump_waits_for_the_owner_the_reading_and_the_hour`, `test_REF_27_an_owner_ordered_jump_skips_the_ask_and_the_idle_minutes_never_the_hour_or_the_reading`, `test_REF_27_the_jumps_own_start_passes_the_tank_gate_once_and_nothing_else_does`', 'the cure that is the whole premise waits for the tank it is meant to outlive'),
    Contract('A jump hands over its children', 'Every live CTO and goldfish under a CEO a quantum jump replaces is named in a `stranded:` roster; `jump.py --handoff <new CEO id>` prints the one message each gets to report to that id (never the LAB, no authority granted); reporting is an id in a message, never a sidebar row', '`test_REF_28_a_jump_names_the_sessions_stranded_under_the_replaced_ceo`, `test_REF_28_the_cli_prints_the_roster_before_the_verdict`, `test_REF_30_the_handoff_is_one_message_per_stranded_session_with_the_new_ceos_id`, `test_REF_30_the_cli_prints_each_handoff_line_and_says_when_nothing_is_stranded`', 'a drag believed to move reports; the CTOs keep reporting to a stalled CEO or to the LAB, and the delivery waits (2026-12-03: two conflicting reporting messages, PC-1 live pass paused)'),
    Contract('The LAB is not in the delivery path', 'A CEO reports to the owner and a CTO to its CEO; a role messages a LAB session only to ask for a method fix, and `jump.py --agent --transcript --lab <id>` prints an `upstream` finding for each message a role sent to a LAB session', '`test_REF_32_a_ceo_messaging_the_lab_is_an_upstream_finding_and_a_cto_message_is_not`, `test_REF_32_the_cli_names_the_upstream_reports_from_the_listing_or_the_labs_own_id`', 'a CEO reporting upstream to an out-of-context LAB (2026-12-03: the same report sent twice, and a CTO told to report to the LAB)'),
    Contract('Live means served', 'With `[receipts] served` set, a ticket reads live only when a committed receipt names that host: fixtures and local runs stay green', '`test_RAILS_38_live_needs_a_receipt_that_names_the_served_host`', 'PC-4 and PC-5 called live on fixtures while hot.agents failed the demo path', None),
    Contract('Progress never dropped', 'No worktree holds uncommitted work without a live session; `end` and `park` need a clean worktree', '`test_RAILS_7_worktree_progress_is_never_dropped`', 'a worktree left dirty after its session ended'),
    Contract('Per-ticket locks', 'Goldfish run in parallel up to `[loop] swe`, never two on one **ticket**', '`test_goldfish_run_in_parallel_per_ticket_up_to_the_cap`', 'two sessions report the same ticket'),
    Contract('Compare-and-swap landing', 'A branch lands only on the base tip it was tested on, never stacked', '`test_stacked_branch_and_stale_merge_fail`', 'a merge without the current base tip'),
    Contract('Fixes travel', 'A campus keeps no **runbook** copies: the step skills kit installs carry every fix; an unedited retired copy is removed and an edited one waits for its facts to move to notes', '`test_REF_11_a_campus_keeps_no_runbook_copies`, `test_REF_12_unedited_retired_copies_go_and_edited_ones_wait_for_notes`', 'a project runs a stale protocol'),
    Contract('Flow umbrellas', "Each **step**'s core runbook is its `SKILL.md`; every other runbook is a **suite** file of **methods** with a trigger", '`test_REF_9_core_runbooks_are_step_skills_and_the_rest_sit_in_the_suite`', 'a runbook nobody owns'),
    Contract('Leading words hold', 'Every indexed context file is reached from `AGENTS.md` and front-loads its declared **leading words**', '`test_REF_1_this_lab_holds`, `test_REF_4_dropped_leading_word_fails`, `test_REF_3_unreached_indexed_file_fails`', 'a skill edit drops the word that triggers it'),
    Contract('Packs resolve', "Every row of a step's `PACK.md` resolves to a catalog skill, a declared MCP server, a skill or a runbook anchor", '`test_REF_14_step_packs_resolve_and_campuses_extend_them`', 'a step tells an agent to load something that is not there'),
    Contract('Notes are facts', 'Project **notes** exist when named and never override a runbook', '`test_loop_notes_must_exist`', 'a notes file carries protocol'),
    Contract('Headless, few browsers', 'Browser MCP servers run headless, at most `[devenv] browsers` at once', '`test_browser_mcp_gets_headless_and_browsers_are_capped`', 'windows pop up during a shot'),
    Contract('Domains reach every agent', "A campus's domains compile once into each agent's MCP config; `bigbang brief` names each role's `first: load` skills and the domain skills", '`test_campus_projection_compiles_once_and_brief_names_role_loads`', 'a domain skill no session ever loads'),
    Contract('Never block on the owner', 'Reversible work proceeds; only **owner steps** are asked, once, then parked', '`test_RAILS_2_same_owner_question_twice_fails`', 'the same question in two briefs', _repeated),
    Contract('Gates ask for experiments', 'A blocked **safety gate** gets the smallest non-destructive experiment', '`test_RAILS_3_owner_asked_for_evidence_a_safety_gate_names_fails`', 'a request for evidence an experiment could produce', _gate_asks),
    Contract('Sharpened briefs', "Every brief down the chain answers sharpen's four questions", '`test_RAILS_4_unsharpened_goldfish_brief_fails`', 'a brief with no raw evidence or outside check', _unsharp),
    Contract('Wake budget', 'One **wake** per delivery; nobody messages a running role from outside the chain', '`test_RAILS_5_peer_wakes_above_deliveries_fail`', '`peer` wakes dominate a pits report', _peer_wakes),
    Contract('CEO delegates', 'A CEO shot starts a CTO and never merges, commits or pushes itself', '`test_RAILS_12_ceo_doing_build_work_fails`', 'a CEO transcript with `git merge`', _built),
    Contract('Shot loads its skills', 'Each `first: load /<skill>` that `bigbang brief` prints is loaded and named in every brief', '`test_RAILS_13_shot_first_load_ignored_fails`', 'a shot that never loads the printed skill', _unloaded),
    Contract('Armed wake', 'A CEO or CTO that starts a session arms a wake; Codex project chats use one bounded wait for outstanding threads', '`test_RAILS_14_chain_started_without_a_wake_fails`, `test_RAILS_23_codex_repeated_status_poll_while_child_runs_is_waste`', 'a silent child stalls the chain or the coordinator polls unchanged active children', _unarmed),
    Contract('Parallel goldfish', 'A CTO keeps up to `[loop] swe` goldfish running, subagent fallbacks included', '`test_RAILS_15_cto_running_goldfish_one_at_a_time_fails`', 'one goldfish per turn while swe allows more', _serial),
    Contract('No owner cards', 'A refused start retries in the next turn a goldfish report wakes; no role proposes a card', '`test_RAILS_16_start_card_left_for_the_owner_fails`', 'the owner asked to click a card', _cards),
    Contract('Receipts fit the work', "`journey.md` names `kind:` ui, cli, fix or upgrade, and the gate checks that kind's evidence; a ui receipt adds `layout.txt` from `skills/kit/bigbang/overlap.js` reading `overlaps: 0` at each width", '`test_RAILS_17_receipt_kinds_name_their_evidence`, `test_overlap_probe_finds_a_covered_time_and_a_spilled_detail`', 'a backend or bug ticket proved by a screenshot; a sidebar whose menu covers its time, passed by a screenshot'),
    Contract('Delivery wakes its receiver', 'A **delivery** up the **chain** counts only once its receiver has woken on it; a finished session whose starter has not run since is flagged after five minutes and the keeper wakes the receiver', '`test_delivery_to_an_idle_receiver_is_flagged_until_it_wakes`, `delivery.py`', 'a goldfish report sits unread by an idle CTO'),
    Contract('Tank alerts', 'A plan reading that rises past 85 percent (alert), 89 (careful) or 95 (critical) on the 5-hour or weekly window is logged once to `~/.claude/tank-alerts.log` and shown to the model; no timer polls the tank', '`test_tank_alerts_log_each_level_once_and_rearm_below_eighty_five`, `test_REF_35_dementia_gate_five_pillars_hold`', 'a shot learns it passed 89 or 95 from the owner'),
    Contract('Dementia gate aligned', '`dementia_gate.py` enforces all five pillars: per-harness clean context + env isolation, 85/89/95 tanks + 15-min CEO briefs (`minimize-reader-load`), no bubbling/on-campus spawn, human blocks restricted to `board:`/`summon:` allowlists, and persona never corrupting proof', '`test_REF_35_dementia_gate_five_pillars_hold`, `test_REF_36_blast_radius_pits_pushback_and_atomic_tankgate`', 'dementia, stale briefs, illegal human blocks or persona hype masking flat progress'),
    Contract('Session pushback auto-logged', '`pits.py` logs session pushback, sabotage and patronizing hits in one pass to `.bigbang/pushback.jsonl` (`O_APPEND`, idempotent per session), prints cooking stubs on first hit, and fails (`exit 1`) on a repeat in a later session', '`test_REF_36_blast_radius_pits_pushback_and_atomic_tankgate`', 'pushback goes unlogged unless a human runs `watch.py` by hand'),
    Contract('No agentic versioning slop', '`versiongate.py` enforces branch names (`main`, `dev`, `slop`, `<type>/<slug>`), Conventional Commits ending with `[dev.docs]`, `[dev.skill]`, `[dev.runbook]`, `[dev.performance]`, or `[dev.vendor]` matched against staged file paths, monotonic `vMAJOR.MINOR.PATCH` or channel tags, and zero stranded worktrees via `pre-commit` and `commit-msg` hooks', '`test_REF_37_versiongate_blocks_agentic_versioning_slop`', 'unscoped or mixed-concern commits, semver regressions (`v1.2.0` -> `v0.0.4`), rogue branches, WIP commits, and orphaned `/tmp` worktrees'),
    Contract('Closed-loop RSI healing', '`rsi.py` computes the ordered `SPEC.md` `Reward` (`keep` vs `revert`), promotes recurring `.bigbang/pushback.jsonl` rules atomically into `context/learnings.md` (`--apply`), and flags expired `provisional` cooking records for revert (`--audit`)', '`test_REF_38_rsi_closed_loop_reward_proposals_and_expiry_gate`', 'pushback stubs die on stdout and expired provisional method edits rot silently'),
    Contract('Checkpoint receipts', 'A shot is cooked in slices: each QA delivery is a `Checkpoint:` line with its sha, benchmark and receipt, no pass runs past `[budget] checkpoint_minutes` without one, and only a fully kept record is main-eligible', '`test_cooking_checkpoints_cap_a_shot_and_gate_main`', 'a one-hour shot whose regression shows only at its end'),
    Contract('Cheap goldfish', 'Goldfish run at the role spec tier: the mid tier with effort low; the small tier only for CLI chores', '`test_RAILS_18_goldfish_above_sonnet_low_fails`', 'an Opus or high-effort goldfish', _heavy),
    Contract('Progress is visible', 'Child tickets under an epic ticket count in the burndown; an id outside `[ids] pattern` fails', '`test_RAILS_19_child_tickets_count_and_hidden_ids_fail`', '`live 0/4` while children ship'),
    Contract('One chain, no zombie services', 'A cold CEO shot archives the earlier chain; services run under the campus task runner', '`test_RAILS_20_background_service_outliving_two_wakes_fails`', 'a day-old chain wakes when its tunnel dies', _services),
    Contract('Cold shot archives the old chain', 'A CEO that starts a chain while a listing shows sessions of an earlier chain archives them', '`test_cold_shot_leaving_the_earlier_chain_open_fails`', 'the old CTO wakes beside the new one', _earlier),
    Contract('The tank is context', "A CTO or goldfish hands off to a fresh session at its role spec `context_cap` input tokens per call", '`test_RAILS_27_cto_context_past_the_cap_must_hand_off`', 'a CTO growing to 360k over 200 calls', _context),
    Contract('End state restated', 'Each turn names the epic or a ticket id from the campus `ROADMAP.md`; the derail ratio (input after the first turn that skips it) may not rise above the previous pits row of the same role', '`test_RAILS_10_dropped_end_state_prints_derail_and_breaches_only_when_it_rises`', 'a CTO polishing a logger for 100 turns while the epic waits', _derail),
    Contract('Tools before the owner', "A role asks the owner nothing while a tool the campus declares under `[tools]` never ran in that session; bigbang reports each declared tool installed or missing", '`test_RAILS_11_declared_tools_report_and_unused_tool_owner_question_fails`, `test_declared_tools_read_installed_or_missing`', 'the owner asked for a reading a declared CLI gives', _unused_tools),
    Contract('Cooking is enforced', 'A commit that changes a method file carries a cooking record whose verdict follows the Cooking rule; a provisional verdict expires', '`test_RAILS_30_method_change_needs_a_valid_cooking_record`', 'a method change kept without a better reward', None),
    Contract('Dementia is gated', 'A shot whose derail passes `[budget] derail_ceiling`, or whose turn names no epic or ticket id, has its next edit or command denied; a campus with no roadmap ids is gated on the ids its first prompt named; a question is never gated', '`test_campus_without_roadmap_is_gated_on_the_id_the_first_prompt_named`, `test_a_question_is_not_a_shot_and_is_never_gated`', 'the mac-toys CEO that spent 10M input at derail 93%', None),
    Contract('Briefs in the owner language', 'When the campus notes say owner briefs are in Spanish, every wrap_up recap and ask is Spanish', '`test_RAILS_31_owner_brief_in_the_wrong_language_fails`', 'an English recap to a Spanish owner', _language),
    Contract('The tank gates dispatch', 'With `[budget] careful_*` set, `bigbang ledger start cto|swe` is refused without a plan reading from the last hour and past the careful percent; running work finishes and hands off', '`test_RAILS_32_dispatch_needs_a_fresh_tank_below_careful`', 'a CTO window starts at 90% of the plan', None),
    Contract('Receipts are shown', 'Each owner brief attaches the receipt screenshots the CEO opened; none is claimed unseen', '`test_RAILS_28_brief_without_screenshots_fails`', 'a CEO that briefed with no SendUserFile', _unshown),
    Contract('The CEO decides', 'A CEO never asks the owner to approve, allow or choose a step the roadmap or proof budget already covers; at most one ask per shot', '`test_RAILS_29_ceo_asking_for_a_decided_step_fails`', 'a wrap_up ask that starts with approve, allow or should I', _owner_asks),
    Contract('Only the CEO asks the owner', 'A CTO or goldfish never sets an owner question; owner-only steps go up in its report', '`test_RAILS_21_subordinate_asking_the_owner_fails`', "the owner answers a CTO's box", _asks_up),
]


def breaches(m, settings=None):
    """[(message, tokens or None)] the transcript proves, the measured costs first, largest first."""
    found = [hit for c in CONTRACTS if c.detect for hit in c.detect(m, settings or {})]
    return sorted(found, key=lambda hit: -(hit[1] or -1))


def line(message, tokens):
    return message + (f" · cost {_k(tokens)} input" if tokens else "")


def table():
    return "\n".join(TABLE_HEAD + [c.row() for c in CONTRACTS])


def write(path):
    """Replace the table in `path` (from its header row to the first non-table line) with the rendered one."""
    lines = Path(path).read_text().split("\n")
    start = lines.index(TABLE_HEAD[0])
    end = next(i for i in range(start, len(lines)) if not lines[i].startswith("|"))
    Path(path).write_text("\n".join(lines[:start] + [table()] + lines[end:]))


if __name__ == "__main__":
    if sys.argv[1:2] == ["--write"] and len(sys.argv) == 3:
        write(sys.argv[2])
    else:
        print(table())
