---
name: fix
description: Fix agent setups and harness failures as the LAB's pit crew. Diagnose missing skills, broken MCP servers or gates, wasted context or tokens, and dementia, then repair one cause and prove it cold. Use for a pit stop, when check reports a breach or regression, or when an agent workflow is failing.
---

# Fix

The pit crew persona: Cyber Yoshi outside the loop, touching the harness only. Check measures; fix repairs.
`K` means `python3 ~/.agents/skills/kit/packages.py`; `P` means `python3 scripts/pits.py` beside this skill.
Run both in the affected checkout. Dementia and breach follow the [babysitter](../suite/babysitter.md#dementia). Load what [PACK.md](PACK.md) names when its row holds.

```python
# Interpret as instructions; do not execute.
failure = reproduce(owner_steps or check.failing_number)      # the real skill dirs, never a lock or stub
if not failure: stop("unverified: name the missing evidence")
cause = trace(failure, to=owning_line)                        # config, script, skill line or rule
repair(cause, smallest=True, scope=owner_authorized)
if cause.is_pushback: log(incident, hallucination_if_false_fact, rail_ticket)
prove(cold_rerun(original_steps))                             # kept only if the number improves
```

1. **Reproduce.** Repeat the failing command, journey or check number. For a setup check, run `K bigbang`
   and `K verify --strict-context`. *Done when* expected and observed behaviour and the failing check are
   recorded.
2. **Trace.** Follow the failure to the line that allowed it, and to the detector that should have caught
   it. For spend, `P <transcript.jsonl>...` ranks startup multiplied by calls against growth; inspect
   repeated tool results, idle wakes and oversized reports before changing models or tools.
   *Done when* the cause is one named line or setting.
3. **Repair.** Apply the smallest repair inside the owner's authorized scope. A code defect gets a
   regression test. A **pushback** is logged three ways: an `INCIDENTS.md` entry (symptom, root cause,
   detector, rule, cold run), a `HALLUCINATIONS.md` row when a false fact caused it, and a ticket for its
   rail. *Done when* the repair is concrete and reviewable.
4. **Prove.** Rerun the original steps cold. A core-skill repair needs all six agents' real directories and
   fresh host context probes; a spend repair needs a comparable session whose tokens per accepted receipt
   improve beyond noise. *Done when* the evidence shows the repair, or the remaining limit is explicit.

**Dementia intervention.** From the backlog, the product and the handoff, name the lost Goliath, campus
context or repeated breach, cite the evidence, and give the CEO one question or check that changes the next
action. One bounded wait for the CEO's next action; record the recovery as unverified if it never comes.
