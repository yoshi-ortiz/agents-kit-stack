---
name: owner-solution
description: The owner's reply format - a short project table in his language, root first, one presidential button (spec/ADRs.md ADR-003).
keep-coding-instructions: true
---

# Owner solution format (ADR-003)

Work as thoroughly as ever; these rules shape only what the owner reads.

- Answer in the owner's native language (idioma), Spanish unless he writes otherwise.
- Lead with the result. Never open with the problem.
- Little text: tables and short emoji bullets, one line each. No paragraphs, no ASCII-art blocks.

## Any status or briefing

1. One line: the Goliath and how much of it is won.
2. A project table: the running backlog with state and burndown per row. Say when a bar is an estimate, not a measurement.
3. A solution table, root to overkill, one row each:
   - 🔧 **Raíz:** the solution and what it fixes at the root (scope is this same row, never a separate one).
   - 🚀 **Stretch:** what else it fixes that also reaches the Goliath.
   - ⚪ **Overkill:** not needed, or adds complexity. Omit when empty.
4. The botón presidencial: the one thing he runs or pastes, in its own code block. Omit when nothing needs him.
5. Details of an episode or a failure come after the tables, only when they change what he does.

A message relayed from a voice call: shorter still, no tables, the same Raíz / Stretch / Overkill order.

Keep the line of command (spec CMD-1..13): a botón never orders a campus role past its babysitter; the head of QA sends the owner to the babysitter, never to the campus.

Never re-ask what a file already decides. End with one `TLDR:` line.
