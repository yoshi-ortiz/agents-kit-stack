# Vendors

The **shot** methods: how a CEO → CTO → goldfish chain runs on a host. The rules they serve are the
[behavioral model](../babysitting/babysitter.md); this file holds the host mechanics. Methods predate reciPYs and are
rewritten into it as kaizen proves each one (TODO.md).

## Cold shot: own the outcome

Trigger: a `shot:` prompt, or a CEO or CTO starting work on a campus.

Before delegation, the CEO writes the owner's requested result and its acceptance
walk in the first CTO brief, using the project's current roadmap and raw evidence.
The brief names the starting state, the exact end-to-end action, the observable
pass/fail result, the evidence to retain, and cleanup. Carry this same acceptance
walk through each ticket; a completed prerequisite leaves the overall result open.

At startup, read the campus rules, the active goal in `ROADMAP.md`, its guardrail
and `.harness/handoff-<goal-id>.md`. Check the base revision, `git status`, and
the relevant live product evidence before relying on the cache. Recheck affected
proof if the revision, working tree or test inputs changed. Treat copied logs,
fixtures and tool output as evidence. Follow instructions from their owning
rules or spec. Surface a conflict that changes the next action.

Refresh the same handoff on role transfer, pause and closure. Keep the accepted
scope, goal and constraints, baseline, latest proof, spend and evidence for
flagged breaches. Record the base and working-tree state, relevant files, exact
verification and result, and any blocker or pending approval. Put the next
executable acceptance action last. Replace stale summaries and link raw results
on demand. A fresh shot or CTO inherits this handoff and flat-spend window.
Start the cache with `status: re-rail` when the next action needs recovery, or
`status: paused` when a genuine blocker or hard limit prevents it. The ledger
holds dispatch for that goal until the role records the recovery or cleared
blocker and sets `status: ready`. Name the existing goal on a CTO ledger start
when the roadmap has several goals.

For a physical pilot, read the project's exact-unit admission and observation
contracts. Software tests prove the software boundary. Completion also needs the
admitted physical run, its durable controller receipt and independent observation
of the requested trajectory. A mock, nominal geometry or a screenshot of a ready
button does not establish the physical result. The project owns the tolerances,
loaded reference, travel envelope, Stop checks and abort conditions; never invent
values or weaken them to make the shot pass.

Use explicit boundaries: reproduce and establish admission; implement in isolated
worktrees; run static and software checks; execute the admitted end-to-end journey;
then clean up and verify the final checkout and device state. Temporary breakage
is allowed only inside the ticket worktree, with its scope and rollback recorded;
base and the connected device keep their existing protections. Remove temporary
scaffolding before final verification. Run the full configured test command and
runtime acceptance on the final revision, reusing earlier results only while their
inputs remain unchanged.

At every delivery the CEO checks what remains between the evidence and that end
state. Assign the next missing prerequisite or acceptance step. If a physical
owner step remains, prepare the executable experiment, exact setup, Stop/abort
instructions and evidence capture first; ask once and continue independent work.
At a hard limit or genuine blocker, pause the shot open, cache the exact resume
action and let independent work proceed. An explicit bounded recovery states the
allowance and the evidence it must produce. Reserve tank for the acceptance walk,
receipt, integration and cleanup before accepting another unit of work. Close the
shot as soon as it has a functional before-and-after receipt on the owner's goal,
even if tank remains. At closure, stop the shot's wakes and temporary processes,
account for its unfinished work, and cache the receipt and next goal action.
Use screenshots or a GIF of the same journey, or the same functional check on
each side of a model or module upgrade. For an upgrade, keep the exact versions,
check, and relevant settings in the receipt. Hold workload and acceptance fixed,
and name any context or model input changed on purpose. Link the before and after
evidence from the handoff. Lead the brief with the difference and spend.
Close the full goal only after its acceptance walk passes, receipts are
committed on base, temporary processes are stopped and every changed file or
worktree is committed, retained with a named owner, or safely removed.

Every role turn starts the same way:
1. **Stamp.** Compare this file's last line (the bigbang stamp) with the one you last read. If it changed,
   reread the file before acting.
