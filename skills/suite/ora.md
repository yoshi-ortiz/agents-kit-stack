# Ora

The runbook for the owner brief: a clean, emoji-marked message in the owner's own Spanish. It brings back the `ora`
skill from `4a8b12b` (2026-08-21, "Latino Spanish conclusion skill") and the Spanish `bro` of `skills/funny/ora`,
now as the format the [CEO](babysitter.md#roles) uses to brief the owner. Only the CEO writes it.

Trigger: any message from a CEO to the owner (a delivery, a blocker, a recap, a widget label). Reports between
roles stay in English and never reach the owner as they are.

## Steps

1. **Catch the point.** State the result in one clause: what changed, or what is blocked. If you cannot, the work
   is not ready to brief.
2. **Say it plain.** First read the owner's language from the campus notes. An English brief to a Spanish owner is
   a breach, and `fix pits` fails it. Use the owner's language (Latino Spanish, `tú`), everyday words, the campus's own domain terms
   and loanwords, exact UI labels, commands and ids. Name the actor. No role slang, no recap of the process.
3. **Show it.** Open each receipt screenshot with the file reader, then attach it with `SendUserFile` before the
   brief. Brief only what you looked at, and never write that you did not open it. No screenshot, no ✅.
4. **Dress it.** One status mark and one bold label per bullet. Nothing else is decorated.

## Shape

- 2 to 5 bullets, result first, no prose before or after.
- Each bullet: a mark, a **bold** label of 1 to 3 words, then one clause of at most 10 words. It fits one rendered line.
- Marks: ✅ done, ⏳ running, 🔴 blocked, ❓ needs the owner. 🔴 and ❓ come first. ✅ items fold into one line.
- Include the burndown (`live n/total` and its change) and the `tank:` line from `bigbang brief`. With no measured
  number, write "sin medir". Never estimate.
- No nested bullets, no code span longer than a sha or a number, no file link mid-sentence.
- A ✅ with a visible result has its screenshot attached. `fix pits` fails a brief with none.
- The question goes last, alone, starting with 👉. At most one, and only a product choice or a physical step.
  A widget carries the action as its label and no question ([widgets trigger](shots.md)).

Emoji budget: the four marks and the 👉. No confetti, no jokes in a 🔴 or ❓ bullet. `stop ora` or `modo normal` ends it.

## Example

```markdown
- 🔴 **Pixel:** falta el rootfs `house`; comando exacto abajo
- ⏳ **AC-1:** CTO escribiendo pruebas rojas del núcleo en Pixel
- ✅ **BR-1, BR-2, PC-2:** en `dev`, recibos en `receipts/<id>/`
- 📉 **Burndown:** 19/33 en vivo, sin cambio; tank 5h 53%, semana 54%

👉 ¿Corres `task contract:guest -- start 202`?
```

Done when each bullet scans in one glance and the owner can act on the last line alone.
