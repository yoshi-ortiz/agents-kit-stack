# Gold examples: swift (macOS)

The bar a new macOS surface is held beside. Each is a small SwiftUI view in [gold/Gold.swift](gold/Gold.swift) built only from system components and fixture text, rendered headless at the size it ships. Render the closest one at your surface's size, put your frame beside it, and ask which one a designer would ship.

## Render them

```
cp <skill>/stacks/swift/gold/Gold.swift Sources/     # once, next to FlowStage.swift
# in FlowSurfaces.register(): GoldSurfaces.register()
cp <skill>/stacks/swift/gold/gold.journey .flow/journeys/
flow.py run gold && flow.py run gold --appearance dark
```

## Gold table

| Need | Gold | Size | What to learn |
|---|---|---|---|
| A settings pane | `gold.settings` | 520×272 | A grouped `Form`, one control per row, short labels, a footer only where a setting needs one sentence. Settings apply on change: no Save button. |
| A list and its detail | `gold.list` | 640×300 | One selected row; a headline and one secondary line per row; the detail repeats the selection's title and adds nothing decorative. |
| An empty state | `gold.empty` | 520×320 | `ContentUnavailableView`: a symbol, one sentence of cause, one action. No illustration, no exclamation. |
| A menu bar panel | `gold.panel` | 320×172 | Compact 30 pt rows at 320 pt wide; status as a word, not a color; one footer action in the label color. |
| A destructive confirmation | `gold.confirm` | 360×196 | The consequence in one sentence; Cancel is the default; the destructive button is named by its verb. |

## What the golds taught (headless limits)

- **Switches draw inactive headless.** Buttons and checkboxes draw active (the kit sets `controlActiveState` to `.key`), but a SwiftUI switch keeps its gray track, so in light mode an on switch can read as off. Judge switch states live.
- **Sidebar materials render wrong.** A `NavigationSplitView` sidebar drew its selection as a black block and its dark detail pane as white. Materials have nothing behind them off screen. Golds use the window background; judge sidebars live.
- **Fill the stage.** A surface smaller than its stage leaves strips at the edges. Size the stage to the surface, or let the surface fill it with its background.

## Native faults, in the words of a review

| Fault | What it looks like on a Mac | Fix |
|---|---|---|
| Too much | Parenthetical explanations on every label; a subtitle under the title that says nothing | One short label; a footer only where the setting needs it |
| Wireframe | A window with two controls and a void below | Size the window to its content; group into sections |
| Boxed | Settings in a floating card with a shadow, on a gradient | The system `Form` on the window background |
| Flat | Every control the same weight, no sections | Sections by task; one primary action, or none in settings |
| Foreign | Purple gradients, sparkles, 24 pt corner radii, a Save button in settings | System colors, SF Symbols that name a thing, system radii, apply on change |
