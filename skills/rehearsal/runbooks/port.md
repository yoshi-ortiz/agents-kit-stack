# Runbook: port a Stageshow design to native

An approved Stageshow (HTML) still or demo becomes native code, then is compared frame by frame.

1. **The design is approved first.** The Stageshow scene passes its own gate (`film.mjs --gate` ends `rehearsal passed`) and the user has approved its frames. Film the stills you will compare at the native stage size: `node scripts/film.mjs "<url>?capture=<scene>" --still --width <W> --out .flow/references/<scene>.png`.
2. **Tokens.** Read the scene's look (its `--ss-*` values). Map each to the project's tokens in `.flow/tokens.json` (W3C DTCG format); add a token only when none exists. `flow.py tokens` writes the Swift, CSS and Rust constants named in `[tokens]`; use the generated constants in the port. Every run then checks them (`tokens drift:`).
3. **Parts.** Map each kit part to the native component in the stack's `port.md` (for example [stacks/swift/port.md](../stacks/swift/port.md)). The platform's own control wins over a pixel copy of the kit's.
4. **Beats.** Each `Act` beat becomes a journey step: `a.set(...)` → `set`; `a.click(target)` → `press part:<target>`; a `data-target` name → the same `.flowPart` name. Add `reference .flow/references/<scene>.png` after the matching `shot`.
5. **Render and compare:** `flow.py run <journey>`, then `flow.py diff .flow/references/<scene>.png build/flow/<journey>/<frame> --out build/flow/<journey>/port.diff.png`.
6. **Judge the drift.** Fonts and control chrome differ by platform; spacing, hierarchy, crop and color must not. Fix the largest structural difference first; record the final percentage in `.flow/ledger.md`.

| Result | Do |
|---|---|
| Sizes differ (`diff:` says WxH) | Film the reference at the journey's stage size |
| Drift mostly in text | Font rendering; acceptable if the type scale and weights match |
| Drift in layout or spacing | The mapping is wrong; check `port.md` for that part |
