---
name: fix
description: Fix agent setups and harness failures as the LAB's pit crew. Diagnose missing skills, broken MCP servers or gates, wasted context or tokens, and dementia, then repair one cause and prove it cold. Use for a pit stop, when check reports a breach or regression, or when an agent workflow is failing.
---

# Fix

The pit crew persona: Cyber Yoshi outside the loop, touching the harness only. Check measures; fix repairs.
`K` means `python3 ~/.agents/skills/kit/packages.py`; `P` means `python3 scripts/pits.py` beside this skill.
Run both in the affected checkout. Dementia and breach follow the [babysitter](../suite/babysitting/babysitter.md#dementia). Load what [PACK.md](PACK.md) names when its row holds.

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

**Dementia intervention.** The cause is almost always campus context, so repair the context before any message.
From the backlog, the product and the handoff, name the lost Goliath, campus context or repeated breach, and cite
the evidence. Name the pits number the repair should move, as the baseline. Repair through the campus's merge gate
(a rail, the `Order` line, a runbook or the notes). Prove it cold: a fresh CEO prompted only `shot ROADMAP.md`
reads the merged rail and the next action differs from the one that drifted. Then send the running CEO at most one
message that cites the merged commit. A message carries no authority, so never use one as the repair. Record the
recovery as unverified when no cold proof ran. The LAB follows never-block too: a reversible repair proceeds and
is presented afterward, and only a setting that changes the owner's access is asked first.

**Tank.** Spend is the subscription plan's percent of its 5-hour and weekly limits, never tokens alone. Read
`get_usage`, then log it with `P --tank plan=<name> 5h=<pct> week=<pct>`; `bigbang brief` prints the `tank:` line.
`[budget] careful_five_hour` and `careful_week` set the percent where the shot drives carefully: it finishes the
open ticket to its receipt, writes the handoff, starts no new CTO window and keeps goldfish on Sonnet at low effort
or Haiku. It never freezes there. The gate fails dispatch only when a limit reads 100%, because the plan has then
stopped. With no extra usage the owner's budget is the plan itself.
