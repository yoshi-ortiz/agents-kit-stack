# YSTACK ADK — Conclusive Spec (v2)

**Objective:** Stdlib-only agent software loaded by every session that blocks repeated mistakes before they happen, so a user states an idea in plain language and opens a verified working result in one 5-hour shift—on the lowest paid plan, with zero extra cost and zero bike-shedding.

**Two Bounded Contexts (R10):**
- **Internal (`adk/`, `spec/GLOSSARY.md`):** Domain shorthand (`Goliath`, `giant shadow`, `recital`, `facepalm`, `goldfish`, `elephant`, `tank`, `Pareto walk`).
- **Public (chat replies, `ystack-wizard` side pane, templates):** Plain project-management and productivity terms only (`Active Deliverable`, `Unscoped`, `Top Recurring Issue`, `Open Backlog`, `Usage Quota`, `Quick Files`). Zero internal slang, zero filler, zero overstated impact.

---

## 1. The 5 Umbrellas (One Seam Per Job)

| Umbrella | Scope | Canonical Owner | Context Tier |
| --- | --- | --- | --- |
| **1. Orchestration** | Seat hierarchy (`President → golden LAB → campus lead → goldfish`, `ADK cooker`), `flow` vs `rail`, 5 suite runbooks (`brief`, `bigbang`, `bmad`, `gsd`, `egm`), cross-app QA proof (`camera.py`, `receipt`, `Look: finished\|wireframe`), behavioral voice (`MODEL.md`, `BABYSITTING.md`). | `adk/door.py`, `adk/rules.py`, `adk/mail.py`, `adk/run.py`, `adk/flow.py`, `adk/methods.py`, `adk/turn.py`, `adk/camera.py` | **L1** (`SessionStart` ≤ 150w, `AGENTS.md`) + **L2** (seat specs) |
| **2. Recital** | Persistent cross-session context: `giant shadow` vs `Goliath`, open asks/gaps/shadows, deadlines (`due`/`half`/`late`), shift logs, 95% handoff. | `adk/pool.py`, `~/.claude/adk/pool.jsonl`, `rail/shifts.csv`, `~/.claude/adk/roots.json` | **L2** (compact brief at start & 10% marks) |
| **3. Healing** | Facepalm Pareto rankings, 10% mark in-place repair (family + count + coverage, never raw log text), kit cooking & regression proofs. | `adk/facepalm.py`, `adk/score.py`, `corrections.jsonl` (private), `replay.py`, `check.py`, `adk/hooks/pre-commit` | **L4** (10% marks & pit stops only) |
| **4. Shift Planning** | Single live, modeless `aux_pane` inspector updating in place as context changes; targets root causes that finish the active deliverable. | Host plugin `~/.gemini/config/plugins/ystack-wizard/` (`app.html`, `server.py`) | **Peripheral UI** (0 chat tokens per refresh) |
| **5. Wizard** | Host-native navigation (`toggle-aux-pane`, `sidecar://` pills, `conversations`, `agy usage`), zero-context skill pantry, cold-user install, multi-app CLI wrappers. | `adk/install.py`, `adk/tools.py`, `adk/PACK.md`, `ystack-wizard` pane links · Reference-only: `knowledge/`, `vendors(draft)/` | **L3** (on-demand; 0 words added to Start text) |

---

## 2. Hard Invariants (`CONSTRAINTS.md` — Enforced by `check.py` & `replay.py`)

- **Zero external dependencies:** `adk/` uses Python stdlib only. No daemon or database inside `ystack/adk/`; UI/host adapters live in `~/.gemini/config/plugins/`.
- **Budgets:** `SessionStart` ≤ **150 words**; `DOCS` root prose ≤ **3,200 words** (currently ~2,919 after `GLOSSARY.md` trim); `ROOT` allowlist enforced; `gitleaks` 0 secrets.
- **Independence firewall:** No `.py` file in `adk/` names or reads `knowledge/` or `vendors(draft)/`.
- **Honest verification:** `check.py` and `replay.py` report exact checked vs. pruned transcript counts—never silent skips, never `--no-verify`.
- **Quota control (R6):** `autoCompactWindow: 150000` in `~/.claude/settings.json` (eliminates >150k token calls that drove 77% of spend); win by 93% tank, write handoff at 95%.
- **Real cases only:** Every change to `adk/` pairs with a real turn/regression test; a rule without a case is refused.

---

## 3. Promises & Requirement Priority

- **5 Promises (`python3 replay.py promises`):** `trust` (trusted buttons & main guard), `deadline` (immutable late rows & openable delivery), `waste` (facepalm Pareto healing), `tools` (zero-context skill pantry), `methods` (`brief`/`bigbang`/`bmad`/`gsd`/`egm` plug-and-play). Build order: `trust → waste → deadline → tools → methods`.
- **Requirement order (R1–R13 in `spec/ADK.md`):** **R6** (quota lasts the shift) → **R1** (cold user installs, states idea, opens result) → **R10** (plain native reply, zero internal jargon) → **R11** (cross-app visual/quality bar, zero slop) → **R5** (ranked skills, `frontend-design` banned) → **R2** (nested EGM orchestration) → R3, R4, R7, R8, R9, R12, R13.

---

## 4. Verification Commands

```bash
python3 check.py && python3 replay.py     # Full repo + constraints + regression verdict
python3 replay.py promises                # 5 promises in clean temp home
python3 replay.py complete                # All ADK primitives
python3 adk/install.py doctor             # Campus hook & setup check
python3 adk/facepalm.py                   # Pareto cost of recurring corrections
python3 adk/score.py [PROJECT] [DAYS]     # Messages & USD per accepted win
```

---

## 5. Boundaries & Out of Scope

- **Always:** Fix root causes, not symptoms; delete legacy shims/cards in the same wave; keep `adk/` vendor-agnostic; run `check.py && replay.py` before committing.
- **Ask Owner:** `main`, publish, delete, money, machine, loosening a `CONSTRAINTS.md` limit, promoting unconfirmed shadows (`pool.py catalog`), installing external code.
- **Never:** Invented test work, private chats/secrets in git, `--no-verify`, builder judging its own promise, modal feedback forms or per-turn card spam in chat.
- **Out of scope:** In-chat hooks for non-Claude/non-Antigravity CLIs without a real case; parallel tickets on the same goal; copying user-owned skill catalogs.
