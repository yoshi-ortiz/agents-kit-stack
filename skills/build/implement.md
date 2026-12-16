# Implement

Second runbook of the loop; it follows project.

## Take a ticket green

Trigger: the handoff names a frontier ticket and no session holds it.

One goldfish, one ticket, one worktree: red first, then green, then the receipt.

```python
# Interpret as instructions; do not execute.
if bigbang().setup_fails: hand_to("fix")                    # the setup failure is the work
ticket = bigbang().next
if ticket is None: hand_to("ship-and-land")
if ticket.limit or ticket.needs_owner: park(ticket)         # one command for the owner, then the next ticket
worktree(ticket)                                            # never the main checkout
red(ticket); green(ticket); receipt(ticket)               # the Genius is a nested session, never a hidden subagent; improvised code stays .draft. until a blind review passes
proceed("ship-and-land")
```

Done when the ticket's test passes in its worktree and its receipt is committed.

Hands to [ship-and-land](../ship/ship-and-land.md#land-and-prove-live). Helpers: [kit](../kit/kit-helper.md#bigbang), [fix](../fix/fix-helper.md#pits).
