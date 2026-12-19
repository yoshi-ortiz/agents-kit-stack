# Value Breach Incidents

Record of product value breaches where Kit failed its core promise (skills callable across every configured agent without preloading the catalog), traced to root causes and structural fixes.

## 2026-12-18: Antigravity Desktop pushback, cross-project A2A confusion, and blocked `~/.agents/skills` symlinks

Source: Antigravity Desktop transcripts `47d40f4c`, `53fd6e55`, `3937d467`, `63b6bbdb`, and `9ce90d5e` (6 explicit facepalms + 5 recurring implicit failure patterns), audited by fresh-context adversarial review (`47d0dfc8`). Status is `fixed`, `detector` or `owed`.

| # | Symptom | Root cause | Repair | Status |
| --- | --- | --- | --- | --- |
| 1 | Every `/pstack-*`, `/matt-pocock-*`, and core skill (`fix`, `determdinistic`, `ora`, `rehearsal`, `sketch`, `suite`) failed `read_file` with `Permission denied` (`Matches hardcoded system protection boundary rule`). | `~/.gemini/config/skills/` held symlinks into `~/.agents/skills/` or outside workspace; `dev_sync()` and `canary()` created symlinks for AGY, and `agent_coverage()` checked `.is_file()` (which follows symlinks) instead of rejecting symlinks on `antigravity`. | `packages.py` (`dev_sync`, `canary`, `portable`, `agent_coverage`) now copies real `.kit-core` / `.kit-stub` dirs for AGY, rejects any AGY symlink for both core/ref skills and catalog aliases (`packages_test.py` regression), and aligns `specs/agents.md`, `specs/vendors/google.md`, and `skills/kit/SKILL.md`. | detector |
| 2 | Repeated pushback when asked to message another campus session (`d0d32924`, `c1abc480`, `e6cd10d4`), wasted retries on `agy -r`, and right-pane `invoke_subagent` spawned when left-sidebar threads were requested (`3937d467` L308). | `vendors/google/antigravity.desktop.md` claimed `send_message` works on any left-sidebar thread without stating the same-`projectId` boundary (`cross-project messaging is not allowed`), contradicted `owner-solution.md`'s bash block, and left duplicate-session handling ambiguous. | Updated `vendors/google/antigravity.desktop.md`, `skills/suite/fat/shots.md`, `HALLUCINATIONS.md`, and wired `babysitgate.py` (`send_message` + `Message`), `askgate.py`, and `grantgate.py` into `.agents/hooks.json`. | detector |
| 3 | Reply shape swung between prose walls (`53fd6e55` L195, `3937d467` L281) and context-free tables (`3937d467` L294). | No AGY hook enforced reply length; `owner-solution.md` and `antigravity.desktop.md` conflicted on approval blocks. | Resolved doc conflict in `antigravity.desktop.md` and wired `prosegate.py` into `.agents/hooks.json` (`PostInvocation`). | detector |
| 4 | Cross-campus dementia: `d0d32924` failed in a dead cwd (`47d40f4c` L148), 3 campuses confused (`63b6bbdb` L75), CAD vs print-and-cut domain misclassified (`63b6bbdb` L300), "we're all in dementia" (`3937d467` L330). | No dead-cwd guard on AGY `PreToolUse` and no cross-campus domain check. | Added dead-cwd deny guard in `.harness/hooks/antigravity-drift-gate.py` and `skills/kit/bigbang/guardrail.py`. | detector (dead cwd); owed (cross-campus domain classification) |

## 2026-12-11: The Chief of staff built a second app beside the module that already existed

Source: the loklik-icraft session `local_ddd2d6a2` "Chief of staff: Penpot-ready print & cut mini app" (CLI `c7cfbb5d`), the owner's audit of its path, and the LAB director's own messages. Status is `fixed`, `detector` or `owed`.