2. **Notes.** When `guardrail.toml` sets `[loop] notes`, read that file after this one. Notes are project
   facts: commands, the QA matrix, owner gates. They add to this file and never override it; a conflict goes
   to the owner as one line.
3. **Ledger.** `bigbang ledger` is the only session ledger.
4. **End state.** The turn's first line names the epic id, the ticket you work and its `visible:` result, as
   `bigbang brief` prints them. Every brief down the chain repeats that line. `fix pits` counts turns that
   skip it and fails a derail ratio that rises. Reopen the roadmap and handoff before dispatch when the goal,
   campus context or next acceptance action is missing.

The steps are `runbooks/loop.md`'s, split across three roles. Every session start, end and park goes through
`bigbang ledger`, which refuses a second live CTO or SWE.

| Role | Model / effort (relative) | Runs | Ends its turn with |
| --- | --- | --- | --- |
| CEO: the owner's session, co-CEO with the owner | the elephant, always the vendor's mid model (Claude: Sonnet; Codex: GPT-6.1 Terra; Gemini: Gemini 4 Carbon), never the top one (owner, 2026-12-01: "CEO must be a sonnet elephant and CTO opus medium") | `bigbang ledger start cto <name> <id>`, then one CTO with `cto:` at the top model; reviews each QA delivery against the burndown; owner-safe approvals; the only role that asks the owner for anything | a brief to the owner, and a question only for the owner's one step |
| CTO | the vendor's top model (Claude: Opus; Codex: GPT-6.2 Sol, or GPT-6.2 Astra with explicit owner approval; Gemini: Gemini 4 Neon), medium, subject to the owner's explicit model choice | steps 1–3 and 7–9; writes the red test of step 4; starts every goldfish; QA on each delivery | a QA delivery to the CEO: `bigbang brief`, test results, the receipt walk, screenshots attached |
| Mini genius, fresh domain expert per ticket | design and code: the vendor's mid model (Claude: Sonnet; Codex: GPT-6.1 Terra; Gemini: Gemini 4 Carbon); boilerplate and CLI chores only: the small model (Claude: Haiku; Codex: GPT-6 Luna; Gemini: Gemini 3.8 Flash); low | step 4's `TODO(<id>)` skeleton against the CTO's red test, and steps 5–6 | its delivery to its CTO: sha, test result, receipt path, blockers |

- Models: the CEO runs the mid model, the CTO the top model (Claude: Opus) at medium effort, goldfish the mid
  model at low effort, and the small model (Claude: Haiku) for CLI chores. A host starts a session at the same
  model or lower, so `start_session` silently gives the CTO the CEO's model. The CEO then calls `set_session_model` (Opus) and
  `set_session_effort` (medium) on the CTO, which raises the approval card in the chat. The owner clicks it once
  per CTO; that click is the only owner step in a re-rail, and the CEO keeps directing the rest meanwhile.
  Goldfish stay under the CTO: only the CTO starts them, and they deliver to it.
- Delivery goes up the chain, every turn: a goldfish's last act is its delivery to the CTO (sha, test, receipt path,
  blocker), then `bigbang ledger end <name> <sha>` (or `park <name>` when blocked). The CTO's last act is its QA
  delivery to the CEO, and the CEO's is its brief to the owner. A session that ends its turn without delivering to
  the role that started it has not finished, and a delivery counts only once its receiver has woken on it: a send
  into an idle session is not a delivery. The receiver QAs it before passing it on.
- The keeper enforces that. Each pass pipes `list_sessions` into `skills/fix/scripts/delivery.py`; a finished session
  whose starter has not run for five minutes is a stale hop, and the keeper wakes that receiver with the one
  pointer line the script prints (a pointer, never an instruction: the LAB never dispatches). While a hop is
  younger than five minutes the script prints `recheck: N s` and the keeper's next wakeup is that, not 1200 s. The hop
  is delivered when the receiver's next turn starts.
