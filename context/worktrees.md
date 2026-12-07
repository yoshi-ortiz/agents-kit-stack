# Worktrees, goal and evidence

The goal: no upgrade is lost. Every agent worktree converges on base, and a broke human pays for one clone and one fetch, not one per agent. The behavior is the [worktrees runbook](../skills/suite/worktrees.md). This file holds why, what we adopted and what each rule needs as proof. Words are the [glossary](../GLOSSARY.md)'s. It belongs to the `kit` runbook's goal.

## Source

OpenAI engineering, "Scaling Git at OpenAI", 2026-11-02, read 2026-12-07. It describes Pando, a Git backend built for many agents pushing at once. We take its ideas, not its machinery.

## What the article teaches

- **Only the same branch conflicts.** Updates to unrelated branches run in parallel, and only two pushes to one ref compete. A reader of several branches may see them at different times.
- **Cut from trunk.** A new branch is built against the trunk alone, so a branch stacked on another branch resends everything outside trunk.
- **Lease before force.** A client checks that the branch has not moved before it pushes again.
- **Reuse bytes.** One stored pack serves many readers, so no server repacks for each client.
- **Compact off the path.** Background work merges small packs, and pushes never wait for it.
- **Phase the move.** Traffic moved behind a proxy one system at a time, and a skill taught agents the new flow.
- **Test against the standard.** A conformance suite and deterministic simulations caught races that review missed.

## What we adopt and what we skip

| Idea | Here | Why |
| --- | --- | --- |
| One writer per ref | Adopt: one writer per worktree and branch | Already a [contract](contracts.md). |
| Cut from trunk | Adopt: branch from the base tip, no stacking | Already refused by the landing test. |
| Lease before force | Adopt: `--force-with-lease` on a ticket branch | Costs nothing. |
| Reuse bytes | Adopt in small: one clone, many worktrees, one fetch per wake | Saves disk, network and wakes. |
| Compact off the path | Adopt: repack or gc only with no live session | Costs nothing. |
| No cross-branch snapshot | Adopt: read your own worktree and base, compare through the ledger | Prevents an agent acting on a half-seen state. |
| Blob store, metadata store, cache fleet, Lean and TLA+ proofs | Skip | A server system for a monorepo. It costs money this campus does not have, and the ideas above give the benefit at no cost. |

## Requirement: the worktree graph merges like a CRDT

The ledger's worktree graph is built as a state-based CRDT (a replicated structure whose replicas always merge to the
same state). Many agents write in many worktrees, and no order of arrival may change the result or drop a commit.
The code is `skills/kit/bigbang/graph.py`: pure functions over frozen dataclasses, standard library only.

- **State.** Commits are immutable and content-addressed, so they form a grow-only set. Parent links are edges. Each
  branch is a chain of ref versions, and each version names the versions it depends on. Each ledger row has one writer,
  because one writer owns each worktree.
- **Merge laws.** `merge` is commutative, associative and idempotent. Merging never removes a node, so no upgrade is lost.
- **Convergence.** Replaying one operation log in any order gives one graph.
- **Causal visibility.** A ref version shows only after the versions it depends on have arrived.
- **Conflict policy.** Two writers on one ref keep both tips and print `conflict:` for the CEO. Writers on unrelated
  refs never conflict. A conflict is recorded, never resolved by dropping a tip.
- **Pruning.** A pruned worktree keeps its nodes in the merged graph, with a `pruned:` reason from the ledger.
- **TDD.** Each ticket lands its failing test in one commit and the code that turns it green in the next. Tests are
  seeded property checks, so a failure names its seed and replays the same way.

Tickets: epic GRAPH-0 in [TODO.md](../TODO.md).

## Takeover design

A takeover is an agent continuing a worktree it did not start. The risk is lost progress: a reset, a clean, a merge of
base that buries work, or a commit the version gate rejects half way through. The runbook's **Take over** method is the
prompt. This section holds why it has the shape it has.

### Two shapes

