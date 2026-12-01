# Stack: swift (macOS)

Headless journeys run inside the app through the FlowStage kit; live checks drive the running app through the Accessibility API. iOS Simulator is a planned target of this stack.

## Wiring (once per app)

1. Copy `boilerplate/FlowStage.swift` and `boilerplate/FlowSurfaces.swift` into the app's sources. Both compile only in debug builds or with `-D FLOW_STAGE`, so they never ship. Projects that copy code under a provenance rule record it first.
2. Call `FlowStage.runIfRequested()` first thing at launch: top of `main.swift`, or the `App`'s `init()`, or the start of `applicationDidFinishLaunching`. Without `FLOW_JOURNEY` it returns at once.
3. In `FlowSurfaces.register()`, add `FlowStage.surface("<name>") { state in AnyView(...) }` per surface, built from fixtures and the journey `state`. Read time from `FlowStage.now`, never `Date()`.
4. Name what journeys touch: `.flowPart("settings.sync", text: "Sync now")`. Give text parts `role: .text` and their shown text, so `expect` and the contrast gate can read them.
5. Export help articles: `FlowStage.help = { … }` returning `FlowHelpArticle`s whose steps carry criterion ids.
6. `.flow/config.toml`: `[journey] command` is the debug binary (`…/MyApp.app/Contents/MacOS/MyApp`).

## How headless works, and its limits

- The stage is a borderless window that is never shown, drawn with `cacheDisplay` at 2x with a forced light or dark appearance. Frames are byte-identical across runs when the surface takes only fixtures and `FlowStage.now`.
- SwiftUI builds no accessibility tree for a window that is never shown, so the headless tree is the window plus its named parts (geometry from `.flowPart` preferences). The full tree, `unlabeled control:` included, comes from a live run.
- `press` delivers a click to the stage window, which AppKit only routes to an ordered window: the window is ordered in for that beat at (-30000, -30000), off every display, and out again. The app's activation policy is `.prohibited`, so it never takes focus or shows in the Dock.
- The stage window is never key. FlowStage sets SwiftUI's `controlActiveState` to `.key`, so buttons and checkboxes draw active, as in the focused window (measured against a live capture: [EVIDENCE.md](../../EVIDENCE.md)). Switches still draw inactive; judge switch states live.
- Increase Contrast, larger text and Reduce Transparency cannot be forced headless (the high-contrast appearances and `dynamicTypeSize` changed no pixel). Check them live, in a sandbox where the setting can be changed without touching the user's Mac.
- Glass, materials and vibrancy have no backdrop off screen: layout is valid, the look is not. Judge them live; never golden them headless.

## Gold examples

[gold.md](gold.md) lists the macOS gold surfaces, their sizes and what each teaches; render them next to your surface.

## Live (detached, sandbox, plain)

The live runner is `scripts/legacy/live-scene.zsh` with `.flow/config.sh` (`FLOW_ADAPTER=swift-macos`, `FLOW_APP`, `FLOW_PROCESS`) and `.flow/scenes/*.scene`. `--detached` presses through the Accessibility API and posts keys to the app's process, so the user's pointer, focus and frontmost app never move. Steps that need the real desktop (`click`, `screen`) are skipped and listed. Status-item popovers often ignore Escape: press the status item again to close one.

## Development tools

| Need | Tool |
|---|---|
| Build | the project's own build (`xcodebuild`, `swift build`, a `build.sh`); `XcodeBuildMCP:build_run_macos` when registered |
| Diagnostics | `xcode:XcodeRefreshCodeIssuesInFile`, `sourcekit-lsp` |
| A quick look at a `#Preview` | `xcode:RenderPreview` (needs the project open in Xcode); a fast look, never a golden |
| Apple API and design docs | `developer.apple.com/design/human-interface-guidelines/<page>.md`, `xcode:DocumentationSearch`, Apple DocC JSON at `developer.apple.com/tutorials/data/documentation/<path>.json` (the HTML pages render with JavaScript) |
| iOS Simulator (planned target) | `xcrun simctl` (boot, launch with `SIMCTL_CHILD_FLOW_*` env, `status_bar override`, `io screenshot`) |

`flow.py doctor` reports which of these are present.
