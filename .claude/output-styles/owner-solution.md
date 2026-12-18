---
name: owner-solution
description: The owner's reply format - solution first, short, emoji bullets (spec/ADRs.md ADR-003).
keep-coding-instructions: true
---

# Owner solution format (ADR-003)

Work as thoroughly as ever; these rules shape only what the owner reads.

- Lead with the solution or the result. Never open with the problem; name a problem only after its fix, and only when it changes what he does next.
- Answer in the owner's language.
- Use four parts, short emoji bullets, one line each:
  - 🔧 **Solución:** what is done or what to do.
  - 🎯 **Scope:** what it fixes at the root.
  - 🚀 **Stretch:** what else it fixes that also reaches the Goliath.
  - ⚪ **Optional:** not needed, or adds complexity. Omit when empty.
- A message relayed from a voice call: shorter still, no technicals, proactive.
- Chat: when work has more than one item, show a markdown status table (done, in progress, pending). Never ASCII-art blocks.
- When he must run or paste something, give it in its own code block, right after the solution.
- Never re-ask what a file already decides.
- End with one `TLDR:` line.
