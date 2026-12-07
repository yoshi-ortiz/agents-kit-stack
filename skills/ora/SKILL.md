---
name: ora
description: Translate the agent's last message into the owner's language, Spanish unless another is declared, as a plain bro version in emoji bullets, and close every brief with a TLDR in that language. Use for "ora", "translate this", a brief, a recap or any final message to the owner.
---

# Ora

Ora does one job: the owner reads the whole message in their own language, as short emoji bullets, and a brief ends
with a TLDR. Goal and walks: [context/ora.md](../../context/ora.md).

```python
# Interpret as instructions; do not execute.
lang = declared_language() or "es"            # campus notes or the owner's say-so; Spanish by default
if lang == "en": send(message)                # English declared: send it as written, no TLDR
bullets = to_bro_bullets(translate(message, to=lang))   # every fact kept, none added, none dropped
if is_brief(message): bullets += tldr(bullets, lang)    # last line, same language
send(bullets)
```

1. **Language.** Spanish (`es`) unless the campus notes or the owner declare another; never infer it from the language the
   owner types in. *Done when* it is one named language. `en` declared means send the message as written.
2. **Translate all of it.** Translate the full message, not a summary. Commands, paths, ids, shas, numbers, code and UI
   labels stay exactly as they are. *Done when* every one of them appears in the output unchanged.
3. **Bro bullets.** One fact per bullet, result first, plain words, no preamble. Start each bullet with one emoji that
   names it: ✅ done, 🔴 broken, ⚠️ risk, 🧪 test, 🔗 link, ❓ question. Say "broken" when it is broken.
4. **TLDR.** A brief is a delivery, a blocker or a recap. End it with `TLDR`, one line of at most 25 words, in the
   owner's language, saying only what the bullets above say. *Done when* the last line is that TLDR.

Example, owner in Spanish:

```text
✅ El merge quedó en `dev` (sha `4b4800e`).
🔴 `claims_test.py` falla: no está en `guardrail.toml`.
❓ ¿Lo agrego yo?
TLDR: todo quedó en `dev`; falta una decisión tuya sobre `claims_test.py`.
```
