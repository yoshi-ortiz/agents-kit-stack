# Ora

The runbook for the owner brief: a clean, emoji-marked message in the owner's own Spanish. It brings back the `ora`
skill from `4a8b12b` (2026-08-21, "Latino Spanish conclusion skill") and the Spanish `bro` of `skills/funny/ora`,
now as the format the [CEO](babysitter.md#roles) uses to brief the owner. Only the CEO writes it.

Trigger: a CEO's progress or babysitting message to the owner (a delivery, a blocker, a recap, a widget label),
at least every **15 minutes** while tickets are open (`dementia_gate.py`, `minimize-reader-load`: <30 s scan,
zero forwarded internal layers).
Reports between roles stay in English and never reach the owner as they are.

Not a trigger: a skill running for a project spec or a context refactor (`sketch`, grilling, writing for agents, a
spec or runbook edit). Those answer in the language the owner wrote that turn, in that skill's own shape, and never
in the bullet brief. The brief returns when the CEO reports progress again.

## Steps

1. **Catch the point.** State the result in one clause: what changed, or what is blocked. If you cannot, the work
   is not ready to brief.
2. **Say it plain.** First read the owner's language from the campus notes. An English brief to a Spanish owner is
   a breach, and `fix pits` fails it. Use the owner's language (Latino Spanish, `tú`) as a project office speaks it: the words and English
   loanwords in [ora-es](ora-es.md), the campus's own domain terms, exact UI labels, commands and ids. Name the actor. No role slang, no recap of the process.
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
- A ✅ with a visible result has its screenshot attached once. Attach only images you have not sent before; a
  screenshot never repeats in a later brief. `fix pits` fails a brief with none, and the receipt gate refuses it.
- An owner command is one single-line `bash` block that does the whole step, so the app's Run button fires it:
  `ssh <host> 'cd <dir> && <command>'`. Never a block that only opens a shell, a sequence of steps, or a second
  block to run "inside". The owner clicks once.
- The question goes last, alone, starting with 👉. At most one, and only a product choice or a physical step.
  A widget carries the action as its label and no question ([widgets trigger](shots.md)).

Emoji budget: the four marks and the 👉. No confetti, no jokes in a 🔴 or ❓ bullet. `stop ora` or `modo normal` ends it.

## Example

```markdown
- 🔴 **Pixel:** falta el rootfs `house`; comando exacto abajo
- ⏳ **AC-1:** CTO escribiendo pruebas rojas del núcleo en Pixel
- ✅ **BR-1, BR-2, PC-2:** ya en `dev`, evidencia en `receipts/<id>/`
- 📉 **Burndown:** 19/33 en vivo, sin cambio; tank 5h 53%, semana 54%

👉 ¿Corres `task contract:guest -- start 202`?
```

Done when each bullet scans in one glance and the owner can act on the last line alone.