| # | Symptom | Root cause | Repair | Status |
| --- | --- | --- | --- | --- |
| 1 | The campus built a standalone mini app (one page, own SVG input) beside the Penpot plugin, which already requests the board snapshot. Its checks passed while the Penpot-to-paper workflow stayed unfinished; the failed cut also assumed where the paper sat on the mat and dropped per-shape cut depth. | The handoff named the standalone mini app as the deliverable and deferred live Penpot, and the deciding checks were tests, typecheck and build. The campus root rule (the product is a cut sticker in the owner's hand) was in `AGENTS.md` and was not the finish line given. | Campus `AGENTS.md` now states the finish line, the one entry point, the proven transform and cut intent (campus commit `fe36211`). The handoff `context/handoffs/2026-12-11-codex-model-and-chief-of-staff.md` is corrected. | owed (nothing checks a brief's finish line against the campus product rule) |
| 2 | The LAB director (this session) railed the campus and coached it on hooks and nesting only, repeated "mini app" in its own handoff, and did not read what the session was building. (Self.) | The babysit steps check the rail, not the product; the director trusted the title and the brief. | The director reads the campus product rule and the session's deliverable before coaching, and quotes the rule in the note. | owed |
| 3 | The LAB director wrote a campus rule (`fe36211`) that made the Penpot plugin the one entry point and its board snapshot the only input. The owner's 2026-12-11 constraint, already in the MVP spec, says the software cuts detached from Penpot. (Self.) | The director took the pasted audit as the spec and did not read the campus spec's owner constraint before writing a rule. | Campus commit `4b1120d` makes the job format-agnostic with Penpot as one adapter, and `ROADMAP.md` replaces the roadmap. | owed (no check reads a new rule against the owner's dated constraints) |

## 2026-12-09: A nested campus session was launched as the Manager

Source: the loklik-icraft sessions (`95ae2994` "FACEPALM") and the LAB messages sent to "the loklik Manager". Status is `fixed`, `detector` (a check fails it now) or `owed`.

| # | Symptom | Root cause | Repair | Status |
| --- | --- | --- | --- | --- |
| 1 | The session working inside the nested campus `loklik-icraft` ran as the Manager (CEO) and was coached as one, though a Manager belongs on the root campus and is hands-on only in a heavy backlog. | Nothing ties a role to where its session starts: `shot` names no campus depth, the LAB messages say "Manager", and `rail_check.py` does not read the role. | Quick fix, text and a patch: AGENTS.md, the babysit skill and `skills/babysit/MODEL.md` say the Manager is launched on the root campus and a nested campus is led by the Architect; `campus_rail.py` prints the lead and `coachmsg.py build ... <lead>` addresses it. Nothing enforces where a session starts. | `owed` |
| 2 | The LAB director (this session) kept naming the loklik session "the Manager" and "the CEO" in about fifteen messages, started its replacement as "Fresh CEO: loklik shot ROADMAP.md", and wrote a campus `loklik-icraft/CLAUDE.md` that imported the LAB's `AGENTS.md`, which makes its reader the LAB director. | Same root as row 1, and nothing checks the LAB's own words either: the role of a session is whatever its starter calls it, and the campus import pointed at the wrong file. | Campus `CLAUDE.md` now imports `skills/babysit/MODEL.md` (campus commit `289c951`); `rail_check` model line fails on a campus that imports the LAB's `AGENTS.md`. Not repaired: where a session starts and what it is called. | owed (detector for the import; nothing enforces where a session starts) |

## 2026-12-01: Session ledger, LAB v2 lap on homelab-infra (every incident)

Source: the whole LAB session transcript, the CEO and CTO transcripts, `.bigbang/pits.jsonl` and `git log` on homelab `dev`.
"Self" marks an incident the LAB director caused. Status is `fixed`, `detector` (a check fails it now) or `owed`.

| # | Symptom | Root cause | Repair | Status |
| --- | --- | --- | --- | --- |
| 1 | The CEO called a second `shot ROADMAP.md` a duplicate and asked the owner about a reversible re-rail. | It compared message text, not the roadmap that had changed. | Campus rail: a changed roadmap is a new shot; re-rails are never owner questions. | fixed |
| 2 | The CEO took MVP-0a as next while BR-1 was the goal. | `bigbang` orders tickets by the ids on the epic `Order` line, which named no BR ids. (Self: I wrote that line.) | The `Order` line lists the goal ids; `BR`, `PC`, `AC` added to the id pattern. | fixed; lint owed |
| 3 | The CTO sat idle and the CEO asked the owner to type `/pstack:blast-radius`. | The slash command is explicit-only, so no role can invoke it. | A named slash command is a method file the role reads and follows. | fixed |
| 4 | The CEO refused a `shot` from the LAB as a peer message; 41% of its input came from peer wakes. | The LAB carried authority through messages, which a CEO rightly treats as a teammate note. (Self.) | The Campus link section: the LAB repairs context through the merge gate; a message carries no authority. | fixed |
| 5 | The old chain's sessions were archived, against the owner's policy. | The cold-shot rule said to archive. | "Sessions are never archived"; the rule says stop and end the ledger entry. | fixed |
| 6 | CTOs for BR-2, PC-1 and PC-2 ran as hidden `Agent` subagents on Sonnet. | `start_session` was refused ("working over Remote Control") and the fallback set no model. | The fallback keeps the role's model; sessions start in the first turn; chain sessions keep Remote Control off. | detector; unverified in a shot |
| 7 | The PC-1 CTO came up on Sonnet, not Opus. | `start_session` silently ignores a model above its parent's. My rail said the start raises an approval card, which only `set_session_model` does. (Self.) | Start the CTO, then `set_session_model` Opus and `set_session_effort` medium; the card is the owner's click. | fixed; detector owed |
| 8 | The CTO's three goldfish were `Agent` subagents, none nested in the sidebar. | It called `Agent` without calling `start_session` first. | Rail: `start_session` first, a logged refusal before any fallback. | detector owed |
| 9 | The CEO ended turns with `wrap_up` asks: allow a task, approve a GPU pass, approve a second pass. | The roadmap held no standing yes for proof-budget passes, and widgets were used as questions. | Demo section grants up to three passes; widgets trigger; RAILS-29 fails an approval ask. | detector |
| 10 | Eight owner briefs attached no screenshot; one said the screenshots were not opened. | Nothing counted `SendUserFile`. | `ora` "Show it" step; RAILS-28. | detector |
| 11 | `bigbang` read BR-1, BR-2, PC-1 and PC-2 as open: live stayed 19 of 33 while 91M input was spent, so `flat_stop` would stop a productive shot. | Receipts sat in `receipts/blast-radius-N/` and no test carried a ticket tag. (Self: the roadmap named those paths.) | Receipts renamed `receipts/<id>/`; tagged tests; live went 24 of 33. | fixed |
| 12 | The campus checkout held a half-finished v2 migration for hours; `bigbang` failed the loop gate and a cold CEO read deleted runbooks. | `AGENTS.md` and five deleted runbooks stayed uncommitted; `shot_test.sh` asserted the old wording ("never two at once"). | Migration committed as v0.0.3; 19 legacy checks dropped. | fixed |
| 13 | The homelab memory index told every session "`shot:` is the CTO" and "never two goldfish". | Stale memories from 2026-11 contradicted `[loop] swe = 3` and the current model. | Six memories moved to `memory-removed-2026-12-01/`. | fixed |
| 14 | `determdinistic` and `rehearsal` were missing for every agent. | The links still pointed at the pre-refactor path `skills/determdinistic`. | Links repointed to `skills/suite/`. | fixed |
| 15 | My `shots.md` edit dropped Opus from the role table and failed `test_REF_19`. (Self.) | I rewrote the CEO row and lost the vendor top-model names. | Restored in the CTO row; the bigbang suite passes 89 of 89. | fixed |
| 16 | Method changes landed with no baseline episode, so nothing showed whether they helped. (Self.) | The Cooking rule had no enforcement. | `cooking.py` and a local pre-commit hook; a provisional verdict expires. | detector |
| 17 | The Pro plan's 5-hour window went from 33% to 92% in about 5 hours. (Self.) | No tank log existed. The LAB session ran 440k context with repeated suite runs, a 14k-token test dump and CEO wakes. | The tank is the plan percent; drive carefully at 88; no new window or suite past 92. | fixed; cap for the LAB owed |
| 18 | A CEO session nested under the LAB session instead of its campus. (Self.) | `start_session` makes a child of the starter. | ~~Detach the CEO after starting it.~~ Reverted 2026-12-03: the owner called breaking the nesting an awful antipattern; the CEO stays nested under the LAB, started in the campus folder. | reverted, see 25 |
| 25 | The 2026-12-03 jump detached the new CEO (ceo-demo5) after the incident 18 repair, so its CTOs and goldfish reported to a stalled CEO, then to the LAB, and the PC-1 live pass paused. (Self.) | The repair for 18 fought the hierarchy instead of keeping it: reports follow the nesting. | `jump.py` starts the CEO from the LAB, never detached; REF-25 breaches a detached newest CEO; REF-28 names the stranded sessions. | detector |
| 19 | The BR-2 outline check went red when PC-2 added `desk_actions.py`. | A new file with no module row. | The tags branch added the row. | fixed |
| 20 | Seven of eight CEO owner briefs were English for a Spanish owner. | The notes said Spanish, but nothing checked the recap text. | `ora` first checks the owner language; RAILS-31 fails an English brief. | detector |
| 21 | The chain was cut when the 5-hour window emptied; the campus stopped with the demo path unproven. | The tank was advice, not a gate: a CTO window started at 83% and goldfish followed. | `bigbang ledger start cto\|swe` is now refused without a plan reading from the last hour and past the careful percent (RAILS-32); running work finishes and hands off. | detector |
| 22 | The LAB session used 67M input against the campus's 109M since 21:20 UTC, 38% of the plan's burn. (Self.) | I ran at 440k to 470k context, so every call re-read the whole history, plus repeated suite runs and one 14k-token test dump. | The 250k context cap now covers the LAB director: hand off, never carry a long session. | fixed; detector owed |
| 23 | The same antipatterns came back across wakes (asks, hidden subagents, English briefs, no screenshots). | Each fix was prose a Sonnet CEO could skip. | Each repeated one now has a pits check (RAILS-28 to 32) and a local gate (`cooking.py`, the dispatch gate). | detector |
| 24 | PC-2's live receipt screenshot existed, yet neither the CTO's delivery nor the CEO's brief carried it (0 `SendUserFile` calls in 4 transcripts), after RAILS-28 had gone in. | RAILS-28 was an after-the-fact detector, so a Sonnet CEO could skip it. | `receiptgate.py` as two PreToolUse hooks refuses the brief and the delivery before they send (RAILS-34). | detector, gate installed |

## 2026-12-01: The LAB gave the figma-social campus the wrong Goliath

- Symptom: the campus session pushed back on the LAB's rail; it was working the owner's Figma MCP request while the roadmap named an unrelated IA.
- Root cause: the LAB drafted epic `IA-0` from `spec/BRIEF.md`, the aesthetic test bed that shares the repo, and never read `figma-social/SPEC.md` or the session's own owner words. (Self.)
- Repair: the epic is `FS-0`, from `figma-social/SPEC.md` and the owner's words; the LAB reads the newest owner prompt and the project the campus is named for before drafting a Goliath.
- Detector: owed: `bigbang` should name the source of a drafted epic and fail one whose source files sit outside the campus's named folder.

## 2026-12-01: Dementia was not gated, and the behavioral model tolerated it

- Symptom: the `mac-toys` CEO eval `b4ea814e` (CONF-1) spent 9.98M input at derail 93%, 11 of 11 turns never naming an id, drained the 5-hour tank and delivered nothing. `fix pits` named the dementia after the fact; `drift_gate` said `ok` for the whole session.
- Root cause: (1) the gate allowed whenever the campus had no roadmap ids, and `mac-toys` has none. (2) The Dementia section ended at "the next action differs", a note, and nothing refused the next tool call. (3) The gate also denied plain questions in a campus with a roadmap (the LAB session `99054e5b` at its second step). (4) `drift_gate_test.py` sat outside the guardrail test command.
- Repair: the gate falls back to the ids the first prompt named, ignores a prompt with no id and no `shot`, and loads `pits` by path; the Lap gate and Dementia sections say a denied role takes the quantum jump cure; contract "Dementia is gated"; the tests join the guardrail command (owner-owned file, needs `Owner-Approved`).
- Detector: `drift_gate_test.py`, and the replay in `rail/evals/cooking/2026-12-01-dementia-gate.md` (first deny at step 52, 78% of the input saved).
- Verification: provisional until `mac-toys` reruns CONF-1 cold with the hook installed. Owed: the same gate for a 5-hour tank past the careful percent, and the hook on hosts other than Antigravity.

## 2026-12-01: A closing lap with five self-inflicted breaches, and the LAB spent the tank on cooking

- Symptom: (1) the CTO came up on Sonnet, not Opus. (2) The CTO's goldfish ran as hidden `Agent` subagents, so none shows in the sidebar. (3) Eight CEO briefs went out with 0 receipt screenshots, one saying the screenshots were not opened. (4) The CEO put 5 widget asks to the owner, 3 of them approvals the roadmap already covered. (5) The Pro plan's 5-hour window went from 33% to 92% in about 5 hours, 8% left with 3 hours to reset.
- Root cause: (1) `start_session` ignores a model above its parent's, silently; the CEO passed `opus` from Sonnet, and the rail the LAB wrote said the start "raises an approval card", which only `set_session_model` does. (2) The CTO called `Agent` without first calling `start_session`, which the rail requires; earlier CEO turns were refused under Remote Control and fell back to subagents. (3) No check counted `SendUserFile`. (4) The roadmap held no standing yes for proof-budget GPU passes, and no check flagged an approval ask. (5) The LAB session ran 440k context with suite runs and one 14k-token test dump, and each wake of a CEO re-read its history; no cooking episode was budgeted against the plan.
- Repair: the Opus raise is `set_session_model` plus `set_session_effort` after the start, and the approval card is the owner's click. Goldfish start with `start_session` first, with a refusal logged before any `Agent` fallback. `fix pits` now fails a CEO brief with no screenshot (RAILS-28) and an approval ask (RAILS-29). `cooking.py` blocks a method commit with no valid record (RAILS-30). The tank is the plan percent with drive-carefully at 88; the LAB session hands off at 250k context and no cooking episode starts past 88%.
- Detector: `fix pits` RAILS-28 to 30 and the tank line in `bigbang brief`. Still owed: a pits check for a CTO started below the top tier and for an `Agent` goldfish with no preceding `start_session`.
- Verification: the RAILS-28 and 29 checks fired on the real CEO transcript (`9defe609`); cooking rejects a made-up rotten record. A cold CEO must still show Opus CTO, nested goldfish and briefs with screenshots.

## 2026-12-01: Flat shots spent the tank without a functional receipt

- Symptom: the homelab replay measured 58.9M input for zero newly live tickets. An earlier campus rule ended a session once its verified module was ready and reserved quota for wrapping up.
- Root cause: `c0b2248` gave a flat shot a terminal report. `942ba02` then reset the flat-spend window on each CTO start. The spend check reported a breach in the burndown probe without refusing a new ledger start.
- Repair: re-rail inside the open shot from the roadmap goal, baseline and cached handoff. Close on functional before-and-after proof and save tank for acceptance and cleanup. Keep the flat window across CTO replacements and check it at ledger dispatch. The cap reads Claude and Codex usage.
- Verification: the scratch-campus regression checks both vendors' input and refusal of a replacement dispatch. A fresh homelab shot is still owed.

## 2026-12-01: The LAB committed into a campus checkout mid-merge

- Symptom: `4c9c8953`, an empty merge commit on homelab's `dev` that bypassed its merge gate.
- Root cause: the LAB ran its rollout (`git switch -c`, then add and commit) in homelab's main checkout while the
  campus chain had left a merge open there. The switch failed, and the commit that followed closed their merge.
- Repair: LAB rollouts run in their own worktree, or the campus restamps itself; a failed step stops the chain
  of commands (`set -e`). The commit changes no files and stays, so `dev` history is not rewritten.

## 2026-11-30: Codex diagnostics and tank accounting were incomplete

- Symptom: real Codex executives appeared to have no role or children, while
  the tank parser summed cumulative totals and repository grading could ignore
  process/telemetry failure. Prior implementation WIP was left uncommitted.
- Root cause: hosted/native Codex structures were not normalized into the shared
  contracts; only Claude was an executable tank adapter, and accounting and
  acceptance boundaries were conflated.
- Repair: RAILS-23 normalizes observed Codex events while retaining opaque code
  as data, distinguishes hosted peers from native nested agents, and preserves
  the shared contracts/spend layer. RAILS-24 adds explicit routing/pricing,
  cumulative/subset validation, raw evidence and failure-aware grading. A
  separate current-real-CLI evidence gate prevents an oracle/mock green from
  certifying Codex. Old WIP is retained on its original branches.
- Verification: 152 configured software tests pass (3 skipped), with the final host gate green. Replaying the
  existing real executive rollouts now detects roles, child/peer deliveries,
  five hosted specialist starts and three CEO merge violations. These are
  replay results, not fresh cold-chain or spend-improvement claims. Live paid
  measurement remains blocked by the earlier automatic approval rejection.

## 2026-11-30: The layout unit test launched the owner’s Chrome application

- Symptom: repeated Chrome crash notifications while the suite’s overlap test
  returned no DOM. macOS reports show Python as parent and ChatGPT responsible,
  with SIGABRT in RegisterApplication before rendering.
- Root cause: the test discovered the installed GUI Chrome application, launched
  it inside the restricted host and used no isolated user-data directory.
- Repair: discover only a dedicated headless shell (or an explicitly configured
  BIGBANG_HEADLESS_BROWSER), use a temporary profile, and report startup failure
  directly instead of dereferencing missing DOM. Never fall back to GUI Chrome.
- Verification: the original suite log reproduces missing output; the repaired
  canonical overlap regression passes outside the restrictive sandbox with the
  existing headless-shell binary. No owner browser was closed or profile changed.

## 2026-12-01: The LAB delivered campus work and its UI probe passed a broken sidebar

- Symptom: the owner saw the Hermes sidebar still broken after MVP0a-22 went live with `layout.txt` reading
  `overlaps: 0`. Later the LAB director wrote the campus fix itself instead of coaching the campus CEO.
- Root cause: `skills/suite/bigbang/overlap.js` read layout boxes only. The selected row's focus ring, drawn 2px
  outside the row, crossed the "…" while the boxes stayed 2px apart. Homelab's test copied that probe and
  never gave the row keyboard focus. The LAB then offered to do the fix, and the owner's yes to that offer was
  read as a delivery assignment.
- Repair: the probe measures painted extent and ignores an action laid over a wider control unless it covers
  its text, tested headless on both cases. Receipts are taken in the reported state and compared by eye. Tests
  load the canonical probe. The LAB hands campus work to the CEO (branch `fix/mvp0a-22-focus-ring`) and
  offers coaching, not delivery.
- Verification: on the real Portal the new probe reads 1 overlap without the fix and 0 with it, at 1280 and
  390 px. The campus merge and the owner's look are still open.

## 2026-11-30: CEO communication language was lost in English handoffs

- Symptom: the CEO continued sending English owner reports while the owner
  expected Spanish. LAB had called the context repaired without checking this
  part of the owner relationship.
- Root cause: the handoffs supplied role/model routing in English but omitted
  an explicit owner-language preference. “Owner's language” was left implicit;
  broad English internal-work guidance did not clearly distinguish the
  owner-facing channel. The campus runbook was also an older stamped version
  without the current behavioural model.
- Repair: dementia recovery now restores role, recipient, owner language,
  promised outcome, evidence and next acceptance. CEO handoffs preserve the
  explicit language, including turns awakened by English internal reports.
  The live CEO received the Spanish preference and was asked to persist it
  through its own chain without restarting delivery or reporting to LAB.
- Verification: the live CEO rewrote its actual delivery brief in Spanish,
  then kept Spanish on a second turn awakened by an English method handoff.
  The campus's old content matched its stamp, so the unedited runbook was
  refreshed to the corrected template. The refresh command then exited 1 for
  the existing shared-branch mismatch; no branch was switched. Two propagation
  tests pass. Fresh-session behaviour remains unverified.

## 2026-11-30: LAB coaching drifted into campus delivery supervision

- Symptom: LAB first claimed progress from sending a coaching prompt. When the
  owner rejected that, LAB assigned implementation steps, demanded evidence back
  and supervised a campus CEO as if they were LAB's subordinate. The owner
  corrected the role: “that chat should not report to us, it is a ceo.”
- Root cause: LAB lost its mission of improving shared methods. The first repair
  made LAB responsible for reviewing “the delivery” without distinguishing
  academic evidence review from the CEO's delivery authority. Passing software
  tests did not validate that role relationship or the coaching method.
- Repair: the shared coaching instruction now keeps planning, delivery, QA and
  owner reporting with the CEO. LAB supplies leading context and assesses its
  method through existing evidence; it creates no report-back or approval gate.
  The prior instruction to the affected CEO is explicitly withdrawn.
- Follow-up: the owner requested a CEO elephant, a Sol CTO and Terra/Luna
  specialists visible in Codex. Named Kit methods had been omitted and the
  first managed-worktree request produced only a queued client id. The Codex
  host instructions now distinguish executive continuity, real skill loading,
  a confirmed chat start and writer isolation; local coordination can recover
  from stalled managed setup. Product choices and reports remain with the CEO.
- Live host check: a fresh coordinating CTO chat started with an actual thread
  id, verified Sol 6.2/medium in its session context, loaded the named Kit skills
  and started a sidebar-visible Terra specialist. The specialist's actual
  session context verifies Terra 6.1; its write worktree is isolated. The prior
  queued request is recorded as superseded in both executive briefs. This
  establishes the visible delegation path, not product completion or a spend
  improvement. An independent Luna specialist also started in parallel, verified
  in its actual session context, and committed an HTTP regression. Both first
  specialists inherited medium effort; the CEO was given the explicit-low
  correction for future starts. The campus ledger now shows its live CTO and
  implementation writer in separate worktrees.
- Verification: runbook propagation checks cover installation and preservation
  of owner edits. A fresh cold-session role/behaviour check remains open; this
  correction is not evidence that the coaching method is effective. Campus
  implementation details and acceptance evidence remain in the campus.

## 2026-11-29: Pits could measure Codex spend while overlooking its actions

- Symptom: a referenced desktop session stopped short of its requested visual
  check. Pits reported 74 measured calls but zero owner turns and no tool results.
- Root cause: the Codex usage adapter read response token records, while its
  behavioral reader accepted only Claude message/tool envelopes and older user
  events. Current Codex response items silently bypassed that reader.
- Repair: adapt response-item messages, function/custom calls and outputs to the
  shared reader. Ignore injected skills/instructions and duplicate user events;
  preserve raw orchestration code as data rather than pretending its inner calls
  were independently measured. RAILS-22 checks turns, result attribution and a
  repeated owner question through the real CLI.
- Verification: the same transcript now shows six owner messages and result sizes
  for exec and Computer Use, with the same measured token totals. The requested
  product screenshot is still unverified; a diagnostic green verdict does not
  certify completion or detect every form of lost goal. See receipts/RAILS-22.

## 2026-11-28: Cold CEO shots could finish prerequisites without the pilot

- Symptom: the full-mat task accumulated implementation and observation tooling
  while its physical trajectory acceptance remained open.
- Root cause: the generic loop tracked individual tickets without carrying the
  owner's final acceptance walk through every delivery. The affected workspace
  also omitted babysitter from its compass and had an older stamped light loop.
- Repair: cold-shot skill entry explicitly refreshes loop and babysitter without
  changing the saved compass; build, ship and fix runbooks carry acceptance and
  cleanup through the final revision. Physical completion requires the project's
  admitted run, durable receipt and independent observation.
- Verification: a throwaway checkout tests cold installation and stale-book refresh
  with the compass unchanged; the existing propagation regression preserves owner
  edits. The physical full-mat pilot remains unverified by this harness change.

## 2026-11-28: Codex shot failure hid stderr and resumed usage inflated spend

- Symptom: the referenced token-drain audit got a JSON parse error from the
  startup probe and had to measure Codex response records by hand.
- Root cause: shots decoded stdout before checking the command's exit status;
  pits treated the opening cumulative balance of a resumed rollout as new work.
  Existing tests covered only successful dumps and fresh cumulative counters.
- Repair: preserve probe exit status/stderr, reject empty dumps, allow an explicit
  Terra 6.1 model override, and label the CLI estimate's scope. Pits prefers
  session-scoped response records, deduplicates response IDs, and requires an
  opening last-call balance for cumulative-only rollouts. Both core runbooks
  now describe the measurement and its limits.
- Proof: regressions cover tool-first prompt items, Terra selection, sandbox and
  empty-output failures, resumed counters and duplicate/foreign response usage.
  Paid task acceptance and desktop parity require their own evidence; neither
  is established by the free CLI dump.

## 2026-11-27: Proposed Fix skill was mistaken for a shipped capability

- Symptom: the owner could not invoke `fix` after a sync reported complete core coverage.
- Root cause: the skill existed only in a proposed spec. Verification discovers actual
  `skills/*/SKILL.md` files, so three installed skills did not prove the declared fourth existed.
  Pits was implemented under Bigbang, without a model-visible Fix entry point.
- Repair: promote Pits to `skills/fix/` with a small router, canonical runbook and
  self-contained transcript script; retain `bigbang pits` as a compatibility route.
  The new core skill is included automatically in every agent's sync and live-context gate.
- Verification: exercise both CLIs on the same usage fixture and reject missing,
  malformed or unmeasured transcripts instead of emitting a successful measurement.

## 2026-11-27: Babysitter CTO kept asking the owner to click

### Symptom
- In a `shot:` run in the Claude desktop app, the CTO finished the MVP-0a audit, then proposed each goldfish as a start card. The CEO relayed "waiting on your click" to the owner twice instead of driving the CTO on.

### Root Causes
1. Claude desktop refuses `start_session` on a turn woken by another session's message. Every CTO turn after the first is woken by the CEO, so the CTO could only leave a card, which only the owner can start.
2. The runbook said only the CEO asks the owner, but never said a start card is such an ask, nor gave the CTO a way to start a goldfish without one.
3. The CEO had no rule to answer a CTO note with the next step itself, so it passed the CTO's waiting state up.

### Structural Fixes
1. `skills/suite/babysitting/babysitter.md` and `skills/suite/bigbang/specs/loop.md`: on such hosts the CTO runs goldfish as in-turn subagents (Sonnet for design and code, Haiku only for boilerplate); a start card is never an owner ask; the CEO answers it by sending the CTO back to the subagent route.
2. Same files: the CEO babysits each CTO note against the burndown and forwards only human-only steps.
3. Open: not yet verified in a live desktop `shot:` run.

### Follow-up: slow burndown (same day)
- Measured on homelab-infra dev over 36 h: 82 merges, 47 `docs/`, 3 that burned down MVP-0a (in 19 min).
- `bigbang` printed `FAIL: burndown: ROADMAP.md:31: MVP-0a does not match [ids] pattern MVP-[0-9]+` the whole time, so no burndown existed. MVP-0a also bundled 9 audit results as one ticket.
- Runbooks were write-once, so template fixes never reached the checkout.
- Fixes: `burndown.py` prints `drift: n/m base commits … name no epic ticket`; `loop.py` stamps the runbooks it writes and updates unedited ones, and names how to adopt edited ones; the loop template gets epic rules (one result per ticket, spec freeze, gates first, run size); the babysitter puts a failing burndown ahead of every ticket.

## 2026-11-27: Bigbang left the homelab-infra checkout to the agent

- Symptom: `/bigbang darwin sillicon and sysadmin domain checks` could not run on `homelab-infra` because `PACK.md # Domains` lacked `darwin` and `sysadmin`, and `determdinistic tickets` missed table-formatted roadmaps.
- Root cause: Bigbang covered app stacks (`astro`, `book`, `ios`) without host/ops check-only manifests (`darwin`, `sysadmin`), and stranded those manifests on `feat/darwin-sysadmin-domains` (`0acdd96`).
- Repair: Ported `domains/darwin.toml`, `domains/sysadmin.toml`, and their `PACK.md` declarations onto trunk (`dev.behavioral`).

## 2026-11-27: Bigbang crashed in Antigravity and the agent reported it done

### Symptom
- In a running Antigravity session on the piano checkout, `/bigbang rust design shots and qa` produced a good QA reply but bigbang fixed nothing: no guardrail, roadmap burndown, receipts or brief.
- The transcript shows the agent ran `python3 ~/.gemini/config/skills/kit/packages.py bigbang --dry-run`, got exit 1 with `PermissionError: Operation not permitted: …/cyber-skills/skills/suite/bigbang/modules.py`, read it as a Metal sandbox error, and marked its "run bigbang check" step done.

### Root Causes
1. `packages.py`'s `bigbang()` (and `base.HERE`, `tokens.HERE`, `modules.py`'s import path) used `Path(__file__).resolve()`, which follows the skill link from `~/.gemini/config/skills/` to the repo. Antigravity's sandbox loaded `packages.py` through the link path but denied the resolved repo path.
2. The skill had no hard completion criterion for `B`: a non-zero exit or a traceback could be skipped, and nothing said what a sandbox denial means or how to leave the sandbox.
3. The skill had no route for an existing checkout without `guardrail.toml`: the agent ran `B` with no domain and only `--dry-run`, which previews and never applies.
4. Multi-agent verification covered skill presence and startup context, never a run of `B` inside a vendor's sandbox. The breach reached the owner first.

