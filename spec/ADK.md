# YSTACK ADK — Conclusive Spec (v2)

**Objective:** Stdlib-only agent software loaded by every session that blocks repeated mistakes before they happen, so a user states an idea in plain language and opens a verified working result in one 5-hour shift—on the lowest paid plan, with zero extra cost and zero bike-shedding.

**Two Bounded Contexts (R10):**
- **Internal (`adk/`, `spec/GLOSSARY.md`):** Domain shorthand (`Goliath`, `giant shadow`, `recital`, `facepalm`, `goldfish`, `elephant`, `tank`, `Pareto walk`).
- **Public (chat replies, `ystack-wizard` side pane, templates):** Plain project-management and productivity terms only (`Active Deliverable`, `Unscoped`, `Top Recurring Issue`, `Open Backlog`, `Usage Quota`, `Quick Files`). Zero internal slang, zero filler, zero overstated impact.

---

## 1. The 5 Umbrellas (One Seam Per Job)

The 13-step shift lifecycle (**Shift Onboarding 1–9 → Working Shift Orchestration 10–11 → Delivery & Residency Contract 12–13**) partitions cleanly across the 5 umbrellas (verbatim: [ONBOARDING.verb.md](ONBOARDING.verb.md); ROI math & 4-column inventory: [WORKFLOW.md](WORKFLOW.md)):

| Umbrella | Scope & Shift Steps | Canonical Owner | Context Tier |
| --- | --- | --- | --- |
| **1. Orchestration** | **Steps 4, 5, 10, 11:** Seat hierarchy (`spec/seats/`: `golden-lab`, `campus-lead`, `goldfish`, `adk-cooker`), **Flow Rail / Suite Runbooks** (`(kit \| fix)` + `check → sketch (projection) → build → ship`, `babysit`, `ora`, `suite/*`), **Method Starters** (`adk/methods.py`: `onboard`, `brief`, `bigbang`, `bmad`, `gsd`, `egm`), `golden solver` elite kanban, **Required status check** + **Heuristic evaluation** (`camera.py`, `run.py look`), **Output style** (`executive-assistant.md` plugin). | `adk/door.py`, `adk/rules.py`, `adk/mail.py`, `adk/run.py`, `adk/flow.py`, `adk/methods.py`, `adk/turn.py`, `adk/camera.py`, `spec/seats/` | **L1** (`SessionStart` ≤ 150w, `AGENTS.md`) + **L2** (disclosed seat specs & flow rail) |
| **2. Recital** | **Steps 1–3, 6, 8, 9:** Persistent cross-session context: goal indexing, QA/perf critique, `giant shadow` grading, first presidential projection memo, pre-shift shadow hunting, `giant grading` loop (repeat from Step 5 until promoted to `Goliath`), open asks/gaps/shadows, deadlines (`due`/`half`/`late`), shift logs, 95% handoff. | `adk/pool.py`, `~/.claude/adk/pool.jsonl`, `rail/shifts.csv`, `~/.claude/adk/roots.json` | **L2** (compact brief at `SessionStart` & 10% marks) |
| **3. Healing** | **Step 13 due diligence:** 10% expense performance eval & facepalm Pareto rank logging (`marks.jsonl`), in-place repair (family + count + coverage, never raw log text), kit cooking & regression proofs. | `adk/facepalm.py`, `adk/score.py`, `adk/door.py` (`audit`), `corrections.jsonl` (private), `replay.py`, `check.py`, `adk/hooks/pre-commit` | **L4** (10% marks & pit stops only) |
| **4. Shift Planning** | **Steps 7, 10, 12, 13:** **Actionable page** (interrupt only for quality ranking or owner levers), **Required properties** (`adk/summon.schema.json`: spend, line of command, tickets, SBAR recommendation), **Idempotent consumer** (`watch`/`quiet`/`stale` suppressing no-news notices), zero tank drain on unconfirmed Goliaths, `campus residency contract`, **Progressive enhancement** (`summon.html` + `AskUserQuestion` base → `ystack-wizard` **MCP App** via **Capability negotiation**). | `adk/summon.py`, `adk/summon.schema.json`, `adk/grades.py`, `~/.gemini/config/plugins/ystack-wizard/`, `adk/door.py` (`briefing`, `look`) | **Peripheral UI** (0 chat tokens per refresh) |
| **5. Wizard** | Host-native navigation (`toggle-aux-pane`, `sidecar://` pills, `conversations`, `agy usage`), zero-context skill pantry, cold-user install, multi-app CLI wrappers. | `adk/install.py`, `adk/tools.py`, `adk/PACK.md`, `ystack-wizard` pane links · Reference-only: `knowledge/`, `vendors(draft)/` | **L3** (on-demand; 0 words added to Start text) |

