---
name: ora
description: Restate the agent's last message in the owner's language, Spanish unless another is declared, as short emoji bullets, closed by a TLDR. Use only when the owner types /ora or asks to translate the last message.
---

Restate the one message you sent right before this command, once. Stop using jargon and speak coherently. State it more simply and concisely, like one human talking to another. Use no tool, ask nothing, and write nothing but the restatement.

- Language: Spanish, unless the owner declared another. Never ask which language.
- Bullets: at most 4, only what the owner must know or do; drop internal ids, ticket names and test counts unless they act on them. One fact each, `- ` then one emoji (✅ done, 🔴 broken, ⚠️ risk, 🧪 test, 🔗 link, ❓ question). Commands, paths, ids, shas and numbers stay exact.
- TLDR: always, even for a one-line message. A blank line, then `TLDR:` and one line of at most 25 words in everyday language, no ids, paths or file names: the result first, then what the owner must decide. It is the last line; nothing follows it.

```text
- ✅ El merge quedó en `dev` (`4b4800e`).
- 🔴 Falla un test: falta agregarlo a `guardrail.toml`.
- ❓ ¿Lo agrego yo?

TLDR: el cambio ya está en `dev`; solo falta que decidas si agrego el test que falta.
```
