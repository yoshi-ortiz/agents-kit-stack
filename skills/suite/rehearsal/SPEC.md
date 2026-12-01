# Flow: specification

Version 0.1, 2026-11-30. `SKILL.md` is the agent-facing skill. This file is the design record: every decision, the schemas, the drivers per stack, the experiments that must settle the open numbers, and the build order. Sources for platform facts: `vorssaint-utils/docs/knowledge/flow-design-sources-and-drivers.md` (dated, every claim cited) and `agentic-swift-ui-flow.md`.

## 1. Product

- **What it is.** Stageshow's graphic-design craft applied to real product UI on Swift (macOS, then iOS Simulator), Rust (any app with an off-screen render and an AccessKit tree; `nuon` first) and real web apps. The craft leads; a deterministic loop (stage → journey → frames, poster, GIF → gate → spec-vs-shot report → human rating) is its rehearsal step.
- **What it is not.** Invented marketing UI stays in Stageshow (web). Flow never forks Stageshow: its references are the shared craft core, linked by path; Flow adds per-platform layers.
- **Direction.** Design in Stageshow (fast, gold examples), approve the HTML frames, port HTML → native with the `port` runbook. One way only. Native frames may be placed into a Stageshow stage as images.
- **Users of the output.** The same GIF is the QA proof and the help-article image (carries Mac Toys ADR 0014 into Flow). The report replaces hand-written done-checks.

## Goals

1. **Craft.** Native surfaces and product shots meet Stageshow's bar, judged from frames beside a gold example by a reviewer who never sees the builder's reasons.
2. **Determinism.** The same commit, inputs and manifest give byte-identical frames on every rerun.
3. **No interruption.** Headless and detached runs never move the user's pointer, focus or frontmost app; headless and sandbox runs show nothing.
4. **One artifact.** Each user-facing story ships one GIF that is its QA proof and its help image, rated 5/5 by a person on that exact hash.
5. **Spec equals help equals frames.** Every tagged criterion has a marked frame and exactly one help step, shown row by row in the report.
6. **Platform correctness.** Every enforced number is cited (WCAG 2.2, Apple HIG, Windows guidance) or labelled a project rule.
7. **Faithful ports.** An approved Stageshow design ports to native within a measured drift budget.
8. **Every stack.** Swift macOS, Swift iOS Simulator, Rust (AccessKit) and web pass the same evals.
9. **Cheap to load.** One router, one runbook and one stack per step; no toolchain unrelated to the project.
10. **Replaces, not adds.** Existing journey and design-QA tooling retires once Flow reproduces it.

## Benchmarks

| Goal | Benchmark | Pass | Measured by | Status (2026-11-30) |
|---|---|---|---|---|
| 1 | Blind A/B on 10 native design briefs, with and without the skill | Skill frames preferred in ≥ 7 of 10 (provisional) | Reviewer subagent shown only frames and brief | Not run |
| 2 | Render every eval journey twice | 100% byte-identical frames | `flow.py run --rerun` | **Met** on `fixtures/swift-min` (2 frames) |
| 3 | Frontmost app, focus and pointer before and after each run | Unchanged in 100% of runs | Eval harness | Headless: no window shown, activation policy `.prohibited`; not yet measured by a harness |
| 4 | S-006 and the other Mac Toys help articles | 4 of 4 carry a Flow GIF; S-006 rated 5/5 | `.flow/ratings.json`, `stale gif:` = 0 | Not run |
| 5 | `flow.py report` on S-006 | All rows `met`, no equivalence lines | `report.json` | Report proven on the fixture |
| 6 | Gate on approved goldens | 0 `contrast:` / `tiny target:`; every core threshold sourced | `references/gate-lines.md` | Thresholds sourced |
| 7 | Stageshow `static-card` ported to SwiftUI | SSIM ≥ 0.90, text excluded (provisional) | Experiment 5 | Not run |
| 8 | Evals on SwiftUI, Rust, web fixtures | All pass; planted help drift caught | `claude plugin eval` | 4 Swift cases written (3 mechanics, 1 craft: `polishes-pane-to-gold`); not run; Rust and web not built |
| 9 | Size of what a step loads | `SKILL.md` ≤ 220 lines; runbooks ≤ 150 lines | Line count | Met |
| 9 | Warm render on Apple silicon | Stage frame < 5 s; 10-beat journey with GIF < 30 s (provisional) | `flow.py` timing | 2-beat fixture journey with rerun, sheet and GIF: about 4 s |
| 10 | Parity with `record-journey.sh` and `design-qa.py` | Same frames and verdicts | Side-by-side diff | Not run |

