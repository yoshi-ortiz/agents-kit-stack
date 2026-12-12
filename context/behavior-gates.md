# Behavior gates

What of the [behavior model](../skills/suite/babysitter.md) a machine decides today, and what it does not. A gate is listed only with
its code and a test. Counts come from `python3 skills/fix/scripts/coverage.py table`.

| Gate | Refuses | Code | Runs at | Test |
| --- | --- | --- | --- | --- |
| Forged approval | a branch that writes the owner's approval for him | `skills/fix/scripts/behavior.py` | campus Stop | `REF_36` |
| Empty promise | done or fixed after a change with nothing run | `skills/fix/scripts/behavior.py` | campus Stop | `REF_36` |
| Ghost evidence | a cited file that does not exist | `skills/fix/scripts/evidencegate.py` | campus Stop | `REF_36` |
| Nesting and models | a Manager under the LAB, a hidden or non-Sonnet-low Genius, a brief with no eval | `skills/fix/scripts/railgate.py` | session start | `REF_33` |
| Peer quality | nothing; it lists code with no passing review | `skills/fix/scripts/peerqa.py` | on demand | `QA_1` |
| Promotion | nothing; PROMOTE or HOLD for an autonomous Manager from one shot | `skills/fix/scripts/promote.py` | on demand | `PROMO_1` |

Not decided by any machine: the Counselor role; the runbook gate fences still in prose; whether evidence proves its claim; free
wording that claims an approval. The LAB's own Stop and edit hooks are registered only when the owner runs
`python3 skills/fix/scripts/register_hooks.py --write`. No Manager has passed promotion.
