# Apple platform design rules

Distilled from Apple's Human Interface Guidelines (HIG) and WCAG 2.2; each rule links its source. Where a Stageshow number and an Apple number disagree, Apple's wins on Apple platforms. Fetch the full page when a rule here is not enough: `https://developer.apple.com/design/human-interface-guidelines/<page>.md`.

## Contents

- Sizes and targets
- Contrast and color
- Type
- Materials and Liquid Glass
- Symbols
- Layout

## Sizes and targets

| Platform | Default control size | Minimum | Source |
|---|---|---|---|
| macOS | 28×28 pt | 20×20 pt | [HIG, Accessibility](https://developer.apple.com/design/human-interface-guidelines/accessibility) |
| iOS, iPadOS | 44×44 pt | 28×28 pt | same |

Use the system control sizes (`.controlSize`) rather than custom frames; a custom control needs a hit area at least the minimum.

## Contrast and color

- Text contrast at least 4.5:1; 3:1 for text 18 pt and up or bold ([HIG, Accessibility](https://developer.apple.com/design/human-interface-guidelines/accessibility); [WCAG 2.2](https://www.w3.org/TR/WCAG22/) SC 1.4.3).
- Use semantic system colors (`labelColor`, `secondaryLabelColor`, `.primary`, `.secondary`, accent) so light, dark and Increase Contrast adapt. Note `.secondary` text on a window background measures under 4.5:1: use it for text that is genuinely secondary and large enough, and expect a `contrast:` line otherwise ([HIG, Color](https://developer.apple.com/design/human-interface-guidelines/color)).
- Never carry meaning with color alone ([HIG, Accessibility](https://developer.apple.com/design/human-interface-guidelines/accessibility)).

## Type

- Use the system text styles (`.body`, `.headline`, `.title2`) so Dynamic Type and platform defaults apply ([HIG, Typography](https://developer.apple.com/design/human-interface-guidelines/typography)).
- Stageshow's restraint applies: real words only where the story is; a heading per section at most.

## Materials and Liquid Glass

- Prefer the system materials and glass effects over hand-made blur ([HIG, Materials](https://developer.apple.com/design/human-interface-guidelines/materials)).
- Judge them only over a real backdrop (live run); in headless frames they draw over nothing.
- Check them with Reduce Transparency and Increase Contrast on ([HIG, Accessibility](https://developer.apple.com/design/human-interface-guidelines/accessibility)).

## Symbols

- Use SF Symbols with a rendering mode and weight that match the adjacent text; one family of fill style per group ([HIG, SF Symbols](https://developer.apple.com/design/human-interface-guidelines/sf-symbols)). Stageshow's "mixed icons" fault is the same rule.

## Layout

- Follow the platform's window and sidebar conventions; let standard containers (`Form`, `List`, `NavigationSplitView`, toolbars) set spacing before adding padding ([HIG, Layout](https://developer.apple.com/design/human-interface-guidelines/layout)).
- Stageshow's insets (12 pt word inset, 8 to 12 pt gaps) are good defaults inside custom surfaces; system containers' own spacing wins where they apply.
