# Port map: Stageshow kit to SwiftUI and AppKit

For [runbooks/port.md](../../runbooks/port.md). The left column is the Stageshow kit part (stageshow `references/kit.md`); the right is what to build on macOS. Prefer the system control to a copy of the kit's drawing.

| Stageshow | SwiftUI | AppKit |
|---|---|---|
| `Window` with chrome | the app's real window or a `Form` in a settings scene; never draw traffic lights | `NSWindow` |
| `Row` (list row) | `List` row or `LabeledContent` | `NSTableView` row |
| `Button` | `Button` with `.buttonStyle(.bordered/.borderedProminent)` and `.controlSize` | `NSButton` |
| `Toggle` | `Toggle` (`.switch` or default checkbox, per platform convention) | `NSSwitch`, `NSButton` checkbox |
| `Segmented` | `Picker` with `.pickerStyle(.segmented)` | `NSSegmentedControl` |
| `Field` | `TextField`, `SecureField` | `NSTextField` |
| `Menu`, `Popover` | `Menu`, `.popover` | `NSMenu`, `NSPopover` |
| `Tabs` | `TabView`, toolbar segmented | `NSTabView` |
| `Badge`, `Chip` | `Text` with `.background(.quaternary, in: .capsule)` | custom view |
| `Avatar` | `Image` clipped to `Circle()` | `NSImageView` with layer corner radius |
| `Toast` | a transient overlay; prefer system notifications for real alerts | `NSPanel` |
| `Icon` (lucide) | the closest SF Symbol, same weight as the text | `NSImage(systemSymbolName:)` |
| `Roll`, `Count` | `.contentTransition(.numericText())` | animated `NSTextField` value |
| `Collapse`, `Expand` | `DisclosureGroup`, `.transition(.opacity.combined(with: .move(edge: .top)))` | `NSStackView` hidden toggling |
| `Fly` | `matchedGeometryEffect` | `NSAnimationContext` frame animation |
| `Swap` | `.contentTransition(.opacity)` or `.id` + transition | `NSView` replacement in a group |

| Stageshow look token | Native |
|---|---|
| `--ss-accent` | the app's accent color (`AccentColor` asset) |
| `--ss-text`, `--ss-text-2` | `.primary`, `.secondary` |
| `--ss-surface`, `--ss-bg` | `windowBackgroundColor`, `controlBackgroundColor` |
| radii 6/8/10/12 | `RoundedRectangle(cornerRadius:)` with the same values; system controls keep their own |
| type 11 to 15 px | system text styles at the same point sizes |

Stageshow `Act` beats map to journey steps: `a.set` → `set`, `a.click(target)` → `press part:<target>`, `a.wait` → `hold`, `a.mark` → `mark`.
