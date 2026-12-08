# Pits

Helper runbook of the loop: the pit crew touches the harness only, one cause at a time. The persona and its commands are the [fix skill](../fix/SKILL.md).

## Pits

Trigger: [observe](observe.md#measure-the-lap) scored zero or found a regression, or a setup check fails.

Repair one cause and prove it cold; fix repairs, observe measures.

```python
# Interpret as instructions; do not execute.
failure = reproduce(owner_steps or observe.failing_number)  # the real skill dirs, never a stub
if not failure: stop("unverified: name the missing evidence")
cause = trace(failure, to=owning_line)                      # config, script, skill line or rule
repair(cause, smallest=True)
prove(cold_rerun(original_steps))                           # kept only if the number improves
hand_to("observe")                                          # the lap is measured again
```

Done when the original steps pass on a cold rerun and the cause is one named line.

Asks [kit](kit-helper.md#bigbang) for the state.
