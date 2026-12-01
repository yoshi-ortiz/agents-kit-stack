# Runbook: journey and GIF

A flow of beats, rendered headless, that becomes the story's GIF, its QA proof and its help-article image.

1. **Plan the story before writing steps:** three to five beats and a payoff (Stageshow `references/motion.md`, Story). The poster is the payoff beat, with the result left on screen.
2. **Write the journey** ([references/journey.md](../references/journey.md)): `story`, `stage`, then per beat the `set` or `press` that causes it, an `expect` that proves it happened, `shot`, `mark` the criterion it proves, `hold` for reading time (about 1 s per short line of text, 2 s on the payoff).
3. `flow.py run <journey> --rerun` (it builds first), then with `--appearance dark`.
4. **Read the sheet**, then every frame. The GIF is `build/flow/<journey>/<journey>.gif`: open it and watch it loop at real speed.
5. Work the faults with [gate-and-fix.md](gate-and-fix.md), then [equivalence.md](equivalence.md).

| Result | Do |
|---|---|
| `missing: <target> (press)` | The part is not named or not on stage: add `.flowPart`, or `set` the state that shows it first |
| `missing: … (expect …)` | The beat did not happen: the press hit the wrong place, or the state needs a `set` |
| `key`, `type`, `click` listed as unchecked | Reach the state with `press` or `set`, or check that step live |
| A cut between beats feels abrupt in the GIF | Expected: headless beats are settled states. Lengthen the hold before it; judge real motion live |
