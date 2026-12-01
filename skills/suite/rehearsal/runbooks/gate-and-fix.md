# Runbook: gate and fix

Work down what the frames and the gate show, one fault at a time.

1. **List faults:** the gate lines from the last run, plus what you see. Rank them: missing or broken, framing and clipping, hierarchy, spacing, polish. The largest first, not the easiest.
2. **Fix one** ([references/gate-lines.md](../references/gate-lines.md) says what each line needs).
3. **Re-render the same way:** `flow.py run <journey> --rerun` (same appearance, same stage).
4. **Keep or revert** (SKILL.md, Step 4) and add a row to `.flow/ledger.md`:

   | Change | Before → after (frame) | Verdict | Why |
   |---|---|---|---|
5. Repeat until the run ends `rehearsal passed` and nothing visible remains. After ten green runs with an unchanged frame, run the fresh-eye review (SKILL.md, Step 4).

| Line | Usual fix |
|---|---|
| `contrast:` | Use a stronger semantic color; never lighten the background to cheat the measurement |
| `tiny target:` | Larger control size or a hit area that includes its label |
| `cut by the window:` | Layout that fits the stage, or a scroll area for content that is meant to scroll |
| `unlabeled control:` | An accessibility label on icon-only controls |
| `diff:` | If the change was intended, show the user the frames and ask them to approve; otherwise revert |
