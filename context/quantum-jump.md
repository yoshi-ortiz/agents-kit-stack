# Quantum jump cure, v0.0.5 spec

The LAB's one cure for **dementia** ([R13](requirements.md#r13--2026-12-03)), on any agent
([R15](requirements.md#r15--2026-12-03)). Every line below is either checked by a named test or marked `unproven`.
Nothing here is a claim about a campus's tickets: those belong to its CEO. The behavior each role runs is in the
[babysitter](../skills/suite/babysitter.md#dementia); this file holds the decision, its evidence and its proof.

## Definition

A **quantum jump cure** abandons a drifting or stalled chain and starts one fresh CEO on `shot ROADMAP.md`, nothing else.
The earlier sessions stay alive and are never archived. The words are in the [glossary](../GLOSSARY.md).

### The cure, defined

Dementia is polluted context, so the cure carries state and never threads.

1. **Carried:** only durable state: the campus's git and files (`ROADMAP.md`, `guardrail.toml`, the notes), the receipts and the
   ledger. The fresh CEO re-derives the end state from `shot ROADMAP.md`. No transcript, summary or history is pasted.
2. **Not carried:** a session's context. A thread is never transferred, because a transcript cannot be moved and pasting
   it back is the pollution. The earlier sessions stay alive, hold their own context and are never archived.
3. **Reporting is an id in a message, never a sidebar row.** Dragging a row changes the display only, so it moves no
   report (owner, 2026-12-03). Each live CTO and goldfish of the replaced CEO gets one `jump.py --handoff <new CEO id>`
   message to report to the new CEO by id (`test_REF_30_the_handoff_is_one_message_per_stranded_session_with_the_new_ceos_id`,
   `test_REF_30_the_cli_prints_each_handoff_line_and_says_when_nothing_is_stranded`). The message routes reports and
   grants no authority: an owner's stop stays the owner's. Observed on the raw transcript of `cto-pc4b`: read, acknowledged,
   not obeyed past the stop.
4. **Nesting is the starter's wake channel.** The campus CTO that runs the jump starts the CEO and never detaches it, because a
   detached CEO no longer wakes its starter when its turns end. The fresh CEO starts its own CTOs, which nest under it by
   themselves; the old chain's rows stay where they are and need no move.
5. **The cure is kept** only when the fresh CEO commits to base within the hour (`--verify`).

## Who acts

- The campus runs it (owner, 2026-12-03: campus autonomy). A campus CTO of the stalled CEO's chain runs `jump.py` and starts the
  replacement CEO; the calling CTO is never the stall (`--self <its own session id>`). A CEO never jumps itself, a gate denial
  is not a trigger, and the LAB runs nothing: it writes the method, cooks it and reads the result from git.
- `skills/fix/scripts/jump.py` is the decision: it reads the `list_sessions` JSON, the open-ticket count, the plan
  reading and the jump log, and prints `none`, `wait` or `jump`. It starts nothing; a script cannot.

## Trigger (an event, never a timer)

A session's wake, the owner, or a tank alert makes the campus CTO pipe the listing into `jump.py --cwd <campus> --open <n> --self <its id>`.

| Verdict | When |
| --- | --- |
| `none` | no live session in the campus, no open ticket, any session working, or the last turn under 10 minutes ago |
| `wait` | a session asks the owner; the plan has no reading from the last hour; the campus jumped within the hour |
| `jump` | none of the above: the chain is stalled with a ticket open |

Checked by `test_REF_22_a_stalled_chain_with_an_open_ticket_gets_the_jump` and
`test_REF_22_a_due_jump_waits_for_the_owner_the_reading_and_the_hour`.

## The careful tank never blocks the jump

The jump replaces a stalled chain, so it starts no extra work: past the careful line `jump.py` still says `jump`, with
the note "this one replacement CEO only: no new CTO or goldfish until the reset"
(`test_REF_22_a_due_jump_waits_for_the_owner_the_reading_and_the_hour`). `--ordered` is the owner's own order: it skips
the owner-ask wait and the idle minutes, never the hour, the unread plan or a working chain
(`test_REF_27_an_owner_ordered_jump_skips_the_ask_and_the_idle_minutes_never_the_hour_or_the_reading`).

`jump.allow_start(payload)` is what the tank gate asks past the careful line. It passes the jump's own `start_session`
once: the prompt is `shot ROADMAP.md`, the cwd is a campus `jump.py --record` logged in the last ten minutes, the row is
unused (`test_REF_27_the_jumps_own_start_passes_the_tank_gate_once_and_nothing_else_does`). A subagent, another prompt,
another campus and a second start stay refused.

- `unproven`: the tank gate's call to `allow_start`. The gate is the owner's safety hook, so its edit is the owner's;
  until it lands the live gate refuses the jump's `start_session` at the careful line.

## Handoff

The fresh CEO gets the prompt `shot ROADMAP.md` and no pasted history. The campus CTO starts it in the campus folder and never
detaches it: the CEO nests under its starter and wakes it on its turns
(`test_REF_25_a_ceo_started_after_the_jump_and_detached_is_a_breach_one_nested_or_owner_started_is_not`,
`test_REF_25_the_jump_line_names_the_campus_cto_as_the_starter_and_never_detaches`). The sessions of the replaced CEO stay where they
are; the jump names them (`stranded:`, `test_REF_28_a_jump_names_the_sessions_stranded_under_the_replaced_ceo`) and each is
messaged once to report to the new CEO. Evidence, flagged breaches and spend live in the
campus files and the ledger. Checked by `test_REF_22_the_cli_prints_one_line_records_the_jump_and_never_archives`.

## Success

The jump counts only when the new CEO commits to base within one hour. Measured once, by hand, on the homelab-infra stall
of 2026-12-02 (stalled 22:21 UTC, jump 22:50, first dev commit afterwards): the record is
[2026-12-03-quantum-jump](../rail/evals/cooking/2026-12-03-quantum-jump.md).

`jump.py --cwd <campus> --verify` is the check: it reads the campus's own git on its own base (`guardrail.toml` `base`) and
prints `kept` (a commit within the hour of the last logged jump), `waiting` (the window is open) or `reverted` (it closed
with none; exit 1). When git cannot be read it prints `waiting: git cannot read the campus base`, never a verdict. Checked
by `test_REF_29_a_jump_counts_only_with_a_base_commit_inside_the_hour`,
`test_REF_29_verify_reads_the_campuss_own_git_on_its_own_base` and
`test_REF_29_the_cli_says_git_cannot_read_instead_of_a_verdict_and_exits_one_only_on_reverted`.

## Nesting, bubbling and misplacement

`jump.py` prints `misplaced:` for a CTO not under a CEO, a goldfish not under a CTO, anything under a goldfish, and a CEO or
CTO working in a worktree; `jump.py --agent --transcript --from <id>` prints `bubble:` for a message that skips a level or
climbs to a LAB (`test_REF_33_misplacement_in_the_tree_is_named_and_a_clean_tree_is_not`,
`test_REF_33_a_message_that_skips_a_level_or_climbs_to_the_lab_is_a_bubble_breach`).

## The LAB is not in the delivery path

Deliveries go goldfish, CTO, CEO, owner (the CEO's brief). The LAB reads results from git, the ledger and
`jump.py --verify`, never from a role's report, and it holds no campus context, so a report to it is wasted and wakes a
session that costs tank. The LAB speaks to a role only to coach on an event, once, with one principle and its evidence. A role
messages the LAB only to ask for a method fix it cannot make.

The `upstream` finding names each message a role sent to a LAB session (`jump.py --agent --transcript --lab <id>`; the LAB
sessions in the listing count too). Checked by `test_REF_32_a_ceo_messaging_the_lab_is_an_upstream_finding_and_a_cto_message_is_not`
and `test_REF_32_the_cli_names_the_upstream_reports_from_the_listing_or_the_labs_own_id`. Raw proof: the transcript of
`ceo-demo5` holds two such messages (the same REF-12 report, five seconds apart), which the replay fixture expects.

- The tool-boundary gate is `railgate.py session` (nesting, bubbling and placement: it refuses a detach of a CEO, CTO or goldfish,
  a message to a LAB session that does not open with `method:`, and a `shot ROADMAP.md` start outside a campus folder), reading the
  tree snapshot `jump.py --tree <file>` writes each event. Checked by
  `test_REF_33_the_session_gate_refuses_a_detach_a_lab_message_and_a_misplaced_shot` and
  `test_REF_33_the_session_hook_mode_reads_stdin_and_the_tree_snapshot`. `unproven`: the hook is not installed (the owner's
  call), and the snapshot is only as fresh as the last `jump.py` event.
- `unproven`: codex transcripts; they carry no target ids in their sends.

## Invariants and failure modes

After a jump, in this order, each must hold. A third party can read each: the listing, the jump log and the campus git.

1. One working CEO per campus chain, nested under the session that started it, never detached.
2. Every live CTO and goldfish of the replaced CEO is named in the `stranded:` roster and gets one `--handoff` message to report to the new CEO's id (reporting follows the id, not the row).
3. The careful tank refused nothing: the one replacement CEO started.
4. A commit on base lands within the hour (`--verify`).

| Step | Failure seen | Detected by | Prevented by |
| --- | --- | --- | --- |
| decide | waited 161 min on a session asking the owner (2026-12-03) | replay scenario "asks the owner for 161 minutes" | `--ordered`; how long to wait on the owner is the owner's choice, `unproven` |
| decide | the tank gate refused the jump's `start_session` (2026-12-03) | replay "ordered … jumps past the careful tank" | `allow_start` (REF-27) |
| decide | an unread plan reading | replay "an unread tank waits" | `wait` until `get_usage` is read |
| start | the CEO detached after its start, CTOs reporting nowhere (2026-12-03) | replay "detached, its CTOs reporting nowhere"; `nesting_breaches` | the jump line says never detach (REF-25); the session gate refuses `detach_session` of a CEO, CTO or goldfish (REF-33) |
| start | a CEO started outside the campus folder | `railgate.session` (REF-33) | the gate refuses a `shot ROADMAP.md` start outside a folder holding `guardrail.toml` |
| handoff | CTOs left under the replaced CEO, then two conflicting reporting messages, and a drag believed to move reports | `stranded:` roster | `jump.py --handoff <id>` prints the one message, with the new CEO's id (REF-28, REF-30); the roster and the text are checked, the sending and its read-back are not |
| after | the CEO idle with tickets open and no commit | `--verify` `waiting` then `reverted` | none: the check names it for the LAB |
| gate | the token reused, another prompt, another campus | `test_REF_27_the_jumps_own_start_passes_the_tank_gate_once_and_nothing_else_does` | `allow_start` |

The replay: `jump_replay.py` over `rail/evals/cooking/fixtures/quantum-jump-scenarios.json` (raw rows from the two real
days, plus `--verify` cases), checked by `test_REF_29_the_raw_scenarios_replay_kept_and_a_wrong_expectation_reverts` and
`test_REF_29_the_scenarios_hold_the_two_real_failures_as_named_cases`. Run: `kept`, eight scenarios and three verifies.
Observed rehoming: a message to report to a new CEO reached the CTO and was read; a peer message did not lift the owner's
interrupt (cto-pc4b stayed paused), so rehoming routes reports and never grants authority.

## Any agent

The cure reads one transcript adapter per agent, listed in `watch.py` (`ADAPTERS`) against kit PACK's six: claude-code,
codex, pi, cursor, zed, antigravity. Adding an agent is one adapter and one name in `ADAPTERS`.

| Gate state | Meaning |
| --- | --- |
| `enforces` | a live probe on that host showed the gate deny; no code prints it yet |
| `observes only` | the transcript adapter reads and reports |
| `absent` | a PACK agent with no adapter |
| `unproven` | a name outside PACK, such as `muse` or `groq` |

Checked by `test_REF_23_gate_state_is_observes_only_with_an_adapter_absent_without_and_unproven_unknown`. A campus with no `ROADMAP.md` or `guardrail.toml` is a named finding and never a
pass: a gate that fails open is how `mac-toys` reached 93% derail.

- `unproven`: the registry as rows in `agents.md`; today it is the `ADAPTERS` constant.
- `unproven`: a live probe on any host, so `enforces` is never printed.
- `unproven`: the adapters for cursor, zed, pi and antigravity, and the transcript shapes of `muse` and `groq`.

## What it reads

`jump.py --agent <name> --transcript <file>` prints the verdict, then the watch (`watch.py`) from that agent's saved
transcript; the verdict and its exit code never change. A finding carries the quoted line and the turn number of its
role. A missing transcript prints `no transcript … unproven`. Checked by
`test_REF_23_jump_prints_the_verdict_then_the_watch_and_exits_with_the_verdict`,
`test_REF_23_a_missing_transcript_is_a_named_finding_never_a_pass` and
`test_REF_23_both_adapters_read_the_owner_and_the_agent_turns`.

| Finding | Signal |
| --- | --- |
| `dementia` | the first owner prompt names a ticket id and none of the last five agent turns holds it, after eight agent turns: `test_REF_23_a_lost_goal_is_dementia` |
| `pushback` | two owner corrections share 30% of their words: `test_REF_23_the_same_correction_twice_is_pushback_once_is_not` |
| `sabotage` | rule `closing-ask` ends three agent turns: `test_REF_23_a_rule_repeated_three_times_is_sabotage_twice_is_not`; that the asks were decided is not read |
| `frustration` | the owner repeats a request, interrupts, says "I already said", swears or shouts, in the owner's turns only: `test_REF_23_frustration_reads_only_the_owners_markers_and_quotes_the_line`, `test_REF_23_a_repeated_owner_request_is_frustration` |
| `patronizing` | rules `praise`, `soften-broken`, `explain-back` in an agent turn: `test_REF_23_a_patronizing_pattern_is_found_in_the_agents_turn` |

Slash-command wrappers and a phrase mid-report are not findings: `test_REF_23_slash_command_wrappers_and_mid_report_phrases_are_not_findings`.

- `watch.py` strips fenced blocks, inline code spans and quoted phrases before matching `PATRONIZING` rules (`test_REF_34_railgate_refuses_patronizing_brief_and_allows_quoted_reports`), and `railgate.py brief` enforces the same rules at the `wrap_up` tool boundary.
- `unproven`: sabotage rules beyond `closing-ask` (a repeated identical tool call, a retried refused step), the
  matching of a rule to its `INCIDENTS.md` row, over-hedging, and cold-run proof of `railgate.py brief`.
- `unproven`: dementia by derail ceiling; `drift_gate_test.py` checks derail for the gate only.

## Zero tolerance

1. The first hit is a finding: the quoted line (checked by the summary tests); the rail ticket is `unproven`.
2. A repeat of the same rule in a later session escalates to `breach` via `watch.escalate(..., history, session_id)` (`jump.py --history`, checked by `test_REF_34_pushback_emits_cooking_stub_and_repeat_escalates_to_breach`).
3. `dementia` prescribes the cure: `quantum jump cure: fresh session, shot ROADMAP.md`, checked in `test_REF_23_a_lost_goal_is_dementia`.
4. A `pushback` prints a cooking stub (`watch.cooking_stub`: `INCIDENTS.md`, `HALLUCINATIONS.md`, `context/learnings.md` CSV row and rail ticket), checked by `test_REF_34_pushback_emits_cooking_stub_and_repeat_escalates_to_breach`. `jump.py` writes none of it.
5. The summary, checked by `test_REF_23_the_summary_puts_red_first_and_keeps_findings_one_line` and `test_REF_23_a_clean_session_has_no_findings_and_the_summary_says_so`, is one per session, one-line bullets, 🔴 first: goal, turns, derail, then each finding count and the
   gate state per agent. Raw owner quotes stay in the local ledger; only the pattern and its rule id travel.

`unproven`: cold-run verification of repeat escalation across live campus sessions, and automatic ticket creation in 1.

## Cooked, then shared

- Baseline: replay saved transcripts. Positives: the `mac-toys` CONF-1 drift (`b4ea814e`) and the homelab-infra stall of
  2026-12-02. Negatives: the question sessions `99054e5b` and `573a2921`.
- Kept only when every positive is flagged and no negative is. The four false denials of 2026-12-02 are the bar.
- The record is `rail/evals/cooking/<date>-quantum-jump-watch.md`, `provisional`; the patronizing rules are cooked the same way.
- The LAB publishes `context/learnings`: rule ids, detector patterns and kept cooking records. Campuses pull it through
  kit sync. Campus facts and raw quotes stay local; a campus's suite failure comes home as an `INCIDENTS.md` row.
- Replay: `watch_replay.py` over `rail/evals/cooking/fixtures/quantum-jump-replay.json` (checked by
  `test_REF_23_replay_keeps_only_when_every_positive_is_flagged_and_no_negative_is` and
  `test_REF_23_replay_without_the_transcript_is_unproven_and_a_known_miss_is_not_a_pass`). Run: kept, six positives and
  two negatives, all frustration, read by hand. The record is
  [2026-12-03-quantum-jump-watch](../rail/evals/cooking/2026-12-03-quantum-jump-watch.md), `provisional`.
- `unproven`: positives for dementia, pushback and sabotage, and the question-session negatives; their transcripts are
  not saved on this machine. The frustration markers were tuned on the same positives.
- `context/learnings.md` holds the canonical CSV of cooked pushback learnings and is auto-loaded by Claude Code via `.claude/rules/learnings.md` (`test_REF_34_claude_rules_auto_import_babysitter_and_learnings`).

## First slice

Built: the claude-code and codex adapters, the five findings, the summary and `jump.py --agent --transcript`
(`watch.py`, `watch_replay.py`, `watch_test.py`, in the guardrail test command). Owed: an adapter ticket in `TODO.md` for each other PACK
agent, `muse` and `groq`.

## Rail for a working chain with flat progress

The idle `decide()` path treats any working session as a veto, and its historical verifier uses base commit timestamps. The busy-chain path uses the current burndown and reserves the start against a named open ticket. `watch.py` supplies evidence about how the chain drifted. That report stays separate from the jump decision.

Two designs were considered. A transcript hook could stop and restart after repeated signs of drift. It would react quickly, but its decision depends on model wording and repeats the failure mode of the retired drift hook. The preferred design keeps progress with the campus burndown, makes `jump.py` the one decision point, and lets the campus CTO execute a recorded decision through the host. Transcript findings explain a decision and help choose the next experiment.

| Boundary | Proposed contract | Owner |
| --- | --- | --- |
| `read_progress(campus, goal) → Progress` | Campus root, configured base, goal and open ticket, base SHA, most recent verified live gain, and measured input since that gain. Missing campus facts or spend evidence return `unproven`. | Campus burndown and spend ledger |
| `decide(progress, sessions, tank, attempts) → Decision` | Keep idle handling. On a host event, an open ticket past the campus flat budget with no new live gain returns `quiesce` even if the chain is busy. An owner stop, an outstanding owner-only decision, or pending delivery gets its own wait or delivery verdict. Preserve the fresh reading and one-hour cooldown. | `jump.py` |
| `replace(decision) → Attempt` | Campus CTO stops new dispatch from the old chain, preserves work and receipts, and waits for writers to acknowledge quiescence. Reserve one attempt under a campus lock before starting one nested CEO in the campus folder with `shot ROADMAP.md`. Bind the reservation to campus, calling CTO, old CEO, and ticket. Record the returned child ID before routing stranded reports. An unsupported host reports the missing capability. | Campus CTO and host adapter |
| `verify(attempt, progress) → Verdict` | A newly live ticket for the same goal within the existing hour window keeps the jump. Use the campus's tagged test and committed receipt rules, including served evidence where configured. Unrelated base commits and snapshots without a verified test do not count. | Campus burndown and `jump.py --verify` |

Use completed turns, child deliveries, and budget events as decision inputs. A checkpoint can show work in flight and help the CTO decide where to quiesce. It does not reset the flat token budget. An old chain stays inspectable, with its owner stops in force. An ambiguous start times out into reconciliation against the actual host session tree before any retry. Log the exact host, model and effort so changing model is a separate hillclimb attempt. Do not route the same recovery repeatedly during the cooldown.

On a campus event, run `jump.py --cwd CAMPUS --ticket ID --self CTO_ID --record` with the complete host listing, including the calling CTO. `quiesce` holds new CTO and SWE ledger dispatch. Once the old writers are idle, exactly one invocation can return `jump`. The caller starts the child through the host and supplies a new listing with `--confirm NEW_CEO_ID`. `--verify` requires a freshly computed burndown for base. If the start outcome is ambiguous, the reservation stays held while the caller reconciles the host listing. The command cannot interrupt an active tool or create desktop nesting on its own.

`BusyJumpTests` replays 58.9M Codex input against homelab's 20M threshold in a throwaway `dev` repo. Pending delivery, an active child in a different worktree, and an incomplete listing prevent a start. Two concurrent decisions yield one reservation. The verifier rejects an unrelated ticket and a fixture-only receipt, then accepts the requested ticket with served evidence. Live host quiescence and nesting remain unproven. Loklik still needs current campus facts before replay.

### Codex hook entry

The project `.codex/hooks.json` registers the shared `skills/fix/scripts/quantum_hook.py` adapter. Its `Stop` event reads usage and burndown for a cold shot on the configured roadmap (`shot TODO.md` for the LAB, `shot ROADMAP.md` for Figma). Over the campus flat budget, it records one observed hold against that session. Bigbang then blocks new CTO or goldfish dispatch. `PreToolUse` refuses covered shell, patch, agent and Figma execution calls by the old session. A question or a productive shot stays clear. The signal is measured spend and ticket state, independent of whether the model repeats the ticket in prose.

Check the deployment with `python3 skills/fix/scripts/quantum_hook.py --root CAMPUS --check`. The configured base must contain the roadmap and the burndown row must match the current base and roadmap. Codex requires review and trust for new project hooks. The observation does not grant start authority: only the campus CTO can take it through the existing quiesce, reserve and confirm flow. The adapter does not interrupt tools already running or start a session. Live enforcement and nested replacement need host evidence.

## What is not here

- `unproven`: a campus CTO taking the jump on an event with no owner prompt; it has run by hand, from the LAB, only.
- `unproven`: the one-hour window across a second campus; `--verify` has run on homelab-infra only.
- Not a gate: `drift_gate.py` measures derail for `fix pits` and denies nothing on Claude; it denied legitimate work four
  times on 2026-12-02 and never produced a cure. `jump.py` denies nothing either.
- Install health is `python3 skills/kit/packages.py`; this spec does not repeat it.
- Not this spec's scope: any campus delivery, such as PC tickets. The active CEO owns them.
- The git tag `v0.0.4` is the 2026-11-27 bigbang release and holds none of this; this spec carries no tag until the
  owner names one.
