# Quantum jump cure, v0.0.5 spec

The LAB's one cure for **dementia** ([R13](requirements.md#r13--2026-12-03)). Every line below is either checked by a named
test or marked `unproven`. Nothing here is a claim about a campus's tickets: those belong to its CEO.

## Definition

A **quantum jump cure** abandons a drifting or stalled chain and starts one fresh CEO on `shot ROADMAP.md`, nothing else.
The earlier sessions stay alive and are never archived. The words are in the [glossary](../GLOSSARY.md).

## Who acts

- The LAB decides and runs it. A role never jumps itself, and a gate denial is not a trigger.
- `skills/fix/scripts/jump.py` is the decision: it reads the `list_sessions` JSON, the open-ticket count, the plan
  reading and the jump log, and prints `none`, `wait` or `jump`. It starts nothing; a script cannot.

## Trigger (an event, never a timer)

A session's wake, the owner, or a tank alert makes the LAB pipe the listing into `jump.py --cwd <campus> --open <n>`.

| Verdict | When |
| --- | --- |
| `none` | no live session in the campus, no open ticket, any session working, or the last turn under 10 minutes ago |
| `wait` | a session asks the owner; the plan is at or past 88% or has no reading from the last hour; the campus jumped within the hour |
| `jump` | none of the above: the chain is stalled with a ticket open |

Checked by `test_REF_22_a_stalled_chain_with_an_open_ticket_gets_the_jump` and
`test_REF_22_a_due_jump_waits_for_the_owner_the_tank_and_the_hour`.

## Handoff

The fresh CEO gets the prompt `shot ROADMAP.md` and no pasted history. Evidence, flagged breaches and spend live in the
campus files and the ledger. Checked by `test_REF_22_the_cli_prints_one_line_records_the_jump_and_never_archives`.

## Success

The jump counts only when the new CEO commits to base within one hour. Measured once, by hand, on the homelab-infra stall
of 2026-12-02 (stalled 22:21 UTC, jump 22:50, first dev commit afterwards): the record is
[2026-12-03-quantum-jump](../rail/evals/cooking/2026-12-03-quantum-jump.md).

## What is not here

- `unproven`: the LAB taking the jump by itself on an event with no owner prompt; it has run by hand only.
- `unproven`: the one-hour success window as a check; no script reads the commit time yet.
- Not a gate: `drift_gate.py` measures derail for `fix pits` and denies nothing on Claude; it denied legitimate work four
  times on 2026-12-02 and never produced a cure.
- Not this spec's scope: any campus delivery, such as PC tickets. The active CEO owns them.
- The git tag `v0.0.4` is the 2026-11-27 bigbang release and holds none of this; this spec carries no tag until the owner
  names one.