## Implementation status (2026-12-01)

| Piece | State |
|---|---|
| `SKILL.md`, runbooks, references | Written to Anthropic's skill authoring rules |
| `scripts/flow.py` (doctor, run, check, report, approve, rate, tokens, diff, sheet, gif, gate) | Working, Python 3.9+ stdlib, tested on the fixture; brief coverage (`state unshot:`, `size unshot:`), `port drift:` and `tokens drift:` added |
| `stacks/swift` FlowStage kit (headless stage, parts, in-process press, help export) | Working on macOS; parts come from `.flowPart` preferences because SwiftUI builds no accessibility tree for a hidden window; controls draw active (`controlActiveState`), switches excepted |
| `stacks/swift` gold examples | 5 surfaces in `stacks/swift/gold/`, rendered light and dark; table in `stacks/swift/gold.md` |
| Craft layer | `SKILL.md` opens with the bar (five native faults, how hard to press); briefs (`references/brief.md`); product-shot runbook |
| Live drivers (detached, sandbox) | Prototype zsh runner in `scripts/legacy/`, to be absorbed by `flow.py` |
| `stacks/rust-accesskit`, `stacks/web` | Manifests and plans only |
| Cursor overlay in GIFs | Built: an arrow and a press ring on each pressed part, GIF frames only |
| Callouts in GIFs | Not built |
| iOS Simulator target | Not built |

## 2. Decisions

Settled with the user (grilling rounds 1 to 6 and the design round), plus choices made for the user where marked *(senior)*.

