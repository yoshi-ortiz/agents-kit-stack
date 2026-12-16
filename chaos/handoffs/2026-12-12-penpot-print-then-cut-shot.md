# Shot brief: Penpot print then cut, one product

Sharpened 2026-12-12 from the owner's request: unslop focus, a fresh agent that does not lose the goal, and a clear product. Its home is the campus (`frimware/loklik-icraft`), not this repo. The cold shot is only `shot ROADMAP.md`; this file is the context that shot reads.

## The product (one, not two)

The print-and-cut software is detached: it runs without Penpot and does not depend on one page file format (owner, 2026-12-11 and 2026-12-12).

1. **Core:** one job. An adapter turns a sheet into `print.pdf` and `cut-job.json`, with one operation and depth per path. The print, scan and cut steps read only the job.
2. **Inputs:** an SVG, a PDF, and a Penpot board snapshot. Each is an adapter that builds the same job.
3. **Surfaces:** the PWA and the command line, which work with no Penpot. The Penpot plugin panel (`apps/penpot-design`) loads the same PWA and sends a board snapshot. Penpot is used as a web app.

Build no second app, page or job path. The campus roadmap is `ROADMAP.md`; this brief points to it and does not repeat it.

## Done means

A cut sticker in the owner's hand. The deciding evidence is a 600 dpi flatbed scan of the finished sheet compared with the job's vectors: the kiss and die contours, both depths, the paper's pose on the mat, and the placement error in millimetres, written to a receipt. A green suite, typecheck, build or a completed bridge job does not decide it. The owner attests and decides but cannot measure precisely, so the scan is the measurement and no one attests a nominal corner.

## What a top professional would do that this brief did not ask for before

- Write the acceptance trial first: one golden sheet, one tolerance, one receipt format, before any code.
- Inventory what exists and diff the entry points (plugin, PWA, mini app) so a duplicate cannot appear again.
- Put the never-again at the tool: a check that fails when a brief's finish line disagrees with the campus product rule.

## Rawest material, not digested summaries

- `~/.printcut/jobs/ac754378bf3e/cut-job.json` and the bridge log of the failed cut.
- A real SVG sheet and the real board snapshot the plugin exports (`cutter-plugin.ts:188`), not fixtures.
- Camera frames of the sheet on the mat, and the camera code in commit `f7f6b73` with the `perspective-proof-paper-mandala-parametric` evidence.
- The raw Codex transcripts: `01a26790-001d` (Chief of Staff Architect) and `01a24437-13c1` (readiness audit) under `~/.codex/`. Read them whole; do not trust handoff summaries.

## Methods and tools

- Paper pose from printed registration marks read by the camera (homography), compared in the prototype with page-edge detection and a fiducial template. Reuse `mat_to_cutter` and the proven grid transform unchanged; add the pose step before it.
- Round-trip property tests on every transform; a dispatch check that reads the sent paths and finds each shape's depth.
- The Penpot plugin API docs (fetch current ones; do not recall them) for the panel and the snapshot message.
- Real Chrome over CDP for the PWA and the plugin panel; screenshots in the receipt.
- Owner starts all motion; nothing moves without the owner at a terminal.

## Experiments the agent settles and recommends from

Prototype each, run it on at least three physical sheets or recorded frames, and recommend the one with the lowest measured placement error:
1. Paper pose by printed registration marks, by edge detection, or by fiducials.
2. Hosting the panel as a PWA route loaded in the plugin iframe, or as a separate bundle on a shared engine.
3. Where the depth mapping lives (per-shape color map in the plugin, or in the job).

## Left to the owner (no experiment settles these)

- The acceptable placement error in millimetres.
- The Print + Cut button wording and the gate order.
- The default depths for kiss and die.

## Behavior rules for this agent

- Name which of the three product parts (layout, print, cut) each step moves, in one line, before it starts.
- Lead with the result; quote the campus rule when a step might leave the path.
- Goldfish nest under the Architect and never run detached. A detached helper is a breach, logged and fixed at the tool.
- Stop and ask the Manager's one question only for an owner-reserved act.