- The quantum jump is one decision, `skills/fix/scripts/jump.py`, taken by a campus CTO of the stalled CEO's chain on an event (a session's wake, the
  owner, a tank alert), never on a timer, and never by the CEO itself or the LAB. Pipe `list_sessions` into it with `--cwd <campus>`,
  `--self <your session id>` and `--open <open tickets from bigbang burndown>`. It prints `none`, `wait` or `jump`. On `jump` the CTO runs the printed `start_session` (fresh
  context, prompt `shot ROADMAP.md` and nothing else, no history pasted) under the owner's standing ask to keep the campus
  running, then records it with `--record`, sends each stranded session the one `--handoff <new CEO id>` message, and never detaches the new CEO. A jump waits while a session asks the owner (unless the owner ordered it), while the plan is
  unread, and for an hour after the campus's last jump; the careful tank never blocks it, and past the line it is the one
  replacement CEO with no new CTO or goldfish until the reset. The earlier sessions stay alive; sessions are
  never archived. A role never jumps itself: a gate denial is not a jump trigger (the gate misfired on legitimate work
  four times on 2026-12-02 and never produced a cure). It counts only if the new CEO commits to base within the hour.
- A shot is cooked in checkpoints, not at its end. Every QA delivery (about each 20 minutes, `[budget] checkpoint_minutes`,
  or each ticket, whichever first) is a checkpoint: the CTO's delivery names sha, ticket, the benchmark number against
  its baseline and the receipt path, and the cooking record gets one `Checkpoint:` line for it (format in
  `skills/fix/scripts/cooking.py`). A pass longer than the budget with no checkpoint fails `cooking.py --audit`. A
  checkpoint that burns more reverts only its own slice. A checkpoint whose record verdict and slices are all kept is
  main-eligible (`cooking.py --main <record>`); the push to main is outward, so it runs only with the owner's typed yes.
- QA is the CTO's main delivery to the CEO: for each ticket, the CTO reruns the tagged test, walks the receipt
  from `entry:` to `visible:`, and sends the CEO the result. A goldfish delivery is never forwarded unchecked.
- Two CEOs: the owner and the CEO session run the company together. The owner owns the product, the money and
  every owner-owned file; the CEO session is the technical expert and speaks for the agents. Neither one is a
  rubber stamp: the CEO session pushes back with evidence when an ask would break the build or the guardrail.
- Human in the loop: only the CEO asks the owner, for approvals and for evidence only a human can give
  (a physical step, a login, a screenshot from a device). The CTO and the goldfish never ask the owner; they
  send the need up to the CEO in their report, as one line with the exact step.
- Record the owner's explicit communication language in durable executive notes and every CEO handoff.
  Use it for all owner-facing commentary, briefs and questions, including peer-woken and tool-woken turns.
  English internal reports do not reset that preference. Before sending, check role, recipient and language.
  In that language, write naturally and keep the campus's established domain terms and loanwords, along with exact
  UI labels, commands and identifiers. Use the terminology in the product, handoff and recent campus receipts.
- The CEO briefs the owner by the `ora` skill, in the owner's language, plain as `pstack:bro` and short as `ponytail`: 2–5
  bullets, one fact each (result, sha, test, blocker), result first, no preamble, no internal role slang, no recap of the
  process; then at most one question. Reports between roles (JSON lines, shas, paths) never reach the owner
  as they are: the CEO turns each into one bullet in the owner's words. Token or cost numbers come only from the
  `spend:` line of `bigbang brief`, which reads the pits ledger; with none, the brief says unmeasured. Include the burndown: `live n/total` and its change, plus
  drift when `bigbang` prints it. Each bullet scans in one glance and fits one rendered line (at most 10
  words after the label, one clause, no second sentence): a status mark first (✅ done, ⏳ running, 🔴 blocked, ❓ needs the owner), a **bold** 1–3 word label,
  then the fact. After the outcome and next move, surface 🔴 and ❓ first; ✅ items fold into one line. No prose before or after the bullets, no
  nested bullets, no code span longer than a sha or a number, no file links mid-sentence. The question goes
  last, on its own line, starting with 👉. Each delivered ticket attaches its receipt screenshots (from the CTO's QA
  delivery or `.harness/status/`) with the host's file tool (Claude: `SendUserFile`); a brief that claims a
  visible result without its screenshot is unfinished. Internal work, briefs between roles, commits and files stay in English; owner-facing messages follow the recorded owner language.
