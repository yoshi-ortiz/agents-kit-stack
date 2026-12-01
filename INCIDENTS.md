# Value Breach Incidents

Record of product value breaches where Kit failed its core promise (skills callable across every configured agent without preloading the catalog), traced to root causes and structural fixes.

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
1. `skills/suite/babysitter.md` and `skills/suite/bigbang/specs/loop.md`: on such hosts the CTO runs goldfish as in-turn subagents (Sonnet for design and code, Haiku only for boilerplate); a start card is never an owner ask; the CEO answers it by sending the CTO back to the subagent route.
2. Same files: the CEO babysits each CTO note against the burndown and forwards only human-only steps.
3. Open: not yet verified in a live desktop `shot:` run.

### Follow-up: slow burndown (same day)
- Measured on homelab-infra dev over 36 h: 82 merges, 47 `docs/`, 3 that burned down MVP-0a (in 19 min).
- `bigbang` printed `FAIL: burndown: ROADMAP.md:31: MVP-0a does not match [ids] pattern MVP-[0-9]+` the whole time, so no burndown existed. MVP-0a also bundled 9 audit results as one ticket.
- Runbooks were write-once, so template fixes never reached the checkout.
- Fixes: `burndown.py` prints `drift: n/m base commits … name no epic ticket`; `loop.py` stamps the runbooks it writes and updates unedited ones, and names how to adopt edited ones; the loop template gets epic rules (one result per ticket, spec freeze, gates first, run size); the babysitter puts a failing burndown ahead of every ticket.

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
