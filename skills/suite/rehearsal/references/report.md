# Spec-vs-shot report

`flow.py report <journey>` writes `report.md` (for people) and `report.json` (for tools) into the run folder. It replaces a hand-written done-check.

One row per tagged criterion of the journey's story:

| Field | From |
|---|---|
| `id` | The `{#S-NNN.n}` tag in the spec |
| `spec_text`, `where` | The criterion's wording and file:line |
| `frames` | Shots the journey `mark`ed with this id |
| `help_step` | The help step that carries this criterion id |
| `gate_lines` | Gate lines on those frames |
| `verdict` | `met`, `gap` (gate lines on its frames), `unshot` (no marked frame), `undocumented` (no help step) |

After the rows: the equivalence lines from `flow.py check`, what went unchecked (glass, motion, refused steps, frames without goldens), the GIF and its SHA-256, and the user's rating if it was given for that exact hash.

A story is done when every row is `met`, `check` prints nothing, and the rating is 5/5 ([runbooks/rate-and-done.md](../runbooks/rate-and-done.md)).
