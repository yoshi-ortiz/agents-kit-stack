# Golden Solver — Presidential Workflow Spec

Concluded via `/matt-pocock-loop-me` (2026-12-27) for Antigravity Desktop and Claude Code.
Core specs: [WORKFLOW.md](WORKFLOW.md), [ADK.md](ADK.md), [BABYSITTING.md](BABYSITTING.md), [GLOSSARY.md](GLOSSARY.md).

---

## 1. Trigger (Project Codebase Scope)

- **Activation:** Running `/kit` (which executes `python3 adk/install.py install <PROJECT_DIR>`) inside a project codebase directory.
- **Wiring:**
  1. Registers `<PROJECT_DIR>` in `~/.claude/campuses.json`.
  2. Installs `adk/door.py` hooks in `<PROJECT_DIR>/.claude/settings.local.json` (Claude Code).
  3. Merges a `"ystack"` hook block into `~/.gemini/config/hooks.json` (Antigravity Desktop: `SessionStart`, `PreInvocation`, `PreToolUse`, `Stop`), preserving existing entries (`cmux`, `yoshi-stack`).
- **Scope Guard:** In Antigravity Desktop, `adk/door.py` checks `flow.campus(cwd)` first and exits `0` silently outside registered campuses. Non-campus chats incur zero overhead and zero behavioral change.

---

## 2. Two Disjoint State Seams (Merged Only at Read Time)

Never share one mutable state file across architecture and shift orchestration:

| Seam | Purpose | Disjoint State File | Owned By |
| --- | --- | --- | --- |
| **a. Project Brief** | **Quality domain architecture** — system invariants, `Dev · Test · Prod` lanes, roadmap units, spacious/legible HTML brief | `~/.claude/adk/state/<campus>/brief.json` (`briefUri`) | Architect / `sketch` |
| **b. Shift Planning** | **Antitrust productivity** — active Goliath, **Required properties** Shift Card (`adk/summon.schema.json`: spend by login/seat, line of command, tickets, SBAR lever), **Actionable page** / **Idempotent consumer** (`watch`/`quiet`/`stale`), 10 % marks, facepalm Pareto, owner grades (`grades.py`), open backlog | `~/.claude/adk/state/<campus>/shift.json` (`proposal`) + `summon.{json,html}`, `rail/shifts.csv`, `marks.jsonl`, `pool.jsonl` | Golden LAB / Babysitter (`spec/seats/golden-lab.md`) |

**Progressive enhancement & Capability negotiation:** `adk/summon.py` always produces a local `summon.html` + structured `AskUserQuestion` levers as the universal base; where the host supports **MCP Apps** (SEP-1865), `ystack-wizard` merges `brief.json` and `shift.json` read-only into **Project Brief · Domain** and **Shift Planning · Antitrust**. Chat replies stay ≤ 3 plain lines in the owner's native language + 1-line `TLDR:`.

---

## 3. Closed Control Loop & Push-Right Checkpoints

Orthogonal support: **`(kit | fix)`** · Main rail: **`check → sketch (brief/projection) → build → ship`**.

| Stage | Autonomous Work (Push Right) | Human Checkpoint |
| --- | --- | --- |
| **Step 0 · `check`** | Read campus state (`flow.py`, `pool.py`, `marks.jsonl`, `facepalm.py`). Route breaches/regressions to `fix`/`babysit` first. | None |
| **`sketch` (Brief / Projection)** | Run `index` (reusing `1-index.md` if git `HEAD` unchanged) → draft interactive HTML brief/projection with failing `Check:` → run cold review (`run.py look --as projection`). Cap unpromoted loops at `attempt < 3` and `tank < 95 %` (delta required). | **1 click:** President approves the Brief/Projection (`flow.allowed()`), promoting 1 active Goliath via `flow.py name` (extras queued in `pool.py shadow`). |
| **`build`** | Orchestrate isolated single-ticket goldfish worktrees via Method Starters (`brief`/`bigbang`/`bmad`/`gsd`/`egm`); repeat every check at the rung above. | Only owner-only gates: `main`, publish, delete, money, machine. |
| **`ship`** | Prove the Pareto walk on base, send visual proof (`SendUserFile`), log 10 % telemetry marks (`marks.jsonl`), heal top facepalm family before next order, hand off at `95 %` (`NEXT.md`). | **1 grade:** President grades the delivered result (`flow.py grade`). |

---

## 4. Definition of Done (Contract Tests & Restartable Boundary)

- `python3 adk/install.py doctor <PROJECT_DIR>` exits `0`.
- `python3 ~/.gemini/config/plugins/ystack-wizard/server.py --check` exits `0`.
- Antigravity `SessionStart` + `PreInvocation` (`"brief me..."`) fires inside `<PROJECT_DIR>` (`≤ 150 w` in bare and populated-pool `Shadow`) and is a silent no-op outside registered campuses.
- `python3 check.py && python3 replay.py` exits `0` on host (`0` skipped checks).
- **Restartable boundary (95 % tank or completed phase):** persist accepted scope, task status, changed files, verification exit codes, and unresolved approvals in `NEXT.md` before ending.
