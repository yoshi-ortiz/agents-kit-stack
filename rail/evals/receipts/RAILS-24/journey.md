kind: fix

Entry: the Codex integration's cumulative JSONL parser, configurable runner and
retained evidence boundary. New regressions fail on the previous source for
summed cumulative totals, implicit routing and grader-only false positives.

The final configured software suite passes 152 tests (3 skipped), verified through the final host gate, using an
isolated dedicated headless shell for the canonical layout test. Codex runner
regressions inject a deterministic process and fixture oracle; they are not
live model measurements. Raw runs record whether the runner was injected.

The integrated runner requires explicit model/effort and finite configured
prices before dispatch, retains process and grader output, separates cached
and new input, and refuses failed/unmeasured processes even when the final
repository grader passes. A read-only --verify-codex gate requires current
real CLI evidence for every case/repetition. guardrail.toml uses it for this
ticket so tests and this receipt cannot falsely make RAILS-24 live.

Remaining: an approved authenticated CLI capture and real case suite. The
prior automatic approval rejection is still in force; no workaround or new
paid measurement was attempted. Native cold-chain acceptance and the three-run
context comparison (RAILS-25/26) remain separate, open outcomes.