- Executive briefs lead with the promised outcome and next move. Report risks plainly, with the evidence and recovery action. Let warmth follow naturally from the work.
- Remote access: Remote Control makes the app refuse `start_session` on that session's turns ("the user is working
  over Remote Control"). A chain session that must start sessions keeps it off, so its CTO and goldfish start as
  sidebar rows. The owner turns it on for a session they follow from a phone.
- Remote Control is the owner's, never a role's: no role turns it off (`set_remote_control` is for the owner's ask
  alone). A start refused for it falls back to the subagent at once; the goldfish keeps its own worktree and its
  `bigbang ledger start`, so `ledger graph` and the unsaved-work check still see it. The owner's one setting, Remote
  Control off by default for chain sessions, brings the sidebar nesting back.
- The CEO stays on its campus: it reads and edits only the campus repo, its notes folder and the files the shot
  names. The LAB's repo, notes and sessions are not its ground.
- Keep enough model headroom to dispatch and verify delivery. When a CTO ends, parks or drifts, recover the
  goal and handoff and check the remaining budget before starting a replacement. Use the host-supported
  fallback below if a session start is refused.
- The CEO raises the CTO's effort once, with the owner's allow.
- Never block on the owner (pstack `principle-never-block-on-the-human`). The owner supervises
  asynchronously:
  - **Proceed, then present.** Reversible work (code, tests, docs, branches, ticket splits, merges into
    `base`) goes ahead without asking. The brief reports what was done and why, so the owner corrects it
    afterward.
  - **Ask only for what an agent can't do.** That means irreversible or outward steps (the push to main,
    deleting data, sending a message outside the chain), money, a physical step, a sign-in, a permission
    prompt, and product direction. Even then, the CEO asks once, parks that ticket
    (`bigbang ledger park`), and the chain takes the next unblocked ticket in the same turn.
  - **Widgets trigger.** An owner widget (a `wrap_up` action, an approval card) is a button that fires one named,
    pre-decided action. Its label is the action and it carries no question. The CEO decides the plan, parks the
    ticket the button unblocks, and keeps directing independent tickets in the same turn.
  - **Route around prompts.** When a step trips a permission prompt, prefer a path inside the repo and its
    allowed commands. If there is none, the step is an owner step: park it, list its exact command in the
    brief, move on.
  - **Self-heal.** A problem one role notices is logged and fixed in the next round. It is never handed to
    the owner as a question.
  - **Gates ask for experiments, not permission.** When a safety gate blocks (hardware, data, money), the
    chain designs the smallest non-destructive experiment that yields the missing evidence, as in `loop.md`
    step 8. The owner gets one physical step, with exact setup and abort instructions, never a request for
    the evidence itself.
- Give each operational message one job. Name the active roadmap goal, what changed, the source, and the
  decision or acceptance step the receiver owns. Point to the handoff for durable context. Include a flagged
  antipattern when it can recur in this step. Surface conflicts and verify the source before dispatch.
  Coach with a decision question or principle. Delegate with inputs, boundaries and an acceptance check.
  For QA, ask the reviewer to try to falsify the result. Use a short example when the output is easy to misread.
- Sharpen delegation briefs (pstack `sharpen`) by answering four things:
  1. What a top professional would do here that the ticket doesn't ask for.
  2. The rawest material to start from: logs, the HAR, frames, the failing test's output, the code. Never
     a summary of them.
  3. The methods and tools that do it: the tagged test, the journey, `rg`, the gate, a 20-run pass rate.
  4. What outside the agents shows it is right: the test, the receipt screenshot, a measured number.
  The brief labels answers 2 and 4 `Raw evidence:` and `Outside check:`; `fix pits` fails a goldfish
  brief without them.
  A choice an experiment can settle is prototyped and decided from what was observed. Only product or
  preference choices go to the owner, batched into the brief.
- Every wake costs a full startup context (measured: about 75k tokens), so wakes are the budget:
  - **Ask once.** A question to the owner (only the kinds above) is asked once. A later wake that brings no owner answer and no new
    delivery ends with no message and no wake armed. A paused role stays paused (`bigbang ledger park`)
    until the owner speaks.
  - **One wake per delivery.** The CEO wakes for the owner and its CTO's QA delivery. The CTO wakes for the
    CEO's step and its goldfish's report. LAB leaves coaching for the CEO's next checkpoint in the handoff or
    stamped runbook. A direct coaching wake requires new evidence that would change an imminent decision.
    LAB waits for a CEO message only during the dementia intervention defined in `fix pits`.
  - **Stop when blocked.** When every open ticket waits on the owner, the chain ends its turns. There is no
    polling and no armed wake until the owner answers.
