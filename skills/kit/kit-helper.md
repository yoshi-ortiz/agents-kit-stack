# Kit

Helper runbook of the loop: any step asks it for state or a skill; it never starts a lap. The persona and its commands are the [kit skill](SKILL.md).

## Bigbang

Trigger: a step needs the state of the campus, its next ticket or a skill from the catalog.

`bigbang` is the only judge of state; act on what it prints.

```python
# Interpret as instructions; do not execute.
state = bigbang()                                           # one command, one reading
if state.setup_fails: hand_to("fix")                        # a failing setup check is the work
return state                                                # the caller keeps its place in the loop
```

Done when the caller holds one `bigbang` reading and no step was skipped to get it.

Failing setup goes to [fix](../fix/fix-helper.md#pits).

Example stacks and dev checks per craft: [stacks](../suite/domain-snob/stacks.md).

Hands to [Domain](../suite/domain-snob/repo-filesystem.md#domain).
