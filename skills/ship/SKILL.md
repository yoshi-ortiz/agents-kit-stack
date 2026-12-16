---
name: ship
description: Ship a green ticket live on base, prove its Pareto walk, push base and write the push brief. Use when build reports a ticket green, to land a branch, or to prepare the owner's release.
---

# Ship

Step three of the flow: sketch → build → **ship** → check. Ship turns `green` into `live`. `bigbang` means
`python3 ~/.agents/skills/kit/packages.py bigbang`. Load what [PACK.md](PACK.md) names when its row's
condition holds. Every role runs the [babysitter](../suite/babysitting/babysitter.md) lap gate first.

```python
# Interpret as instructions; do not execute.
for branch in green_branches():                               # one at a time: compare-and-swap on base
    if not branch.has(base.tip): merge(base, into=branch); rerun(branch.ticket_test); continue
    merge_no_ff(branch, into=base)                            # the hook runs the gate
if not bigbang().reads_live(ticket): stop("stays green: name the failing evidence")
walk(goliath.pareto_walks, on=base)                           # a prerequisite green is not the outcome
push(base)                                                    # the chain's own step
brief(release_command)                                        # the release push is the owner's one step
```

1. **Land.** `git merge --no-ff <branch>` into `base`. The gate refuses a branch without the current base
   tip or one carrying another unlanded branch; merge `base` into it, rerun its ticket test, retry.
   *Done when* the branch is on `base`.
2. **Prove.** Run `bigbang`. *Done when* the ticket reads `live` (green on base, receipt committed), or
   stays `green` with its failing `[evidence]` command named.
3. **Walk.** Walk each Pareto walk the ticket advances on the final revision, and run the full configured
   test command. A physical outcome also needs the project's admitted run, its receipt and an independent
   observation. *Done when* each walk has its capture.
4. **Tidy.** Remove the landed worktree with `git worktree remove` (a dirty one holds unsaved work), stop
   temporary processes, give every changed path a home. *Done when* `bigbang` prints no stranded branch,
   worktree or stray file.
5. **Push.** Push `base`. *Done when* the gate passes on push and check takes the lap.

The push to the release branch is the owner's one step: the push brief gives its exact command, the
burndown, the receipts and every parked ticket with its command. A harness rollout carries
`Bigbang-Rail: <suite sha>` so drift does not count it. History moves forward only: merges, never a
force-push.