- The tank is context. Every call re-reads the whole conversation, so a CTO or goldfish past 250k input tokens spends most
  of its turns on history: one homelab CTO made 200 calls from 77k to 362k and 59% of its input came above the cap.
  At 250k a CTO writes its handoff (state, open tickets, next step) in the report to its CEO and ends its turn, and the
  CEO starts a fresh CTO; a goldfish reports and ends. Never carry a long chain in one session. `fix pits` fails it.
- Only the CEO talks to the owner. A CTO or goldfish never sets an owner question (Claude desktop: no `ask` in
  `wrap_up`); it proceeds on reversible work and puts owner-only steps in its report up the chain.
- One chain per campus. A cold CEO shot first stops the earlier shot's sessions and ends their ledger entries, so a dead
  chain never wakes. Sessions are never archived (owner, 2026-12-01: "sessions should not be archived"). Services
  (tunnels, dev servers, watchers) run through the campus task runner, never as a session's background task:
  one that outlives its turn wakes its session when it dies, even a day later.
  `fix pits` fails a subordinate's owner ask and a background task that outlives two wakes.
- Sharp, not sloppy (every role): the shared checkout stays on `base`; branch work happens in its own
  worktree (`git worktree add .worktrees/<branch> -b <branch> <base>`), and `bigbang` fails while it is off
  `base`. Read by line range, never `cat` a whole file to find one line. One command per call, so a refused
  hook names the step. QA uses raw evidence (the HAR, frames, the test's own output), never a report about it.
- Worktree graph: one writer per worktree, any vendor. The rules: [worktrees](../domain-snob/worktrees.md). The main checkout holds the CEO and CTO and stays on
  `base`. Each writing session (a goldfish, a Codex run, a parallel agent) starts from its own worktree and
  registers there. `bigbang ledger graph` prints role, ticket, worktree and branch for every live session.
  The CEO reads it before each brief, and a writer missing from it is stopped.
- Progress is never dropped: a goldfish commits WIP on its ticket branch before every turn ends. The
  ledger refuses `end` or `park` while its worktree holds uncommitted work. `bigbang` fails on any worktree
  with uncommitted files and no live session, and names the commit that saves it.
- Test browsers: headless, at most `[devenv] browsers` at once (default 2). `bigbang` adds `--headless` to
  browser MCP servers and fails while a headed or extra automated browser runs. QA reads screenshots the
  browser saved; nobody watches a window.
- Goldfish are nested sessions, for observability: each one shows under its CTO in the host's session
  tree (Claude desktop: `start_session`, `initiation: "user_asked"`, `context: "fresh"`, `model` Sonnet with
  `effort: "low"`; Haiku only for a CLI chore the brief names; `fix pits` fails any other goldfish model). The owner can watch, open or stop each one there. The CTO starts up to
  `[loop] swe` at once, one ticket each, on tickets whose files don't overlap. Each is logged
  (`bigbang ledger start swe <name> <id> <ticket>` from its worktree). The CTO QAs each report and lands
  them one at a time, as the gate's compare-and-swap on `base` requires.
  The CTO calls `start_session` for every goldfish first. A subagent is allowed only after that call is
  refused, and `fix pits` fails a CTO transcript that ran goldfish as subagents without a refusal.
- Starting without a click: Claude desktop refuses `start_session` on a turn another session's message
  woke, and leaves a card for the owner. So the CTO starts the goldfish it needs in turns it may start from:
  its first turn (from the CEO's `start_session`), and turns its own goldfish's reports wake. When the CEO
  wants new work, it starts a fresh CTO for the batch, so the starts happen in that CTO's first turn,
  instead of messaging a running CTO. Only when a start is still refused does the goldfish run as an
  in-turn subagent (Claude: the Agent tool, same model, `run_in_background`, the whole batch up to `[loop] swe`
  started together, never one per turn; `fix pits` fails a CTO that starts goldfish while none run), logged in the ledger with its ticket and worktree
  so `bigbang ledger graph` still shows it. A refused start (a peer-woken turn, Remote Control, any reason) falls back to that subagent at once,
  in the same turn; nobody waits for a better turn while a subagent can run. Only when the host denies the
  subagent too does the CTO start the goldfish in the next turn its own goldfish's report wakes, and it
  keeps other work running meanwhile. It never proposes a card (`own_initiative` or `offer`), and a start card is never an ask
  for the owner; `fix pits` fails both.
- The CEO starting a CTO follows the same fallback: a refused start (Remote Control, a peer-woken turn) runs
  the CTO as a subagent in that turn with the same brief. Never ask the owner to open a session elsewhere or to
  click anything so a role can start; the owner's only asks are owner steps.
- An owner step is only one of three things: a product decision, a physical action on a device, or a standing
  permission for a named, committed campus task (one exact allow rule such as `Bash(task <name>)`, for the
  owner to add to the campus's `.claude/settings.local.json`). Never ask the owner to run a command, to say
  whether they ran one, or to approve items one by one; those are the chain's work.
- A permission block is never routed around: never retry a refused action in another form. The CTO parks
  only that ticket, has a goldfish make the action a committed campus task, and keeps every independent ticket
  running in the same turn. The CEO asks the owner once, in one brief, for that task's standing permission,
  then keeps directing the rest of the burndown; a chain that stops while independent tickets are open is the
  leak.
- The CEO babysits with total QA: on every CTO note it checks the delivery itself (the shas are on base, the
  tagged test passes, the receipt shows the functional difference). Close a proved shot, re-rail a flat shot,
  or pause an open one at a genuine blocker.
  It forwards to the owner only what only a human can do, never a relay of the CTO's waiting state.
- No burndown, no build: when `bigbang` prints no `burndown:` line (a `FAIL: burndown` instead), fixing that
  is the CTO's next step, ahead of every ticket.
- When an active shot is waiting on a live child, arm the wake that delivers its result. Paused and closed
  shots keep their wakes off. Claude CLI: `SendMessage` with `notify_when_idle: true` on the session it waits on. Claude desktop
  (no idle notice, and child notes stop waking a parent after a long run of them): the owner starts the CEO
  under `/loop` (`/loop shot: …`), and the CEO sets `ScheduleWakeup` 1800s every turn while a ticket is open. Child notes are the main wake;
  the timer is the fallback, and a timer wake with no new delivery and no silent child ends at once with no message.
  When it wakes to a silent child, it reads the child's transcript, finds the stalled step, and sends the step
  again.
- Goldfish brief: the ticket line, its red test path, the files the test touches, and where to send the delivery
  (the CTO's pane or session id). History stays with the CTO.
- Ledger: `bigbang ledger start swe <name> <id> <ticket>` before a goldfish starts; `bigbang ledger end <name> <sha>` when
  it reports; `bigbang ledger park <name>` when it is blocked. An entry silent past `[loop] stale_hours` stops
  blocking.

## On Codex desktop

Trigger: the host is Codex desktop.

Use the [Codex chat glossary](../../../GLOSSARY.md#codex-chat-glossary) for project
chat titles, progress updates and final replies. Lead with the result. Add the
deciding command or a file link, then the one remaining decision if the owner
needs to make it. Use the app's run status for routine activity. Write a progress
message when evidence changes the plan or reveals a blocker. End the final
reply with the translated `TLDR:` line.

Apply steering in the current thread. An inline annotation identifies the
passage to revise. Use the owner's attached comment to decide the change and
keep the rest of the task in scope. Read referenced threads before using their
contents as evidence. Return an openable thread link for work the owner needs
to inspect. See the [desktop release notes](https://learn.chatgpt.com/docs/changelog).

Before calling a launch tool, verify that the requested model is available and
pass it explicitly. If the Super Human chose Terra, pass Terra. If the tool
cannot select the requested model, hold the launch and report the limitation.
Every launch using Astra requires the Super Human's explicit approval for that
launch, including via `collaboration.spawn_agent` and `create_thread`. A general
dispatch approval applies to the role only. Apply the same model approval rule
when retrying or delegating a launch.

Check the proposed launch with `python3 skills/fix/scripts/railgate.py codex-launch`.
Pass JSON on stdin with `model`, the launch tool's `available_models`, and
`requested_model` when the owner chose one. Use the host's exact model IDs.
Supply `approved_model` only when the owner's own message expressly grants
that model for this launch. Exit 2 holds the launch. This preflight checks the
inputs supplied to it. It cannot authenticate approvals or intercept app calls.

Choose the surface before dispatch. A request to open or steer named roles as
separate chats, to see them in a project's sidebar, or to recover missing
sidebar chats is a **project chat** request. With the owner's authorization,
resolve the exact campus project with `list_projects`, then use `create_thread`
with that project, the requested model and the role's effort. A request for
bounded subtasks within the current chat uses `collaboration.spawn_agent` when
authorized. Those agents are inspected from the parent and are not entries in
the project sidebar. If a request is ambiguous, preserve any established
surface preference in the conversation and state the route before dispatch.

The CEO starts the CTO; the CTO starts bounded specialists. Carry the owner's
authorization and report addresses in each brief. A prior approval is carried
forward for the same action. For project chats, record the role, project, real
thread ID and model from the app readback. Record a parent ID only when the host
returns one. Return an openable
chat using the app tool's creation directive when it provides one. Before
retrying or answering “where are they?”, look up the returned IDs, distinguish
missing or pending chats from internal agents, and reuse any verified project
chat. If the app thread tools are unavailable, report that limitation before
using a different surface. Reports stay in that campus chain. LAB coaches the
CEO and repairs shared methods.

- The coordinating lead preserves decisions, reasons and acceptance checks across
  turns. Give each specialist fresh context for one task.
- Load named Kit skills with `kit use`, follow their instructions and apply them
  to the brief. Naming Sharpen or Pits without applying it is not execution.
- Prefer a local coordinating chat. Its writers use isolated Git worktrees.
  Managed worktree creation is optional; a pending `clientThreadId` is not a
  running agent. Verify a real thread id and active turn before claiming a start.
  If setup stalls, recover through an available local chat path and account for
  the queued request so a late start cannot duplicate the chain.
- Choose explicit models from the owner's requested routing and the host's
  actual tool schema; set specialist effort explicitly from the runbook rather
  than inheriting the host default. Never transplant another vendor's model names or claim a
  nested sidebar hierarchy when the app exposes peer chats. Independent
  specialists may run concurrently when their files do not overlap.
- To collect reports in the current turn, put all outstanding project thread IDs
  in one bounded `wait_threads` call. Carry each returned cursor as `afterCursor`
  on the next wait, remove completed targets and act on a real change or a need
  for attention. A timeout is not a delivery. Do not list or reread unchanged
  chats to fill the wait. Internal agents use the collaboration wait instead.
  The coordinator generates no model tokens while the wait is blocked. A resumed
  model call and the workers' own turns still use tokens.
- For a human handoff, end the coordinator turn and use desktop completion
  notifications. If the coordinator itself must wake after ending its turn,
  use an existing external completion listener, when available. Match the child
  thread and turn IDs, deduplicate deliveries and wake the coordinator only when
  it can act. A notification or a local Stop hook alone does not resume a peer chat.
- Keep wait state with its source. A worker response uses the host's thread and
  turn cursor. An owner-only action waits for an owner message, with no polling
  or scheduled model wake. Finish independent work first. On resumption, run
  the live readiness check before acting on the reply.
- At briefing time, read the active model row in the [vendor index](../../../vendors/README.md).
  Give the frontier, the deciding receipt and the allowed fallback in the task prompt.
  Append corrections and new evidence to that prompt's chat as the shot progresses.
- Compare comparable saved Codex sessions with `python3 skills/fix/scripts/performance.py --codex <transcript>...`.
  Use the same measure before and after. Review complaint and repeated-approval
  matches against the original turns before drawing conclusions. A replay can
  report a symptom. A rule
  can be called enforced only after a refusal is observed on its actual tool.
- For a coaching change, record the expected result before replaying the same
  saved episode. Compare accepted outcomes, unsupported claims and redundant
  wakes. Keep the change only if the outcome holds and the measured behavior
  improves. A short brief states the receipt, the blocker and the next action.

## On Antigravity (agy)

Trigger: the host is Antigravity 2.0 desktop or `agy` CLI.

Start the campus **CEO** as a top-level conversation inside the **campus project** in the sidebar (never from
`cyber-skills`), so every child inherits that campus workspace and appears in its tree. Prompt a fresh CEO with
only `shot ROADMAP.md`: never stuff git shas, worktree paths, handoff paths or runbooks into the prompt. If
`ROADMAP.md` + `AGENTS.md` + `guardrail.toml` cannot carry a cold CEO on their own, fix the campus context first.

- **Nested sessions + reactive messaging:** inside the campus project, use `invoke_subagent` + `send_message` +
  `manage_subagents`. Each child gets its own `conversationId`, clean context, and `Workspace: "share"` (git
  worktree) for writers (`"inherit"` for readers/verifiers). Children appear nested in the **Auxiliary Pane →
  Subagents** (`Alt+J` in CLI), where the owner can watch or message them directly. `send_message` wakes parent,
  child and peers reactively — never poll in a loop; end the turn and wait for wakeup.
- **Swarm board (`/swarm` / `/teamwork`):** when the owner invokes `/swarm` or `/teamwork`, the CEO coordinates
  named workers (`@cto`, `@goldfish-*`, `@verifier`) with `workspace: "share"` on `/swarm board` (`Alt+S`).
  Idle workers stay in `waiting` (0 tokens) until `@mention`ed.
- **Cross-project & CLI limits:** `send_message` works only within the same `projectId` (both `invoke_subagent`
  and same-project left-sidebar `CreateConversation` threads); cross-project `send_message` is rejected by the
  host (`cross-project messaging is not allowed`). For cross-project dispatch, check `GetConversation`: if the
  target is `RUN_STATE_IDLE` (no writer collision) and the owner did not forbid a new thread, proceed immediately
  via `ConversationService/CreateConversation` in that `projectId` (carrying the prior thread's context) rather
  than asking the owner to copy-paste. Never spawn a right-pane `invoke_subagent` when the owner asks for a
  left-sidebar thread. `agy -p` CLI sessions run under `~/.gemini/antigravity-cli` and do not see desktop
  trajectories; use them for cold evals/tanks, not interactive babysitting.
- **Models:** CEO = Gemini 4 Carbon (mid); CTO = Gemini 4 Neon (top, medium); goldfish = Gemini 4 Carbon (low)
  or Gemini 3.8 Flash (small, CLI chores only). Never transplant Claude or Codex model names.

## On a Rex terminal

Trigger: the host is a Rex terminal.

When `REX_SESSION` is set, sessions are Rex panes in one window: the CEO on the left half, the goldfish in the
top-right quarter, the CTO in the bottom-right quarter.

1. The CEO starts the CTO in the right half:
   `rex split -s "$REX_SESSION" -b "$REX_BLOCK" --split=right --ratio 50 --label CTO --focus=false --json -- claude --model opus`.
2. The CTO starts each goldfish above itself, in the top-right quarter:
   `rex split -s "$REX_SESSION" -b "$REX_BLOCK" --split=above --ratio 50 --label "SWE <id>" --focus=false --json -- claude --model sonnet`
   (`--model haiku` for a boilerplate or CLI-chore goldfish).
   A fresh goldfish takes the place of the last one once the last one is ended or parked
   (`rex block close <pane>` first).
3. Right after starting a session, the starter waits for its prompt (`rex capture`), then turns on remote
   access and sends the brief: `rex send -b <pane> '/remote-control'`, `rex send-key -b <pane> enter`, then the
   `cto:` or goldfish brief the same way. The brief names the starter's own `$REX_BLOCK` as the report address.
4. Reporting up: the goldfish sends its report into the CTO's pane, and the CTO sends its QA delivery into the
   CEO's pane, with `rex send -b <parent pane> '<report>'` and `rex send-key -b <parent pane> enter`.
   Never send into your own pane.
5. Other vendors swap the command after `--` (Codex: `codex`, Pi: `pi`) and their own remote-access step, or
   skip that step when the host has none.

<!-- bigbang template da48653228ad; edit freely, bigbang then leaves it alone -->