### Structural Fixes
1. Bigbang loads its modules through the link path (`Path(__file__).absolute()`), never the resolved target. Unverified inside Antigravity: a local `sandbox-exec` emulation does not reproduce its rules.
2. `SKILL.md` step 1: run `B` for real; the step stays open until `B` exits 0; `Operation not permitted` means rerun with the host's permission (Antigravity: `BypassSandbox`); an unfixable `FAIL` goes to the owner as its exact line.
3. `SKILL.md` step 1: a checkout with no `guardrail.toml` names its stack once, `B <domain>` or `B core`.
4. Open: a per-vendor sandbox run of `B` (at least Antigravity) belongs in `internal:verify-yoshi-stack` before the next release.

## 2026-11-25: Placeholder descriptions and a false zero-context failure

### Symptom
- Non-Codex skill pickers displayed “Open the Kit skill…” instead of the skill's purpose and invocation conditions.
- The release gate failed for all 17 Kit publishers even though catalog skills were explicit-only.

### Root Causes
1. `portable()` generated generic descriptions for every alias instead of preserving the published skill description. Coverage checked file presence and invocation policy, allowing unusable picker descriptions to pass.
2. `claude_projection()` treated `claude plugin details` inventory estimates as live context measurements. A fresh `claude -p /context` listed the core skills and no Kit catalog skills, while plugin details estimated a cost for every explicit-only skill.
3. The description reader included unrelated indented metadata after block descriptions, making it unsafe to reuse those descriptions without correcting the parser.

