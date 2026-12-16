# Facepalm learning loop

Owner approved 2026-12-16 ("Yes, build it").

| Part | Spec | Enforced by |
| --- | --- | --- |
| Trigger | The owner types FACEPALM, or interrupts a run | `facepalm.py hook` (UserPromptSubmit) |
| Work | The LAB director writes a failing test and a registered gate, without asking | `facepalm.py stop` holds the reply once |
| Learned | A registered gate blocks the mistake; a written rule alone does not count | `facepalm.py count`, `learn` |
| Checkpoint | One brief: what derailed, the gate, its test | not enforced |

Not machine-checked: that the test fails on the real transcript. Not covered: campus sessions, which do not load this checkout's hooks.