---

## 1b. Executive Interface Semantics (Standard Engineering Terms)

| Pattern | Meaning in YSTACK | Enforced / Verified By |
| --- | --- | --- |
| **Required properties** | Every owner summon carries spend, line of command, department tickets, and ≥ 1 lever (`item`, `question`, `yes`, `no`, `recommend` — SBAR order). | `adk/summon.schema.json`, `adk/summon.py`, `rules.py:summon` |
| **Actionable page** | Interrupt the owner only when something broke, finished, needs quality ranking, or requires an owner-only lever. | `rules.py:quiet`, `spec/seats/golden-lab.md` |
| **Idempotent consumer** | Repeated idle/wakeup notices without new state produce zero owner messages. | `rules.py:stale`, `door.py` (`UserPromptSubmit` / `PreInvocation`) |
| **Required status check** | Visual deliverables (HTML briefs, 3D stills, `open_wizard` `briefUri`) cannot reach the owner until a cold judge clears their exact hash. | `rules.py:card`, `rules.py:unseen`, `adk/run.py look` |
| **Heuristic evaluation** | Cold visual review evaluates fixed criteria (hierarchy, spacing, contrast, taste, clarity) with builder ≠ judge. | `adk/run.py look`, `adk/camera.py`, `adk/grades.py` |
| **Capability negotiation** | Choose the UI surface from host capability (`MCP Apps` vs. local HTML + buttons), never assumptions. | `adk/summon.py:host()` |
| **Progressive enhancement** | Local `summon.html` + `AskUserQuestion` works everywhere; `ystack-wizard` (**MCP App**, SEP-1865) layers on top where supported. | `adk/summon.py`, `ystack-wizard/` |
| **Output style** | Persona/voice lives in a dedicated style file (`executive-assistant.md` in the plugin), decoupled from enforcement hooks. | Claude Code plugin (`plugin.json`, `executive-assistant.md`) |
| **Contract test** | Tests verify real hook envelopes, schema validity, and live wizard RPC against host contracts. | `replay.py`, `ystack-wizard/server.py --check`, `adk/install.py doctor` |

---

## 2. Hard Invariants (`CONSTRAINTS.md` — Enforced by `check.py` & `replay.py`)

- **Zero external dependencies:** `adk/` uses Python stdlib only. No daemon or database inside `ystack/adk/`; UI/host adapters live in `~/.gemini/config/plugins/`.
- **Budgets:** `SessionStart` ≤ **150 words** (bare & `Shadow`, enforced by `check.py`); `DOCS` root prose ≤ **3,200 words**; `ROOT` allowlist enforced; `gitleaks` 0 secrets.
- **Independence firewall:** No `.py` file in `adk/` names or reads `knowledge/` or `vendors(draft)/`.
- **Honest verification:** `check.py` and `replay.py` report exact checked vs. pruned transcript counts—never silent skips, never `--no-verify`.
- **Quota control (R6):** `autoCompactWindow: 300000` for Opus 5.6 and Sonnet 5.6 in `~/.claude/settings.json`, his yes of 2026-12-27: compacting at 117k is estimated at twice the cost of 270k, since each one writes the cache again; 150000 for the rest, as Haiku costs five times more above 100k; win by 93% tank, write handoff at 95%.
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
python3 adk/install.py doctor [CAMPUS]    # Campus hook & setup contract test
python3 adk/facepalm.py                   # Pareto cost of recurring corrections
python3 adk/score.py shift                # Shift spend by login, campus, and seat
python3 adk/grades.py read [lab|adk]      # Owner's latest scores, vetoes, and orders
python3 ~/.gemini/config/plugins/ystack-wizard/server.py --check  # Wizard contract test
```

---

## 5. Boundaries & Out of Scope

- **Always:** Fix root causes, not symptoms; delete legacy shims/cards in the same wave; keep `adk/` vendor-agnostic; run `check.py && replay.py` before committing.
- **Ask Owner:** `main`, publish, delete, money, machine, loosening a `CONSTRAINTS.md` limit, promoting unconfirmed shadows (`pool.py catalog`), installing external code.
- **Never:** Invented test work, private chats/secrets in git, `--no-verify`, builder judging its own promise, modal feedback forms or per-turn card spam in chat.
- **Out of scope:** In-chat hooks for non-Claude/non-Antigravity CLIs without a real case; parallel tickets on the same goal; copying user-owned skill catalogs.
