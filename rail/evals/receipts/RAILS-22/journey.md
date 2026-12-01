# RAILS-22 · Codex transcript visibility

kind: fix

Owner report (2026-11-29): referenced AUDIO Outputs chat “is on dementia, cook”.

## Entry → visible

1. Read all five turns of the referenced chat with `read_thread`, including the
   owner’s interface-design request and subsequent launch/screenshot request.
2. Run the repository Pits CLI on the original local rollout. Before the repair:
   74 measured calls, 7.24M input, **zero owner turns**, no tool-result ranking.
3. Run the tagged regression against the script in HEAD, in a fresh subprocess:
   `red.txt` records its false green exit despite a repeated owner question.
4. Run that regression against the repaired script, again through a fresh CLI
   process: `green.txt`. It now reads two owner turns (not injected context or
   duplicate user events), attributes both tool formats, and fails the repeated ask.
5. Replay the original rollout: `replay.txt` now shows six owner messages and
   result sizes attributed to `exec` and Computer Use. Token totals are unchanged.

Full configured validation passed: 121 tests, three skipped; `git diff --check`
passed. The full command and outcome are in `green.txt`. Existing unrelated
working-tree edits were preserved.

## Product outcome and limits

The widget screenshot remains unverified. Outside the sandbox, Accessibility and
Screen Recording are granted. Reopening the staged preview recovered Settings.
Its Show menu bar icon action reported that macOS did not give the rebuilt icon a
visible spot, suggesting a full menu bar. The alert was dismissed. No application
source was changed. That recovery action sets menuBarHideIconWithMetrics=false;
its prior stored value was not captured, so restoration is unverified.

The original interface request authorized grouping controls; unavailable DSP is
not evidence that the interface work violated that request. The later visual
acceptance is still open. Pits exit zero on the original rollout means only that
its implemented checks found no breach: imperative requests such as “Please open
… manually” are not caught by its question-mark heuristic.

Raw orchestration JavaScript is retained as data under `exec`, never executed or
claimed as independently measured inner calls. Two legacy unmatched outputs in
the rollout remain attributed to `?`. Result sizes printed by Pits are character
counts divided by four, not measured result-token usage. The reported startup
floor is the smallest observed call, not a prompt breakdown.

No model cold run, paid replay, install, six-host live prompt verification,
commit, merge or push was performed. This is a source repair with a cold CLI
regression and a real transcript replay, not a deployed skill or a live ticket.