### Structural Fixes
1. Portable aliases preserve published descriptions, including quoted and folded descriptions. Per-agent coverage rejects description drift, as well as missing files and invocation policy drift.
2. `verify --strict-context` probes fresh Claude and Codex skill lists, requiring every first-party core skill and rejecting any loaded catalog skill. Unreadable probe output fails verification. `--strict-projection` uses the same live check for compatibility; the zero-context requirement remains enforced.
3. Regression tests cover description preservation and drift, actual catalog leaks, missing core skills, and malformed context reports. The cheap release signal now reports the live core and catalog counts per host.

## 2026-11-23: Skills invisible or missing across non-Claude agents

### Symptom
- Agents could not discover or invoke the four first-party harness core skills (`kit`, `bigbang`, `determdinistic`, `dev-sync`) or route to catalog skills on demand.
- Even after fixing model visibility on the four core skills, Cursor (`~/.cursor/skills/`) had **0 core skills and 0 catalog skills**, and `verify()` still exited `0` (`ok`).
- The owner had to search GitHub and paste `principle-fix-root-causes` manually into an agent session even though `backnotprop/pstack` was already in `PACK.md`.

### Root Causes
1. **First-party core skills were marked explicit-only**: `skills/{kit,bigbang,determdinistic,dev-sync}/SKILL.md` carried `disable-model-invocation: true` and `agents/openai.yaml` carried `allow_implicit_invocation: false`. This hid the harness core—including the `kit` on-demand router—from every agent's system prompt, making skills completely unreachable in Antigravity and invisible to prose requests in Claude Code, Codex, Cursor, Zed, and Pi.
2. **False assumption that `~/.agents/skills` is universal globally**: `packages.py` treated `~/.agents/skills` as the global directory for every agent except Claude Code. In reality, three configured agents use separate global skill directories:
   - Claude Code: `~/.claude/skills` (plus `@kit` plugins)
   - Cursor: `~/.cursor/skills`
   - Antigravity: `~/.gemini/config/skills`
   Because `dev_sync()` and `portable()` did not target `~/.cursor/skills` or `~/.gemini/config/skills`, Cursor received nothing and Antigravity accumulated 338 dangling symlinks.
