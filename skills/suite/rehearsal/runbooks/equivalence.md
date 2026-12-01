# Runbook: spec, help and frames agree

The same GIF proves the story and illustrates its help article; this runbook makes that a check, not an opinion.

1. **Tag the spec.** Each user-visible acceptance criterion of the story ends with `{#S-NNN.n}`, numbered in the spec's order. Add tags only; never reword a criterion.
2. **Mark the journey.** After the `shot` that proves a criterion: `mark S-NNN.n`. Every tagged criterion needs one.
3. **Tie the help steps.** Each help step carries its criterion id internally (never rendered to users), in the order the journey marks them. The app exports its articles for Flow (Swift: `FlowStage.help`, written to `help.json`).
4. **Ship this run's GIF** at the path the article names (copy `build/flow/<journey>/<journey>.gif` there).
5. `flow.py check <journey>`, then `flow.py report <journey>` and read `report.md`.

| Line | Do |
|---|---|
| `unshot:` | Add the beat that shows it, then `mark` it |
| `undocumented:` | Write the help step, or export the article if none was found |
| `orphan step:` | The step describes something the spec does not promise: ask the user whether the spec or the step is wrong |
| `order:` | Reorder the help steps to follow the journey |
| `stale gif:` | Copy this run's GIF to the article's path, after the frames are final |
