# YSTACK ADK Workflow: Tiered Context, ROI Math & 4-Column Inventory

Source verbatim memo: [ONBOARDING.verb.md](ONBOARDING.verb.md). Core spec: [ADK.md](ADK.md). Terms: [GLOSSARY.md](GLOSSARY.md).

---

## 1. Memo — From 13 Memos to Tiered Context & Executable State Machine

The 13 memos are packed across the **L1–L4 Context Hierarchy** and **5 Umbrellas** so every session receives minimum signal at the exact moment it acts, with shared mutable state isolated behind explicit locks (`fcntl.flock` on `roots.json`, `marks.jsonl`, `pool.jsonl`).

| Context Layer | Budget / Trigger | What Lives Here | Owned By |
| --- | --- | --- | --- |
| **L1 — Always-On Start** | `≤ 150 w` bare & `Shadow` (`check.py`) | `SessionStart` **Flow Suite Router** (`(kit \| fix)` + `check → sketch (projection) → build → ship`): `Shadow`/`Won` → `sketch` (`methods.py start onboard`, build nothing); `Hunting`/`Derailed`/`Reopened` → `build`; `Built` → `ship` (`SendUserFile` + `flow.py grade`). | `adk/door.py`, `adk/rules.py`, `check.py` |
| **L2 — Runbook & Spec** | Loaded on demand (`0` L1 bloat) | **Disclosed seats** (`spec/seats/`: `golden-lab`, `campus-lead`, `goldfish`, `adk-cooker`); **Phase 1 (Steps 1–9)** collapsed into 4 disk-evidenced checkpoints (`index → project → hunt → grade`) in `docs/plan/onboard/`; **Phase 2 (Steps 10–11)** in `flow.py name` + `methods.py` (`brief`/`bigbang`/`bmad`/`gsd`/`egm`); unified ubiquitous language (`155` unique terms). | `adk/methods.py`, `spec/seats/`, `spec/BABYSITTING.md`, `spec/GLOSSARY.md`, `spec/ADK.md` |
| **L3 — PreToolUse / Stop Gates** | Per tool call (`≤ 0.16 s`) | **Step 12 (Zero unconfirmed build drain):** `ticket` refuses `kind: build` in `Shadow`; `card` (`unseen`) enforces **Required status check** on unjudged HTML/3D/`open_wizard`; `summon` enforces **Required properties** + buttons; `watch` (`quiet`/`stale`) enforces **Actionable page** / **Idempotent consumer**; `nest` holds line of command; `flow.py` enforces 1 active Goliath per campus + `fcntl.flock` on `roots.json`. | `adk/rules.py`, `adk/summon.py`, `adk/flow.py` |
| **L4 — 10% Marks, Spend & Grades** | `PostToolUse` (`get_usage`) / on-demand | **Step 13 (Residency Contract & Due Diligence):** `look()` + `audit()` logs `{tokens, usd, confirmed, late_hours, pareto}` to `marks.jsonl` (`fcntl.flock`), `score.py shift` tracks spend across Claude + Antigravity seats, and `grades.py` records owner votes/stars/vetoes in CSV. | `adk/door.py`, `adk/score.py`, `adk/grades.py`, `spec/MODEL.md` |

### The 5 Umbrellas Mapped to the 13 Steps
- **Orchestration (Steps 4, 5, 10, 11):** Seat hierarchy, parallel Lead + `golden LAB` projection, `golden solver` kanban (`prototypes → frontier value`), QA antitrust.
- **Recital (Steps 1–3, 6, 8, 9):** Goal index, cold QA/perf critique, `giant shadow` grading, projection memo + failing `check_cmd`, pre-shift hunt, bounded `giant grading` loop (`attempt < 3`, `tank < 95 %`).
- **Healing (Step 13):** 10% expense eval + Facepalm Pareto rank logging (`marks.jsonl`), in-place repair, `replay.py` regression proofs.
- **Shift Planning (Steps 7, 10, 12, 13):** President quality bar, shift epic clearance, zero unconfirmed build drain, `campus residency contract`, `ystack-wizard` live `aux_pane`.
- **Wizard:** Host navigation, zero-context skill pantry (`PACK.md`), multi-app CLI wrappers.

---

## 2. Essay — Theoretical ROI Math (Encoded in Structure, Not Prose)

1. **Working shift headroom (Goal 3):**
   $$T_{\text{work}} = 95\% - T_{\text{onb}}, \quad T_{\text{onb}} = c_{\text{base}} + \sum_{i=1}^{n} c_{\text{loop}}(i) \quad (n \le 3)$$
   Collapsing Steps 1–9 into 4 disk-evidenced checkpoints in `adk/methods.py` (`index → project → hunt → grade`) minimizes $T_{\text{onb}}$ and caps retry burn so working shift headroom stays maximal.

2. **Code-token ratio (Goal 2):**
   $$R_{\text{code}} = \frac{\text{Tokens}_{\text{code}}}{\text{Tokens}_{\text{code}} + \text{Tokens}_{\text{prose}} + \text{Tokens}_{\text{rework}}}$$
   Replacing onboarding prose with executable gates (`methods.py` evidence + failing `Check:` command + `run.py look --as projection` + `flow.allowed()` approval) drives rework toward zero and limits prose to President feedback.

