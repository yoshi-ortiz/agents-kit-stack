# Golden Solver — Presidential Workflow Spec

Concluded via `/matt-pocock-loop-me` (2026-12-27) for Antigravity Desktop and Claude Code.
Core specs: [WORKFLOW.md](WORKFLOW.md), [ADK.md](ADK.md), [BABYSITTING.md](BABYSITTING.md), [GLOSSARY.md](GLOSSARY.md).

---

## 1. Trigger (Project Codebase Scope)

- **Activation:** Running `/kit` (which executes `python3 adk/install.py install <PROJECT_DIR>`) inside a project codebase directory.
- **Wiring:**
  1. Registers `<PROJECT_DIR>` in `~/.claude/campuses.json`.
  2. Installs `adk/door.py` hooks in `<PROJECT_DIR>/.claude/settings.local.json` (Claude Code).
  3. Merges a `"ystack"` hook block into `~/.gemini/config/hooks.json` (Antigravity Desktop: `SessionStart`, `PreInvocation`, `PreToolUse`, `PostInvocation`), preserving existing entries (`cmux`, `yoshi-stack`).
- **Scope Guard:** In Antigravity Desktop, `adk/door.py` checks `flow.campus(cwd)` first and exits `0` silently outside registered campuses. Non-campus chats incur zero overhead and zero behavioral change.

---

## 2. Unified Artifact: Brief = Projection

`brief` and `projection` are synonyms — one deliverable, never two separate tracks.

When the President starts cold on a campus or asks for a big picture / status / `"brief me..."`:
1. **Sidecar:** Open/refresh `ystack-wizard` (`Work Plan & Project Brief` pane) for the active campus.
2. **HTML Brief / Projection:** Produce one self-contained interactive HTML brief/projection (`methods.py start onboard` / `brief`), carrying a verified failing `Check:` command when work is proposed, cleared by cold visual review (`run.py look --as projection`).
3. **Chat Reply:** 3 short lines in the President's native language (result/receipt first, what is missing, 1 decision at most if theirs) + 1-line `TLDR:`. Zero internal jargon in chat; code/diffs/agent briefs stay in English.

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

## 4. Definition of Done (Verification)

- `python3 adk/install.py doctor <PROJECT_DIR>` exits `0`.
- Antigravity `SessionStart` + `PreInvocation` (`"brief me..."`) fires inside `<PROJECT_DIR>` (`≤ 150 w` in bare and populated-pool `Shadow`) and is a silent no-op outside registered campuses.
- `python3 check.py && python3 replay.py` exits `0` on host (`0` skipped checks).
