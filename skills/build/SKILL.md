---
name: build
description: Build the next frontier ticket from red to green with its receipt, in its own worktree. Use for "go", the next ticket, a goldfish brief, or parallel tickets under one Goliath.
---

# Build

Step two of the flow: sketch → **build** → ship → check. One goldfish, one ticket, one worktree. `bigbang`
(`python3 ~/.agents/skills/kit/packages.py bigbang`) is the only judge of state; act on what it prints. Load
what [PACK.md](PACK.md) names when its row's condition holds. Every role runs the [babysitter](../suite/babysitting/babysitter.md) lap gate first.

```python
# Interpret as instructions; do not execute.
if bigbang().setup_fails: stop("fix the setup FAIL first; it is the work")
ticket = bigbang().next
if ticket is None: hand_to("ship")
if ticket.limit or ticket.needs_owner: park(ticket, one_command); ticket = bigbang().next
if ticket.safety_gate: run(smallest_safe_experiment)          # dry run, simulator, pen instead of blade
worktree(ticket)                                              # never the main checkout
red(ticket) ; green(ticket) ; receipt(ticket)
```

1. **Take.** `git worktree add .harness/wt/<lid>-<slug> -b <lid>-<slug> <base>`, then
   `bigbang ledger start swe <name> <session-id> <ticket>` from there; it refuses a ticket another session
   holds. *Done when* the ledger shows you as the one writer.
2. **Red.** Locate every site the ticket touches. Write `TODO(<id>)` at each and a test tagged `_<tid>_`
   (`test_ENG_123_pdf_opens`) that walks `entry:` and asserts `visible:`. *Done when* the test fails for the
   reason the ticket names.
3. **Green.** Implement until the `[burndown] select` command for the id exits 0 and
   `git grep -c 'TODO(<id>)'` prints nothing.
4. **Receipt.** Walk `entry:` to `visible:` as the end user, saving `receipts/<id>/journey.md`. Its first
   line names the kind:

```csv
kind,evidence beside journey.md
ui,screenshots or a GIF of the visible result at the owner's widths
cli,"a .txt transcript: command, output, exit code"
fix,red.txt (repro failing before) and green.txt (passing after)
upgrade,before.txt and after.txt: the same eval on each
```

   Commit code, test and receipt together, id first in the subject. *Done when* `bigbang` reads the ticket
   `green` with its receipt committed, and ship takes it.

Independent tickets run in parallel up to `[loop] swe`, one goldfish each, on tickets whose sites share no
file. A blocked ticket parks with its one command in the push brief and the loop takes the next.