3. **10% mark ROI (Goal 1):**
   $$\text{ROI}_{10\%} = \frac{\Delta \text{Verified Value} \cdot \mathbb{1}[\text{confirmed}]}{\Delta \text{Tokens}_{10\%} + \lambda \cdot \text{Facepalms}_{10\%}}$$
   Tracked per 10% mark in `~/.claude/adk/marks.jsonl` with `tokens`, `usd`, `confirmed`, `late_hours`, and top-3 `pareto` facepalms (`adk/door.py`).

---

## 3. Essay — Full ADK Workflow Inventory (4 Parallel Columns)

| 1. ROI Algorithm Spec (+ Method Starters) | 2. Suite Runbooks (Flow Rail — `cyber-skills/skills`) | 3. Umbrellas (`spec/ADK.md`) | 4. Context Layers |
| --- | --- | --- | --- |
| **Step 0 + Entry Router:** `(kit \| fix)` orthogonal · `check` → `Shadow/Won → sketch (projection / onboard)`, `Hunting/Derailed/Reopened → build`, `Built → ship` (`door.py:briefing`, `flow.goal`) | **`(kit \| fix)`** (orthogonal) · **`check`** (Step 0) → **`sketch (projection)`** · **`babysit`** · **`ora`** | **Healing** + **Orchestration** + **Shift Planning** | **L1** (`SessionStart` ≤ `150 w` bare & `Shadow`, `check.py`, `AGENTS.md`) |
| **Steps 1–4 (`index`):** Goal index, cold QA/perf critique, tag `giant shadow` (`pool.py shadow`), map line of command & campus · *Starter:* `methods.py start onboard` (`1-index.md`) | **`sketch`** (reuse domain index) · **`suite/determdinistic`** (structured audit) · **`suite/domain-snob`** (quality bar) | **Recital** (1–3) + **Orchestration** (4) | **L2** (`docs/plan/onboard/`, `pool.jsonl`, 0 L1 bloat) |
| **Steps 5–6 (`project`):** Parallel Lead + `golden LAB` projection, failing `Check:` (`methods.py` gate), `run.py look --as projection` (`card`) · *Starter:* `onboard` (`2-project.md`) | **`sketch`** (prototype what owner sees) · **`suite/rehearsal`** (off-screen visual proof) | **Orchestration** (5) + **Recital** (6) | **L2** (`docs/plan/onboard/`) + **L3** (`card` `judged.jsonl`) |
| **Steps 7–8 (`hunt`):** President quality feedback (lean Nippon / entry-plan bar), `golden LAB` warms pre-shift shadow hunt · *Starter:* `onboard` (`3-hunt.md`) | **`sketch`** + **`ora`** (4-bullet native briefing) + **`suite/babysitting`** | **Shift Planning** (7) + **Recital** (8) | **L2** (`docs/plan/onboard/`) + **Peripheral UI** (`ystack-wizard`) |
| **Step 9 (`grade`):** President `giant grading` (`flow.allowed()`); unpromoted loops (`n < 3`, `tank < 95 %`, delta required); promotes 1 active `GoliathOrder` + queues extras · *Starter:* `onboard` (`4-grade.md`) | **`sketch`** (turn approved behavior into frontier tickets) | **Recital** (9) + **Shift Planning** | **L2** (`pool.py catalog`) + **L3** (`flow.his()` transcript check) |
| **Step 10 (`clear_shift_epic`):** `flow.py name GOLIATH CHECK WORDS [--by due_utc]` (`fcntl.flock` on `roots.json`, single-Goliath lock) | **`sketch → build`** handoff | **Orchestration** + **Shift Planning** | **L2** (`rail/shifts.csv`, `~/.claude/adk/roots.json`) |
| **Step 11 (`golden_solver_kanban`):** Top-elite kanban (`prototypes → frontier value`), waves of single-ticket goldfish, QA antitrust (`camera.py`, `run.py look`) · *Starters:* `brief`, `bigbang`, `bmad`, `gsd`, `egm` | **`build`** (red→green ticket in worktree) · **`ship`** (live on base + Pareto walk + push brief) · **`kit`** (on-demand skills/MCP) · **`suite/rehearsal`** | **Orchestration** + **Wizard** (`PACK.md`, `tools.py`, `install.py`) | **L2** (`docs/plan/<method>.md`) + **L3** (on-demand skills & `PreToolUse` `ticket`/`nest`/`lead`/`sizes`) |
| **Step 12 (`guard_unconfirmed_build`):** Zero unconfirmed *build* drain; `ticket` refuses `kind: build` in `Shadow`, `shelf` guards `main`, `stray` guards worktrees | **`babysit`** (coach/cold-shot behavioral fixes) · **`suite/babysitting`** · **`suite/internal`** | **Shift Planning** + **Orchestration** | **L3** (`PreToolUse` `door.py` + `rules.py`, ≤ `0.16 s`) |
| **Step 13 (`eval_10pct_mark`):** `PostToolUse` (`get_usage`) logs `{tokens, usd, confirmed, late_hours, pareto}` to `marks.jsonl` (`fcntl.flock`), residency contract breach (`late`), top facepalm heal; `WinGate` | **`check`** (measure waste/Goliath burn, kaizen keep/revert, next frontier) · **`fix`** (pit crew harness repair) · **`suite/fat`** (burn the fat) | **Healing** (`facepalm.py`, `score.py`, `replay.py`, `check.py`) + **Shift Planning** | **L4** (`PostToolUse` `look`/`audit` → `marks.jsonl` + `corrections.jsonl`) |