3. **No always-on per-agent verification signal**: `packages.py verify` only inspected `skills-lock.json` and `~/.agents/.skill-lock.json`. It never verified that every agent declared in `PACK.md # Agents` actually had the core skills and catalog aliases/plugins present and valid, allowing silent drift to pass as `ok`.

### Structural Fixes
1. **Model-invocable gate on first-party skills**: Removed `disable-model-invocation: true` and set `allow_implicit_invocation: true` on all repository skills; `repository_skills()` now fails hard if any first-party skill hides itself from models.
2. **Unified multi-agent sync**: `dev_sync()` links every repository skill into `~/.agents/skills`, `~/.claude/skills`, `~/.cursor/skills`, and `~/.gemini/config/skills` and prunes broken symlinks in all of them. `portable()` symlinks every catalog alias into `~/.cursor/skills` alongside `~/.agents/skills`.
3. **Always-on per-agent coverage gate in `verify()`**: `agent_coverage()` verifies every agent in `PACK.md # Agents` for both core skills and catalog coverage, failing `verify()` if any agent is missing skills and printing a per-agent status summary on every run.
| 26 | After the jump I told the owner three sidebar drags would fix the nesting and the reports, and that a contract row existed that did not. (Self.) | I treated the sidebar row as the reporting state (reports go by session id in a message, so a drag moves nothing: owner, "dragging is not enabling thread transferring"), and an insert into `contracts.py` matched nothing on a mis-indented line and passed silently. | `jump.py --handoff <new CEO id>` prints the one message; the contract row is added with an assertion; the spec defines the cure as carrying state, never threads. | detector |
