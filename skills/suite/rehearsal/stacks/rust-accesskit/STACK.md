# Stack: rust-accesskit (planned)

For any Rust app that can render a frame off screen and expose an AccessKit tree. The first target is piano's `nuon` UI on wgpu; egui and iced apps qualify when they render to a texture and enable AccessKit.

Not built yet. The plan, so a project can prepare:

- **Runner:** a `flow` module in the app, behind a cargo feature, triggered by `FLOW_JOURNEY` and `FLOW_OUT` like the Swift kit. It reuses the app's headless render path (piano: the `NEOTHESIA_SCREENSHOT` path that renders to a texture and writes an image without showing a window).
- **Frames:** PNG, 8-bit RGBA, at a fixed scale, with `beats.json` and `NN-<shot>.tree.json` as in [references/tree.md](../../references/tree.md).
- **Tree:** the AccessKit tree, written directly; part names are node ids or a `flow_part` property.
- **Unit invariants** (piano's kittest `Harness` and `assert_ui_invariants`) stay as tests; the gate reports the same faults on frames.
- **Freeze:** fixed window size and scale factor, a fixed clock, no settings file writes during a journey (piano already guards `settings.ron`).

Until then, drive a Rust app live with the agent-desktop stack, or keep its existing capture scripts ([runbooks/migrate.md](../../runbooks/migrate.md)).
