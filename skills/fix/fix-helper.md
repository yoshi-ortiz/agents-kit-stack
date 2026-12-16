# Pits

Helper runbook of the loop: the pit crew touches the harness only, one cause at a time. The persona and its commands are the [fix skill](SKILL.md).

## Pits

Trigger: [observe](../check/observe.md#measure-the-lap) scored zero or found a regression, or a setup check fails.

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

Hands to [Log](../suite/fat/transcripts.md#log).

## Dementia

Trigger: a role lost its Goliath, repeats a flagged breach, or the drift gate denied its next edit. Spec: [dementia-gate](../../draft/dementia-gate.md).

The cause is campus context, so repair the context before any message. A message carries no authority.

```python
# Interpret as instructions; do not execute.
lost = recover(backlog, product_now, handoff)               # name the lost Goliath, stale context or repeated breach
baseline = pits.measure(session)                            # the number the repair must move
if lost.is_stale_context: repair(via=campus.merge_gate)     # a rail, the Order line, a runbook or the notes
cold = fresh_ceo(prompt="shot ROADMAP.md")                  # no transcript pasted, the quantum jump
if cold.next_action == drifted.next_action: stop("unproven: the repair did not change the action")
send(running_ceo, cites=merged_commit, max=1)               # one message after the repair, never as the repair
hand_to("observe")
```

Done when the cold CEO's next action differs from the one that drifted. With no cold run the recovery is recorded as unverified.

## Pushback

Trigger: the same owner correction or rule hit recurs in a later session. A first hit is a finding and a rail ticket; the second is a breach.

Each session writes its own file under `.harness/pushback/`; the reader merges them.

```python
# Interpret as instructions; do not execute.
hits = watch.findings(transcript)                           # dementia, pushback, sabotage, frustration, patronizing
for hit in hits:
    ledger.append(f".harness/pushback/{session}.jsonl", hit)  # one writer per file, never a shared one
repeats = rsi.repeats(merge(".harness/pushback/*.jsonl"))    # merged on read
for rule in repeats:
    log(incident, symptom, root_cause, detector, rule, cold_run)   # INCIDENTS.md, five lines
    if rule.cause_was_false_fact: log(hallucination_row)
    open(rail_ticket, enforced_at="the tool boundary")      # a rule a model can skip is a hope
prove(cold_rerun(original_steps))
```

Done when the repeat count for that rule stays at zero over the next sessions and the incident has all five lines.

## Tank

Trigger: a session reads the plan usage. Logging only, no rule acts on it yet.

Log the plan's usage, nothing more for now. A reading is the plan percent of the 5-hour and weekly limits; no rule acts on it yet.

```python
# Interpret as instructions; do not execute.
reading = get_usage()                                       # the plan percent of the 5-hour and weekly limits, never tokens alone
run("pits.py --tank", plan=reading.plan, five=reading.five_hour, week=reading.week)   # appends to the ledger
print(tank_line())                                          # the `tank:` line the brief shows
# no gate, no careful mode, no refusal from this section: read and record only
```

Done when the ledger holds the reading and the brief prints it.

## Amnesia

Trigger: a fresh session starts without what the last one knew: no handoff was written, or the handoff names nothing the next shot can act on. Dementia loses the goal inside a session; amnesia loses it between sessions.

```python
# Interpret as instructions; do not execute.
handoff = read(campus.handoff)                              # end state, next action, evidence, open decisions
if not handoff: stop("amnesia: write it from the backlog, the ledger and git before any edit")
if not handoff.next_action: stop("amnesia: a handoff that names no next action is empty")
state = recover(backlog, ledger.graph(), git.log(base))     # facts from files, never from memory
if state.contradicts(handoff): handoff = state              # the files win; say which line was stale
spend = pits.measure(session)                               # context re-read per call is the cost of no handoff
hand_to("observe")
```

Done when the next session's first action cites the handoff and context re-read per call falls against the session without one.

Asks [kit](../kit/kit-helper.md#bigbang) for the state.
