# Worktrees

Trigger: a worktree or branch holds commits base lacks, or an agent starts writing in a new worktree.

Source to read: https://openai.com/index/scaling-git-at-openai/ (not yet read here; the rules below come from [antipatterns](../../context/antipatterns.md) 9 and the worktree graph in [shots](shots.md)).

Every agent worktree is railed: a node in one graph rooted at base, merged into base or pruned with a reason, never stranded.

```python
# Interpret as instructions; do not execute.
for node in ledger.graph():                          # `bigbang ledger graph`: role, ticket, worktree, branch
    if node.worktree.parent != ".worktrees": stop("move it under .worktrees/<branch>")
    if node.commits_missing_from(base) and not node.session.live and node.age > stale_hours:
        stop(f"stranded: {node.branch} holds {node.commits}")   # merge it, or prune it with a reason
```

```csv
rule,trigger,action,check
Railed,an agent starts writing,"make the worktree at .worktrees/<branch>, named for its ticket; register it in the ledger",ledger graph lists it
Merged or pruned,a ticket ends,"merge the branch into base, or delete it and log why",no branch holds commits base lacks
Not stranded,a session ends with unmerged commits,"commit WIP on its ticket branch before the turn ends",ledger refuses end or park while dirty
```
