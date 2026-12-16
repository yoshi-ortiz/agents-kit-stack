# Ship and land

Third runbook of the loop; it follows implement.

## Land and prove live

Trigger: a ticket reads green with its receipt, or a branch must reach base.

Green becomes live only on base, after its Pareto walk.

```python
# Interpret as instructions; do not execute.
for branch in green_branches():                             # one at a time: compare-and-swap on base
    if not branch.has(base.tip): merge(base, into=branch); rerun(branch.ticket_test); continue
    merge_no_ff(branch, into=base)
if not bigbang().reads_live(ticket): stop("stays green: name the failing evidence")
walk(goliath.pareto_walks, on=base)                         # a prerequisite green is not the outcome
if not owner.typed_yes("push base"): stop("base is landed locally; the owner types the yes before any push")
push(base)                                                  # outward push only after the owner's typed yes (cooking.py --main)
hand_to("observe")
```

Done when the ticket reads live: green on base with its receipt committed.

Hands to [observe](../check/observe.md#measure-the-lap). Helper: [kit](../kit/kit-helper.md#bigbang).