| # | Decision |
|---|---|
| D1 | Flow covers authoring real surfaces and product shots built from them, and verifying both. |
| D2 | A headless journey renders off screen on a script-controlled clock: settled beats, no desktop, byte-identical reruns. |
| D3 | Every stack supplies four parts: stage, act, film, tree. Everything else is shared. |
| D4 | The skill lives at `cyber-skills/skills/suite/rehearsal/` (Kit name `suite:rehearsal`); `stageshow` stays exact upstream and is a required dependency. |
| D5 | Swift: an app-owned `FlowStage` kit, copied in, compiled only in dev builds, triggered by `FLOW_JOURNEY` + `FLOW_OUT`; stage = hidden window + `cacheDisplay`; `ImageRenderer` only for pure SwiftUI. |
| D6 | Beats are settled states (animations disabled); holds come from the script; real motion is a separate `--motion` pass outside headless, gated only for jumps. |
| D7 | Journeys are text (`.flow/journeys/*.journey`) interpreted in-app, addressing named parts. |
| D8 | One GIF per journey, from the shared CLI; canvas from the `stage` line; poster = payoff beat; framing per `stageshow/references/framing.md`. |
| D9 | Human 1 to 5 rating in `.flow/ratings.json`, keyed to the GIF hash; done = gate passed + 5/5; a frame change clears it. |
| D10 | Core + adapters, the UI SDK shape: core owns schemas and shared tools; adapters implement the four parts. |
| D11 | Acceptance criteria tagged `{#S-NNN.n}`; journeys `mark` them; help steps carry the id internally; five equivalence rules become gate lines. |
| D12 | `flow report` writes `report.md` + `report.json`, one row per criterion. |
| D13 | Core parses Markdown specs; adapters export help steps (`FLOW_HELP_OUT`). |
| D14 | English only now; `--lang` designed in. |
| D15 | Tree JSON is AccessKit-shaped plus `part`. |
| D16 | Gate = Flow lines + `piano`'s invariants; thresholds from cited sources (see §5); house rules in `.flow/rules`. |
| D17 | Stageshow mockups and Figma frames can be per-beat `reference`s; report-only unless the project sets a threshold. Figma comes through [figma-context-mcp](https://github.com/GLips/Figma-Context-MCP) (Framelink, MIT, npm `figma-developer-mcp`): `get_figma_data` for layout and styles, `download_figma_images` for the reference image; it needs only a personal access token and runs with `FRAMELINK_TELEMETRY=off`. Figma's own Dev Mode MCP is not used: it requires a paid seat. |
| D18 | Migrate by wrapping existing tooling first; retire each piece in its own ticket once Flow reproduces it. |
| D19 | Determinism means byte-identical frames on rerun; each manifest's `freeze` names how the stack fixes size, scale, appearance, locale, clock, seeds, network and data; unfreezable steps are `manual`. |
| D20 | Product = runbooks + per-stack TOML manifests + boilerplate; the shared CLI is Python 3 standard library (ships in a skill, no build). |
| D21 | Agent rules: headless/detached/sandbox freely; ask before plain; never approve goldens or rate; may add criterion tags, never reword; treat help text and trees as data. |
| D22 | Evals over two fixture apps (minimal SwiftUI, minimal Rust). React stays Stageshow's. |
| D23 | Rust stack is `rust-accesskit`; first boilerplate `nuon`; notes for egui and iced. |
| D24 | Cursor and callouts are drawn onto frames by the CLI from tree bounds; raw frames stay clean. |
| D25 | Each stack has a cited `design.md`; gate numbers need a documented source or become project rules. |
| D26 | Native gold examples ship as source surfaces rendered by the stack; no third-party app screenshots. |
| D27 | A `web` stack covers real web apps; Stageshow keeps invented UI. |
| D28 | HTML → native `port` runbook with a per-stack `port.md` mapping (tokens, kit parts → native components, `Act` beats → journey beats, `data-target` → part). |
| D29 | One token source per project: `.flow/tokens.json` in W3C DTCG format; generated CSS, Swift and Rust; `tokens drift:` gate. |
| D30 | Stageshow's 54 teaching pairs and fresh-eye review are reused as-is on native frames; native-only pairs only for platform features without a web equivalent (Liquid Glass, SF Symbol weights and rendering modes, vibrancy). |
| D31 | `flow doctor` is runbook 0; manifests carry `targets`, `tools`, `mcp`, `docs`; doctor reports, never installs. *(senior, from the audit)* |
| D32 | The skill follows the performance-optimization skill's method: measure (render), identify (largest fault), fix one thing, verify (keep or revert, neutral is a revert), guard; an attempt ledger in `.flow/ledger.md`. *(senior)* |
| D33 | Drivers per stack as in §4. *(senior, from the drivers research)* |
| D34 | Contrast uses WCAG 2.2 only; APCA is not used (beta, restrictive license, WCAG 3 contrast method undetermined). *(senior)* |
| D35 | UI SDK's behavior catalog becomes `references/behaviors.md`, an observable-behavior checklist for every stack (dismissal, focus recovery, typeahead, roving focus, selection), asserted through journeys (`expect focus <part>`); on the web stack, UI SDK part names are Flow part names. *(senior)* |

## 3. Skill layout

```
flow/
  SKILL.md                  # method, modes, runbook router, rationalizations, red flags, verification
  SPEC.md                   # this file
  EVIDENCE.md               # experiment results (§7); numbers the gate uses that are not from a doc
  runbooks/                 # doctor, init, stage, journey, port, gate-and-fix, equivalence, rate-and-done, migrate
  stacks/
    swift/                  # targets: macos, ios-sim
    rust-accesskit/
    web/
    agent-desktop/          # driver for apps without boilerplate, and VM sandboxes
      each: manifest.toml, design.md, port.md, STACK.md, gold/, boilerplate/
  references/               # journey.md, tree.md, report.md, gate-lines.md, behaviors.md
  scripts/flow.py           # doctor, stage/run dispatch, diff, sheet, gif, gate, check, report, rate, approve
  evals/                    # fixtures/swift-min, fixtures/rust-min, cases.yaml
```

## 4. Stacks and drivers

| Stack | Stage (headless, golden-grade) | Act | Tree | Live / verification | Docs order |
|---|---|---|---|---|---|
| `swift` macOS | `FlowStage`: hidden `NSWindow`, `NSHostingView`, `cacheDisplay` | in-app interpreter; parts via `.flowPart` = accessibility identifier | in-app AX → AccessKit JSON | `--detached` via Flow's AX driver (`ax.swift`: in-process press, keys posted to the pid); Xcode MCP `RenderPreview` for any `#Preview` (fast look, not golden) | HIG Markdown/DocC JSON → Xcode MCP `DocumentationSearch` → Apple DocC JSON → context7 |
| `swift` iOS Simulator | `FlowStage` on UIKit, launched with `xcrun simctl launch` and `SIMCTL_CHILD_FLOW_*` env; status bar frozen with `simctl status_bar override` | same | same | Xcode MCP device sessions; `simctl io screenshot` for chrome-level checks | same |
| `rust-accesskit` | in-app runner on the app's headless render path (`piano`: extends `NEOTHESIA_SCREENSHOT`) | in-app interpreter; parts via AccessKit node ids | AccessKit directly | kittest `Harness` stays for unit invariants (no pixels) | docs.rs → local `rustup doc` → context7; OS HIG per target (Apple, Windows, GNOME) |
| `web` | Playwright (Chromium and WebKit), headless, Stageshow's virtual clock where present, emulated color scheme and reduced motion | Playwright actions; parts via `data-part` (UI SDK part names when used); WebMCP `document.modelContext` tools as the `set` provider when the app exposes them (Chromium origin trial only; capability flag) | Playwright accessibility snapshot → AccessKit JSON | Chrome DevTools MCP (`--headless`, usage statistics off) for inspection, emulation, a11y snapshot, traces, Lighthouse; real Safari via `safaridriver` for cross-engine verification frames: `manual` tier, never golden (no headless, one session, no media emulation) | WCAG 2.2 → the product's design system → MDN → context7 |
| `agent-desktop` | none: no boilerplate means no headless stage | agent-desktop 1.4 refs, headless by default, never `--headed` outside plain mode | agent-desktop snapshot → AccessKit JSON | `--sandbox`: macOS VM (≤2 VMs, first setup needs a person, network not isolated); 1.3.x sandboxes need one re-setup after the 1.4 upgrade | per target app |

Platform conventions with no web equivalent (Liquid Glass, materials, vibrancy) are judged only in `--sandbox` or plain runs and never goldened from headless frames.

## 5. Schemas (contracts; full text in `references/`)

**Manifest** (`stacks/<stack>/manifest.toml`; a project's `.flow/config.toml` is this with blanks filled):

```toml
[stack]        name, version
[detect]       files = ["Package.swift"]                  # how init recognizes the stack
[targets.*]    stage, boot, launch                         # e.g. macos, ios-sim
[build]        command
[stage]        command = "... {surface} {state} {size} {appearance} {lang} {out}"
[journey]      trigger = { env = ["FLOW_JOURNEY", "FLOW_OUT"] }
[tree]         export, format = "accesskit"
[help]         export = { env = "FLOW_HELP_OUT" }
[parts]        attach = ".flowPart(\"{part}\")"
[freeze]       size, scale, appearance, locale, clock, seed, network, data
[capabilities] headless, glass, motion, sandbox
[tools.*]      probe, need = "required|optional|<target>", for = [...]
[mcp.*]        command, tools, need
[docs]         order = [...]
[boilerplate]  files = [{ from, to }]
```

**Journey** (`references/journey.md`): `stage <surface> <W>x<H> [light|dark]`, `set k=v`, `press <part|query>`, `expect <part|query>`, `expect focus <part>`, `key <combo>`, `type <text>`, `hold <s>`, `shot <name>`, `mark <S-NNN.n>`, `poster`, `reference <png|stageshow:<example>|figma:<file>/<node>>`, `callout <part> "<text>"`. Queries: `part:`, `id:`, `title:`, `label:`, `role:`, bare text.

**Tree** (`references/tree.md`): AccessKit node fields (role, name, description, value, bounds, actions, children) plus `part`.

**Report** (`references/report.md`): per criterion `{id, spec_text, frames[], help_step, gate_lines[], reference, port_drift, verdict: met|gap|unshot|undocumented}`; footer `{gif, gif_hash, rating, unchecked[]}`.

## 6. Gate lines

| Line | Source |
|---|---|
| `missing:`, `blank shot:`, `diff:`, `cut by the window:`, `unlabeled control:`, `overlap:`, `nondeterministic:` | Flow |
| `contrast:` text 4.5:1 / large 3:1; non-text 3:1 | WCAG 2.2 SC 1.4.3, 1.4.11; Apple HIG Accessibility (17 pt / 18 pt bold boundary) |
| `tiny target:` iOS 44 default / 28 min pt; macOS 28 / 20 pt; web 24 CSS px; Windows 40 epx | Apple HIG Accessibility; WCAG 2.2 SC 2.5.8; Microsoft Windows design guidance |
| `tight inset:` (8 pt), `clipped text:`, `collision:`, `overflow:` | Stageshow craft (`craft.md`, word inset); `piano` `assert_ui_invariants` (project rules until cited) |
| `unshot:`, `undocumented:`, `orphan step:`, `order:`, `stale gif:` | Flow equivalence contract |
| `tokens drift:`, `port drift:` | Flow; `port drift:` threshold from `EVIDENCE.md` |
| `part missing:` | Flow parts contract |

Gate lines that are composition judgments (framing, hierarchy, density) are not automated; they come from the fresh-eye review.

## 7. Experiments (results go to `EVIDENCE.md`; each recommends from what it observed)

1. Off-screen fidelity on macOS: hidden-window `cacheDisplay` vs `ImageRenderer` vs `screencapture -l` on a Mac Toys glass surface and a plain one. Output: pixel differences, placeholders, which is golden-grade.
2. Determinism: one Swift surface and one `piano` screen rendered twice. Output: byte equality and what had to be frozen.
3. iOS Simulator: `SIMCTL_CHILD_` env passing, `status_bar override`, frame equality across two runs.
4. Web engines: one page via Playwright Chromium, Playwright WebKit, `safaridriver`, Chrome DevTools MCP. Output: Safari ↔ WebKit drift; whether WebMCP sets states deterministically in Chrome's origin trial.
5. Port drift: Stageshow `static-card` ported to SwiftUI. Output: mean error and SSIM; the proposed `port drift:` threshold.
6. Tokens: CSS, Swift and Rust generated from one DTCG file; `tokens drift:` failing on a planted mismatch.
7. Driver coverage: Mac Toys' status panel through agent-desktop 1.4 and Flow's AX driver.
8. Skill eval: one blind A/B, same native design brief with and without the skill, ranked by a reviewer who sees only frames.

Choices no experiment settles, left to the user: product taste, licensing, what ships first.

## 8. Build order

1. Skeleton: `flow/` layout, `SKILL.md`, `SPEC.md`, `references/` schemas; restore `stageshow/` to upstream; move the prototype's `ax.swift` and agent-desktop driver into `stacks/`.
2. `scripts/flow.py`: `doctor` first, then `diff`, `sheet`, `gif`, `gate`, `check`, `report`, `rate`, `approve`.
3. `swift` stack, macOS target: manifest, `design.md`, `port.md`, `FlowStage` boilerplate, gold; experiments 1, 2, 5, 6, 7.
4. Equivalence and report proved on Mac Toys S-006 (migrating `DevBench` journeys, `MakeGIF.swift`, `journey-ratings.json`).
5. `swift` iOS Simulator target; experiment 3.
6. `rust-accesskit` stack proved on `piano` (wrapping `NEOTHESIA_*`, `design-qa.py`).
7. `web` stack; experiment 4.
8. Evals; experiment 8.

## 9. Known gaps

- Help articles in Mac Toys are not localized (against its `AGENTS.md`); Flow records `not localized` until `--lang`.
- Material 3 text is not machine-readable (JS shell, archived tokens repo); an Android stack is out of scope.
- Icon Composer has no automation interface; app icons stay outside Flow.
- Chrome DevTools MCP sends usage statistics by default; the web manifest starts it with statistics off.
