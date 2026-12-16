# Context lifecycle: BMAD decides what to build, EGM checks it, GSD decides what the agent sees

Owner ordered this spec 2026-12-16. Sources: [agent engineering knowledge](../knowledge/agent-engineering/index.md). A rule is binding only where the last column names a check.

## One owner per state

| State | Owner |
| --- | --- |
| Owner's words | [requirements](requirements.md) |
| Decisions and design | one spec file in this folder per topic |
| Tickets and status | the roadmap file in `guardrail.toml` |
| What a new session must read | `.bigbang/handoff-<session>.md` |
| Lessons | the facepalm log and its gate |

No `STATE.md` or `CONTEXT.md` is added: each would be a second owner of tickets or decisions.

## The ticket is the spec

From BMAD: a session reads its ticket first and trusts it, so it needs no earlier transcript. Here the spec file holds the design, each of its rows names a ticket and a command, and the ticket carries what that session needs. A ticket is one goal for a fresh session. An assumption is marked as one in the ticket. Only the owner, or a role the owner directs, marks it done.

The activities are not a sequence: a small fix starts at Build.

## Flow

| Step | Rule | Check | Status |
| --- | --- | --- | --- |
| 1 Triage | A small change goes straight to build; other work gets a spec first | none | proposed |
| 2 Review | A Genius with no earlier context reads the spec and its sources; findings go to a file; the owner approves (EGM) | `draft_review.py` covers `.draft.` code only | proposed for specs |
| 3 Slice | Each spec row names a ticket and a command | `determdinistic.py`, `[spec_rows]` | built, not enabled here or on the campus |
| 4 Execute | A Genius is a fresh session, the last level, with an `Eval:` line | `tankgate.py gate`, through `railgate.nesting` (user settings) | enforced |
| 5 Verify | A delivery reads live only with a committed receipt | `guardrail.toml` `[receipts]` | configured |
| 6 Learn | A facepalm counts as learned only with a registered gate | `facepalm.py` | enforced here, not tried live |
| 7 Hand off | Past the context limit, write the handoff and start fresh | the burn guard stops the reply; nothing writes the handoff | partial |
| 8 Resume | A new session loads the handoff at start | none | proposed |
| 9 Drift | The spec is compared with the code, and each difference is settled (EGM) | none | proposed |

## Graph and loops

BMAD, EGM, GSD and ADK are patterns here. No step needs their plugin or library. A check decides each edge; a model works only inside a step.

| Loop | Goes back when | Leaves when |
| --- | --- | --- |
| Review to Triage | a finding changes the spec | the owner approves |
| Verify to Execute | the command fails | the command passes and the receipt is committed |
| Learn to every step | the owner calls a facepalm | a registered gate blocks it |

Every loop is capped by `[loop] max_steps` in `guardrail.toml`; at the cap the role reports instead of retrying. That cap is not checked for these loops yet.

## Roles

| BMAD | Here |
| --- | --- |
| `bmad` Chief of Staff | LAB director or Manager |
| Winston | Architect (the Elephant) |
| Sofia | Architect, when slicing |
| Amelia | Genius |
| Murat | Counselor, or a Genius reviewer (the Goldfish) |

Mary, John, Sally and Sofia are hats of the Architect, not new sessions.

After each delivered Goliath, the roles review it, give a verdict and close it (Learn and adjust).

## Test before adopting steps 7 and 8

Run one ticket twice: in a long session, and in a fresh session with only its handoff. Record waste, Goliath burn and breach in a cooking record. Keep the steps only if the fresh run is better. One pair is weak evidence; say so in the record.
