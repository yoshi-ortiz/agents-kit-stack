# Gate lines

Every line `flow.py run`, `check` or a live driver can print, what it means, and where its threshold comes from. A line is a fault a user will see: fix the cause and re-render. Hiding or renaming the element is not a fix. A line judged correct goes in `.flow/accept.txt` with `# reason`.

## Rendering and structure

| Line | Means | Threshold and source |
|---|---|---|
| `blank shot:` | The frame is one color: nothing rendered | Over 99.5% of pixels within 6 of one color (Flow) |
| `diff:` | Differs from its golden past the budget; see `<shot>.diff.png` | `[gate] diff_max`, default 0.5% of pixels (Flow) |
| `nondeterministic:` | Two renders of the same commit differ | Any byte (Flow) |
| `missing:` | An `expect`, a `press` target or a live window was not there | Flow |
| `part missing:` | A part the journey names is not on the final stage | Flow |
| `cut by the window:` | An element outside its window, popover or sheet, not inside a scroll area | 1 pt tolerance (Flow) |
| `overlap:` | Two sibling controls' frames intersect | More than 2 pt each way (Flow) |
| `unlabeled control:` | A control with no name, description or part | Read as its role only by VoiceOver; [Apple HIG, Accessibility](https://developer.apple.com/design/human-interface-guidelines/accessibility) |

## Platform minimums

| Line | Threshold | Source |
|---|---|---|
| `contrast:` | Text 4.5:1; text 18 pt and larger 3:1 (Flow measures box height ≥ 24 pt) | [WCAG 2.2](https://www.w3.org/TR/WCAG22/) SC 1.4.3; Apple HIG, Accessibility |
| `contrast:` (controls, focus rings; planned) | 3:1 | WCAG 2.2 SC 1.4.11 |
| `tiny target:` macOS | Both sides under 20 pt | Apple HIG, Accessibility: macOS controls 28 pt default, 20 pt minimum |
| `tiny target:` iOS | Both sides under 28 pt | Apple HIG, Accessibility: 44 pt default, 28 pt minimum |
| `tiny target:` web | Both sides under 24 CSS px | WCAG 2.2 SC 2.5.8 |
| `tiny target:` Windows | Both sides under 40 epx | Microsoft Windows design guidance (7.5 mm) |
| `tight inset:` | Text under 8 pt from its window edge | Stageshow `craft.md` (12 pt is right, under 8 is a fault); a project rule, not a platform one |

Contrast is measured only for text a journey names with `role: .text`; unnamed text is judged by eye. It is measured on the frame: background is the most common color in the text's box, foreground the pixel farthest in luminance from it. APCA is not used: it is beta and WCAG 3's contrast method is not settled.

## Design coverage and drift

| Line | Means | Threshold and source |
|---|---|---|
| `state unshot:` | A state the surface's brief requires has no frame labeled `state <name>` | Flow; `references/brief.md` |
| `size unshot:` | A size the brief requires was never staged | Flow |
| `port drift:` | A frame differs from its `reference` PNG past the project's budget | `[gate] port_drift_max` (percent of pixels); report-only when unset |
| `tokens drift:` | Generated token code differs from `.flow/tokens.json` | Any byte (Flow); fix with `flow.py tokens` |

## Spec, help and frames (`flow.py check`)

| Line | Means |
|---|---|
| `unshot:` | A tagged criterion has no marked frame |
| `undocumented:` | A tagged criterion has no help step, or the story has no help article |
| `orphan step:` | A help step maps to no criterion of the story |
| `order:` | Help steps are not in the order the journey marks their criteria |
| `stale gif:` | The article ships a GIF that is not this run's GIF |

## Project rules

Set in `.flow/config.toml` under `[gate]`; each one needs a `# why`. Composition judgments (framing, hierarchy, density) are never gate lines: they come from looking, and from the fresh-eye review.
