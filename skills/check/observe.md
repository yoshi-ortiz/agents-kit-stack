# Observe

Fourth runbook of the loop; it follows ship-and-land and closes the lap.

## Measure the lap

Trigger: a ticket went live, a session ends or parks, or the owner asks how the lap went.

Measure waste and Goliath burn from the session's own transcripts; observe scores, it does not repair.

```python
# Interpret as instructions; do not execute.
lap = pits(transcripts_of_this_session)                     # measured usage only; missing usage fails
if lap.breach in ("owner as hands", "owner as janitor", "false green"): reward = 0
else: reward = (lap.goliath_burn, -lap.waste)               # burn first, waste breaks the tie
if reward < ledger.previous(campus) and lap.method_edit: revert(lap.method_edit)   # no kaizen
if lap.flat_window: reward = (lap.goliath_burn, -lap.waste)  # tokens up and live count flat is waste, not progress
if reward == 0 or lap.regression: hand_to("fix")            # the pit crew repairs; any role may stop the line (Andon) on data loss, a security hole or a broken gate
hand_to("project")                                          # the next frontier starts the next lap
```

Every closing reply ends with a Spanish `TLDR:` line ([tone](../suite/babysitting/tone.md)).

Done when the ledger row carries the reward with the previous row's beside it, and the next frontier is named.

Hands back to [project](../sketch/project.md#frame-the-frontier). Helper: [fix](../fix/fix-helper.md#pits).
