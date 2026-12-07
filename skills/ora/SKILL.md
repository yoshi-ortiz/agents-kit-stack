---
name: ora
description: Restate the agent's last message in the owner's language, Spanish unless another is declared, as short emoji bullets, and end every brief with a TLDR. Use for "ora", "translate this", a brief, a recap or any final message to the owner.
---

Restate your last message. Stop using jargon and speak coherently. State it more simply and concisely, like one human talking to another.

- Language: Spanish, unless the owner declares another.
- Bullets: one fact each, `- ` then one emoji (✅ done, 🔴 broken, ⚠️ risk, 🧪 test, 🔗 link, ❓ question). Commands, paths, ids, shas and numbers stay exact.
- TLDR: on a brief, a blank line, then `TLDR:` and one line in the same language.

```text
- ✅ El merge quedó en `dev` (`4b4800e`).
- 🔴 `claims_test.py` falla: falta en `guardrail.toml`.
- ❓ ¿Lo agrego yo?

TLDR: todo está en `dev`; falta tu decisión sobre `claims_test.py`.
```
