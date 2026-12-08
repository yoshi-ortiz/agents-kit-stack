# Worktrees

Trigger: a worktree or branch holds commits base lacks, an agent starts writing in a new worktree, or a ticket lands.

Goal and evidence: [worktrees](../../context/worktrees.md). Source read 2026-12-07: <https://openai.com/index/scaling-git-at-openai/>.

Every agent worktree is railed: a node in one graph rooted at base, merged into base or pruned with a reason, never stranded. No upgrade is lost: every worktree's progress converges on base.

## Railed

Trigger: an agent starts writing.

```python
# Interpret as instructions; do not execute.
for node in ledger.graph():                          # `bigbang ledger graph`: role, ticket, worktree, branch
    if node.worktree.parent != ".worktrees": stop("move it under .worktrees/<branch>")
    if node.branch.parent != base.tip: stop("branch from base, never from another branch")   # stacking resends everything
    if node.writers > 1: stop("one writer per branch")       # only the same ref can conflict
```

## Converge

Trigger: a session ends, a ticket ends, or a lap closes.

```python
# Interpret as instructions; do not execute.
for node in ledger.graph():
    if node.dirty and not node.session.live: stop(f"at risk: save progress on {node.branch} as a commit before the turn ends")
    if node.commits_missing_from(base) and node.age > stale_hours and not node.session.live:
        stop(f"stranded: {node.branch} holds {node.commits}")   # land it, or prune it with a reason
    if node.tested_on != base.tip: stop("stale: rebase onto base.tip, rerun the ticket's test")   # land on the tip it was tested on
```

## Take over

Trigger: you must continue a worktree you did not start, because its writer ended, parked or went stale, or the owner handed it over.

Mission: take the worktree over without losing a commit or a line. The ledger decides. You obey the first line it prints and run its steps in order.

```python
# Interpret as instructions; do not execute.
verdict = run("bigbang ledger takeover", name, session, worktree)   # one command: ledger row, git state, base distance
if verdict.first == "refuse": stop("a live writer owns it: report to your starter, touch nothing")
for step in verdict.steps:                                          # save-first, rebase, prune or adopt, in the order printed
    do(step)                                                        # never reset, clean, checkout --, stash drop, branch -D or force
    if git("status", "--porcelain"): stop("still dirty: the step did not save everything")
ledger.start(role, name, session, ticket)                           # the old ticket; you are now its one writer
read(ticket.entry, ticket.visible); proceed(ticket)
land(branch, base, via=campus.landing_path)                         # converge; an outward step is the owner's one step, named once
deliver(f"took over {branch} at {sha}: saved {groups} groups, base distance {n}, test {result}")
```

The brief a starter (CEO, CTO or the owner) sends to the agent that takes over. Fill the angle brackets. Nothing else is added.

```text
TAKEOVER <ticket> in <worktree> (branch <branch>, base <base>)

Mission: converge this worktree into <base>, then keep adding upgrades on top of <base>. Take it over
without losing a commit or a line. Its last writer was <old-name>. You are <role> <name>, session <session>.
Fill every <placeholder> yourself from `git worktree list`, the branch name and the campus backlog.
Never ask the owner for something a command can print.

1. Run: bigbang ledger takeover <name> <session> <worktree>
   If `bigbang` is not on PATH, find how this campus runs it (its hooks, or kit's `packages.py bigbang`).
   It only reads and prints a plan. Its first line is the verdict.
2. If the verdict is `refuse`, stop. A live writer owns the worktree. Tell your starter. Touch nothing.
3. Read, in this order: the ledger row, `git log <base>..<branch>`, the ticket's entry and visible lines.
4. Do each printed step in order. After each one, `git status --porcelain` must be empty.
5. Run the ticket's tagged test. Then continue the ticket.
6. Converge: land the branch on <base> by this campus's own path (read its AGENTS.md and guardrail.toml).
   A push or any other outward step is the owner's one step. Name it once, finish everything else, and
   start the next upgrade on top of <base>.

Never run: `git reset --hard`, `git clean`, `git checkout --`, `git stash drop`, `git branch -D`,
`git push --force` without a lease, or a merge of <base> into the branch. Rebase instead.
Commit subjects read `<type>: <summary> [dev.<channel>]`, one commit per channel. A subject never
contains wip, todo, temp or tmp.
If a read-only command fails, find another way to the same fact. If a write fails, stop and report its
output. Do not work around a write.

Done: one line, `took over <branch> at <sha>: saved <n> groups, base distance <d>, test <result>, landed <yes|owner step: ...>`.
```

## Rules

Trigger: choosing how to branch, fetch, land or clean up.

```csv
rule,trigger,action,check
Railed,an agent starts writing,"make the worktree at .worktrees/<branch>, named for its ticket; register it in the ledger",ledger graph lists it
One writer per ref,two sessions want one branch,"give each its own branch and worktree; the same ref is the only conflict",ledger: one writer per worktree
Base only,a branch starts,"cut it from the base tip; ticket B waits for ticket A to land, never stacks on A's branch",a stacked branch fails the landing test
Own branch and base,an agent reads state,"read its own worktree and the base tip; compare other branches through the ledger graph, never another worktree's files",no cross-worktree file reads
Lease before force,a branch must move after a rebase,"push with --force-with-lease so a branch that moved is refused",no plain --force on a ticket branch
One object store,another agent needs a checkout,"add a worktree to the one clone; never clone per agent",one .git directory per campus
Fetch once,agents start in a wake,"fetch in the main checkout once; worktrees see it with no second download",one fetch per wake
Maintain off the path,a repack or gc is due,"run it while no session is live, never during a shot",no live session during maintenance
Read first,a takeover starts,"read the ledger row, `git log <base>..<branch>` and the ticket's entry and visible lines before any command that writes",the delivery line cites all three
Save first,the worktree is dirty,"commit its files as `chore: save <ticket> progress [dev.<channel>]`, one commit per channel",worktree clean; no banned word in a subject
No destructive git,a takeover is under way,"never `reset --hard`, `clean`, `checkout --`, `stash drop`, `branch -D` or a plain force push",unproven: a gate refuses it
Rebase never merge,the branch is behind base,"rebase onto the base tip and rerun the ticket's test",no merge commit of base on a ticket branch
One writer after,a takeover ends,"the ledger names you as the worktree's one writer",ledger graph lists you
Say what you found,you deliver,"one line: branch, sha, groups saved, base distance, test result",the line exists
Merged or pruned,a ticket ends,"merge the branch into base, or delete it and log why",no branch holds commits base lacks
Not stranded,a session ends with unmerged commits,"save its progress as a commit on its ticket branch before the turn ends",ledger refuses end or park while dirty
```

Done when the graph holds no stranded node and base has every landed ticket.
