# Evidence

Experiment results that set Flow's behavior and numbers. Each entry: the question, what was run, what was observed, what changed. Machine: Apple silicon, macOS 27.2, Xcode with Swift 6.4. Fixture: `fixtures/swift-min`.

## E1. Can headless frames show controls as a user sees them in the focused window?

- **Run.** A probe surface with a prominent button, a checked checkbox, an on switch and a selected list row, rendered headless and captured live (`screencapture -l` of a key window in an active app), at 420×200 points, 2x.
- **Observed.**
  - The original kit drew controls inactive. The prominent button and the checkbox were gray, not accent blue. Headless differed from live by 3.78% of pixels, mean error 3.87.
  - `.environment(\.controlActiveState, .key)` on the staged view makes buttons and checkboxes draw active. Headless now differs from live by 3.58%, mean error 1.64. The remaining difference is the switch, the window corners and the color-space tag of the two captures.
  - These had no effect and were reverted: a window subclass reporting `isKeyWindow` and `isMainWindow` (0.00% change), replacing `NSApplication.isActive`, and answering AppKit's private active-appearance selectors.
  - Switches stay inactive headless.
- **Changed.** FlowStage sets `controlActiveState` to `.key`. The docs say to judge switch states live.

## E2. Can accessibility variants be forced headless?

- **Run.** The sync journey rendered plain, with the window appearance set to `accessibilityHighContrastAqua` / `accessibilityHighContrastDarkAqua`, and with `.environment(\.dynamicTypeSize, .xxxLarge)`.
- **Observed.** 0.00% of pixels changed for each, light and dark. `accessibilityReduceTransparency` is read-only in SwiftUI's environment, so it cannot be set at all.
- **Changed.** No variant flags in the kit. Increase Contrast, larger text and Reduce Transparency are live checks, run in a sandbox where the setting can change without touching the user's Mac.

## E3. Determinism

- **Run.** The sync journey twice (`flow.py run sync --rerun`), and the probe twice.
- **Observed.** Byte-identical PNGs every time. The journey takes about 1.1 to 1.5 s for 2 frames, with sheet and GIF.

## E4. Gold examples headless

- **Run.** Five gold surfaces, light and dark (`stacks/swift/gold/gold.journey`).
- **Observed.**
  - A `NavigationSplitView` sidebar drew its selection as a black block, and its dark detail pane rendered white.
  - Surfaces smaller than their stage left strips at the edges.
  - A `.borderless` footer button read as disabled.
- **Changed.** The sidebar gold was replaced by a list and detail on the window background. Stages are sized to their surfaces. The panel's footer action uses `.plain`. The limits are listed in `stacks/swift/gold.md`.

## E5. Does the gate catch an off-platform design?

- **Run.** The craft eval's prefs pane: a purple gradient, sparkles, a floating card with a shadow, parenthetical labels, a Save button.
- **Observed.** `rehearsal passed`. No gate line can name these faults.
- **Changed.** None to the gate. Composition faults are judged by eye beside the gold. The `polishes-pane-to-gold` eval checks that the agent does that.

## Not yet run

- Port drift threshold: Stageshow `static-card` ported to SwiftUI.
- Safari, WebKit and Chromium frames of one page.
- iOS Simulator determinism.
- The eval suite, including the blind preference comparison.
