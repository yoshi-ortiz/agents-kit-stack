# Runbook map

Which runbook runs which. Four families, never mixed: cooking, auto-healing, the quantum jump, babysitting. Every row cites the file it was read from; the verdict column names who decides, not who runs.
The glossary has no "Self-healing" entry (checked in `GLOSSARY.md`); auto-healing here is the **Facepalm** chain: logged, gate registered, learned.

```csv
name,                 kind,       trigger,                                              what it runs,                                                             owner of the verdict,                                    file
cook.py,              cooking,    a gate or method change to keep,                      same real cases on OLD and NEW; kept|reverted|inconclusive,               cook.py prints it; cooking.py enforces,                  skills/fix/scripts/cook.py
cooking.py,           cooking,    pre-commit or --range on a method file,               fails a method commit with no valid record in .harness/evals/cooking/,    the record's Verdict line,                               skills/fix/scripts/cooking.py
Cooking (runbook),    cooking,    changing a shared method or step skill,               baseline episode vs change episode; revert on breach or more burn,        babysitter Cooking section,                              skills/suite/babysitting/babysitter.md
facepalm.py,  healing,  owner types FACEPALM or interrupts,  logs per session; learn gives the gate; count lists mistakes with no gate,  a registered gate (coverage.py gates) blocking it,  skills/fix/scripts/facepalm.py
heal_land.py,         healing,    a staged fix is ready to land,                        a valid branch name then one commit per channel suffix,                   versiongate,                                             skills/fix/scripts/heal_land.py
hookcheck.py,         healing,    SessionStart,                                         prints how many gates are live in this folder; never blocks,              none: a signal only,                                     skills/fix/scripts/hookcheck.py
register_hooks.py,    healing,    gates missing from .claude/settings.json,             --write adds the hooks; --probe fires each gate on a synthetic event,     its own exit code,                                       skills/fix/scripts/register_hooks.py
jump.py,  jump,  a stalled chain with open tickets,  one line none|wait|heal|jump|breach|stranded; jump replaces a stalled CEO,  the campus CTO that runs it; never the LAB,  skills/fix/scripts/jump.py
watch.py,  babysit,  jump.py --agent NAME --transcript FILE,  reads a saved transcript: dementia pushback sabotage frustration patronizing,  none: it prints; the LAB decides with jump.py,  skills/fix/scripts/watch.py
babysitgate.py,       babysit,    PreToolUse on SendMessage or send_message,            refuses a 200+ char coaching message with no request for an echo,         the hook itself (exit 2),                                skills/fix/scripts/babysitgate.py
```

not cooking, healing: **Cooking** keeps a change on a better reward on the same episode; a facepalm becomes learned only when a gate blocks it (**Facepalm**).
not healing, the jump: **Facepalm** logs a mistake the owner names and ends in a registered **Gate**; the **Quantum jump cure** replaces a session with dementia, it does not log or gate anything.
not cooking, the jump: **Cooking** compares two versions of a method; the **Quantum jump cure** acts on one stalled session, run by the campus CTO with `jump.py`.
not babysitting, the jump: `watch.py` only reports; `jump.py` decides, and heals the running session in place before it jumps (**Quantum jump cure**).
