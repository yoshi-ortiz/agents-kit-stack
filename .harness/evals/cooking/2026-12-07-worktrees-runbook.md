# Cooking record: the worktrees runbook rewritten from the OpenAI article, 2026-12-07

Baseline: none run. No episode was replayed against the previous `skills/suite/worktrees.md`.
Change: `skills/suite/worktrees.md` gains the Railed and Converge methods and seven new rules (base only, own branch and base, lease before force, one object store, fetch once, maintain off the path, one writer per ref). It also gains the Take over method and six takeover rules, and the "commit WIP" wording becomes "save progress" because `versiongate.py` rejects a `wip` subject. The goal and evidence are in `context/worktrees.md`.
Waste: 0 -> 0
Goliath burn: inf -> inf
Breach: none
Verdict: inconclusive
Needs: unverified/needs-rerun — baseline vs new replayed episode verifying no stranded worktree and no extra fetches (was provisional, expired 2026-12-10)

## Why provisional

- Nothing here is measured. `0 -> 0` and `inf -> inf` mean no episode was run, not that waste or burn did not change.
- Four of the new rules have no test yet. Keep the change only if a replayed episode shows no stranded worktree and no more fetches than before. Revert it otherwise.
