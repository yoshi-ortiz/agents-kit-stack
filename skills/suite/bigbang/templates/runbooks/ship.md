# Ship

Flow: ship · Skill: bigbang

`bigbang` below means `python3 ~/.agents/skills/kit/packages.py bigbang` (the kit skill every agent shares); there is no `bigbang` on PATH.

Shipping lands a green ticket on `base` and, once the epic allows it, on the owner's release branch.

1. **Land on base, compare-and-swap.** Merge the ticket branch with `git merge --no-ff`. The gate refuses
   a branch that lacks the current base tip, or that carries another unlanded branch. On a refusal, merge
   `base` into the branch, rerun its ticket test, and retry. Land one branch at a time.
2. **Prove.** Run `bigbang`. The ticket reads `live` only with its test green on base and its receipt
   committed. Otherwise it stays `green`, and the brief names the failing evidence.
   For the overall outcome, also walk the owner's end-to-end acceptance on the final
   revision and run the full configured test command. Physical outcomes require
   the project's admitted run, durable receipt and independent observation. Keep
   the outcome incomplete when any required physical proof is missing. Account for
   every changed file/worktree, remove temporary scaffolding and stop temporary
   processes without discarding another session's work.
3. **Push base.** Pushing `base` is the chain's own step: the gate runs on push.
4. **Release.** The push to the release branch (main) is the owner's one step. The push brief gives its
   exact command, the burndown, the receipts, and every parked ticket with its command.

A harness rollout (the suite updating stamped runbooks, guardrail or MCP config) carries the trailer
`Bigbang-Rail: <suite sha>` on its commit and merge, so drift does not count it as product work.

Never force-push. A worktree is removed only after its branch landed on `base`, with `git worktree remove`
and never `--force`: a dirty worktree holds unsaved work.
