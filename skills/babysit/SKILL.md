---
name: babysit
description: Entry point for behavioral fixes. Coach a running session or cold shot an exec when an agent patronizes, loses the goal (dementia), repeats a mistake (pushback), asks again for an approval, skips the receipt or under delivers. Use for babysit, coach, cold shot, facepalm.
---

# Babysit

What a campus imports: [the campus model](MODEL.md). The behavioral model every role runs on: [skills/suite/babysitting/babysitter.md](../suite/babysitting/babysitter.md). Read it first: Roles, Lap gate, Rules, Coach an EXEC. The Super Human's words are the spec.

0. **Rail the campus first.** `python3 skills/fix/scripts/campus_rail.py <campus>` prints who leads it (the Manager on a root campus, the Architect on a nested one), writes the patch the campus owner applies, and lists the LAB's link commands; `rail_check.py <campus>` must read four ok lines.
1. **Name the failure from his words.** Read the running session's transcript and the Super Human's last messages. Quote what he said. A complaint is his, never a phrase of the agent.
2. **Pick the move.**
   - **Codex desktop launch or recovery:** before starting a named campus role, read [the Codex desktop shot route](../suite/fat/shots.md#on-codex-desktop). A request to see, open or steer roles as project chats uses the app thread tools. If the owner only sees the parent, check the project thread list before reporting a launch or retrying. An internal agent completion does not prove a project chat exists.
   - **Coach a running session:** one message to the campus lead (the Manager on the root campus, the Architect on a nested one), built with `python3 skills/fix/scripts/coachmsg.py build GOAL CHANGED SOURCE CHECK <lead>`: the goal, what changed, its source (a file or sha it can open), the deciding check (a command it can run). Nested agents follow 98% of these notes (480 of 491). The 11 they declined all tried to spend the Super Human's authority through a relay: a commit, a power or safety attestation, lifting a budget stop, changing the goal or role. Never relay those: he types them in that session, or the Manager asks him once.
   - **Cold shot:** a fresh session with only `shot ROADMAP.md`; compare its first action with the one that drifted. The LAB never starts it as its own nested session (a Manager is never nested under the LAB): the Super Human opens it top-level in the campus folder.
   - **Repair:** a line in a runbook, rail or script that let it happen: hand to [skills/fix/SKILL.md](../fix/SKILL.md) (pits, dementia, pushback, amnesia, tank).
3. **Measure before and after.** `python3 skills/fix/scripts/complaint_rate.py --since <date>`, `python3 skills/fix/scripts/performance.py`, `python3 skills/fix/scripts/grantgate.py replay <transcript>`. A change that does not move a number is not kept.
4. **Log the facepalm.** `python3 skills/fix/scripts/facepalm.py log <session> "what happened" <rule>`; the same rule twice is a breach, fixed at the tool boundary.
5. **Deliver the artifact asked for, in chat, then stop.** No recap about his state, no asking again for what he granted.
