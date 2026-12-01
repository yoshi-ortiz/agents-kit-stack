# Runbook: stage one surface

See one surface in one state, the fastest loop.

1. Write `.flow/journeys/<surface>-<state>.journey`: `stage <surface> <W>x<H>`, the `set` lines for the state, `shot <state>`, `poster`. W×H is the size the surface ships at, not a convenient one.
2. `flow.py run <journey>` (it builds first); then again with `--appearance dark`.
3. Read the frames at true size beside the nearest gold (the project's golden, or the stack's gold). Then [gate-and-fix.md](gate-and-fix.md).

| Result | Do |
|---|---|
| `blank shot:` | The surface rendered nothing: a missing fixture, a view that waits on async data, or a size of zero |
| Frame cropped or squashed | The surface does not fit W×H: fix the layout, or the stage size if the size was wrong |
| Glass, materials or vibrancy look flat | Expected headless; judge them live ([live.md](live.md)) |
