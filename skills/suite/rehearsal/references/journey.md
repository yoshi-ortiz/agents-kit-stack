# Journey grammar

A journey is a text file, `.flow/journeys/<name>.journey`, one step per line, `#` starts a comment. The app's FlowStage runner interprets it in-process; `flow.py` reads it for the story, marks and parts.

| Step | Meaning |
|---|---|
| `story S-NNN` | The story this journey proves. Required for `flow.py check` and `report`. |
| `stage <surface> <W>x<H> [light\|dark]` | Mount a registered surface at that size in points, with that appearance (default: the run's `--appearance`). |
| `set <key>=<value>` | Change journey state: the surface is rebuilt with it, and the app's `onSet` hook runs. |
| `press <target>` | Click a part in-process. Fails the run if the target is not on the stage. The GIF shows a cursor and a press ring on the target before the result. |
| `expect <target>` | Assert a part, or a part's text, is on the stage. A miss is a `missing:` gate line. |
| `shot <name>` | Write frame `NN-<name>.png` and its tree `NN-<name>.tree.json`. |
| `mark <S-NNN.n>` | The last shot proves this criterion. |
| `state <name>` | The last shot shows this state from the surface's brief (`references/brief.md`). |
| `hold <seconds>` | How long the last shot shows in the GIF (default 1). |
| `poster` | The last shot is the still: thumbnails, reduced motion, help-article previews. Make it the payoff beat. |
| `reference <png \| stageshow:<example> \| figma:<file>/<node>>` | The design the last shot is compared with. A PNG at the frame's pixel size is diffed (`port drift`); other references are compared by eye. |
| `callout <part> "<text>"` | A label the CLI draws beside a part in the GIF (planned). |
| `key`, `type`, `click` | Need a real window server; recorded as unchecked in headless runs. Use `press` and `set`, or a live run. |

Targets: `part:<name>` (preferred: the name given to `.flowPart`), or bare text matched against a part's name or shown text.

Write beats as settled states: each `shot` shows the result of the steps before it, with animations off. Holds come from the script, never from wall time.

## Example

```
story S-006
stage command-bar 680x420 dark
shot empty
state empty
mark S-006.1
set query=lay
expect part:result.window-layout
shot results
state results
mark S-006.2
hold 2
poster
```
