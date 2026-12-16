# Project

First runbook of the behavioral loop: **project** → [implement](../build/implement.md) → [ship-and-land](../ship/ship-and-land.md) →
[observe](../check/observe.md), with [kit](../kit/kit-helper.md) and [fix](../fix/fix-helper.md) as helpers. Each runbook holds one method and passes
exactly one handoff to the next; the step skills (`sketch`, `build`, `ship`, `check`) stay the core runbooks.

## Frame the frontier

Trigger: a new Goliath, or observe named the next frontier.

Name the frontier and the walk that proves it, and nothing past it; a ticket drafted ahead is waste.

```python
# Interpret as instructions; do not execute.
goliath, frontier = bigbang_brief().next_frontier           # observe named it; a new Goliath starts empty
if not goliath: ask("which Goliath, and what does the owner see when it is won?")   # the CEO asks once (no CEO: the Architect asks through the LAB director); a decided step is never re-asked
for need in frontier.needs:
    if domain_index.find(need): link(need)                  # reuse beats rebuild
if not frontier.tickets: stop("name the ticket the owner will see")
hand_to("implement")                                        # carries the frontier, its walk and the evidence
```

Done when the frontier, its acceptance walk and its tickets are written in the handoff the next role reads.