| | Shape A: prompt only | Shape B: a ledger command decides, a thin prompt obeys |
| --- | --- | --- |
| Who decides | The model reads git state and judges. | `bigbang ledger takeover` reads the ledger row and git state and prints a verdict. |
| State owners | Git state is read in many places. | The ledger stays the one writer. Channel groups come from `versiongate.classify_path`, the one owner of channel rules. |
| Failure | A tired model skips a check. | A skipped step shows as a dirty worktree, and the loop stops there. |
| Cost | Tokens on every takeover. | One command, no model tokens for the decision. |

Shape B is chosen. It follows the same split as `jump.py`: code returns a verdict and the model acts on it.

### Verdicts

The command prints one first line and then the steps in order.

| First line | When | Steps |
| --- | --- | --- |
| `refuse` | The ledger row is live and not stale | none. Report to the starter. |
| `save-first` | The worktree is dirty | One planned commit per channel, subject `chore: save <ticket> progress [dev.<channel>]`. A subject may not carry `wip`, `todo`, `temp` or `tmp`, which `versiongate.py` rejects. Then `rebase` if the branch is behind. |
| `rebase` | Clean, behind the base tip | `git rebase <base>`, then the ticket's tagged test. |
| `prune` | Nothing missing from base and the ticket is live | Remove the worktree with a logged reason. |
| `adopt` | Clean, on the base tip, writer ended | `ledger.start` with the old ticket and a note `took over from <name>`. |

### What the prompt carries

Four things only: the one command, the rule to obey its first line, the list of banned git commands, and the one
delivery line. The decision logic is not in the prompt, so it cannot drift. The text is the brief in the
[Take over method](../skills/suite/worktrees.md#take-over).

Each line of the brief has a reason.

- **Step 1 only reads.** An agent gets the verdict before it changes anything.
- **Step 2 stops early.** A live writer is the one case where acting is worse than waiting.
- **Step 3 sets the order.** The agent reads the ledger, the commits and the ticket before it writes, so the work
  continues the ticket and does not restart it.
- **Step 4 checks every step.** A dirty tree after a step means a step missed something, and the agent stops there.
- **The never list is named commands.** A rule that says "do not lose work" is prose. A list of commands can be refused
  by a gate (TAKE-6).
- **"Rebase instead" is in the list.** A banned merge with no alternative sends an agent to a workaround.
- **Stop and report on failure.** A failed step is the moment an agent improvises and loses progress.
- **One delivery line.** The starter checks the takeover from one line, not a transcript.

Tickets: epic TAKE-0 in [TODO.md](../TODO.md). Code: `skills/kit/bigbang/takeover.py`, wired into the `ledger` command.

## Proof

Each rule is either checked by a named test or marked `unproven`.

| Rule | Check |
| --- | --- |
| Railed, one writer per ref | `test_worktree_graph_one_writer_per_worktree`, `test_shared_checkout_stays_on_base_while_sessions_run` |
| Base only, stale landing | `test_stacked_branch_and_stale_merge_fail` |
| Not stranded, progress kept | `test_RAILS_7_worktree_progress_is_never_dropped` |
| Own branch and base | `unproven` |
| Lease before force | `unproven` |
| One object store, fetch once | `unproven` |
| Maintain off the path | `unproven` |
| CRDT merge laws, convergence, no lost node, causal visibility, conflict policy | `unproven`; red tests are GRAPH-1 to GRAPH-6 |
| Takeover verdicts, save by channel, no destructive git, one writer after | `unproven`; red tests are TAKE-1 to TAKE-6, the cold proof is TAKE-7 |

The first three rows already pass in the repo. The `unproven` rows need a fixture test each before the runbook claims them.

## Open

- The runbook is a method file, so its change is provisional until cooking settles it. See `rail/evals/cooking/2026-12-07-worktrees-runbook.md`.
- The conflict policy keeps both tips on a shared ref so nothing is lost. The owner confirms it, or picks one deterministic winner and a `lost:` record instead.
- Whether `bigbang ledger` can read `node.tested_on` today. If not, the Converge gate names a field the ledger lacks.
