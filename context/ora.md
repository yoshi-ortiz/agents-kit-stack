# Ora

The **owner** reads the agent's last message restated in their own language, as short emoji bullets in the plain `bro` register,
and every brief closes, after a blank line, with a translated TLDR. Nothing else is Ora's job: no cadence, no lexicon, no role rules. The skill
is [skills/ora](../skills/ora/SKILL.md); it replaces the retired `skills/suite/ora.md` and `ora-es.md`.

## Goal

When won, the owner sees two things and nothing more:

1. **The last message, restated.** The agent's final message of a turn arrives in the owner's native language, as
   emoji bullets, one fact each. Facts, identifiers, commands and paths are unchanged; only the prose is translated.
2. **A closing TLDR on briefs.** A brief ends with a TLDR in the owner's language: one line, saying only what the bullets say.

## Walks

Each walk is one test that must hold, in the form the roadmap uses.

- ORA-1 · entry: a turn's final message in English for an owner whose notes name another language · visible: the same message in that language, with every identifier, command, path and number identical to the source
- ORA-2 · entry: a brief for that owner · visible: it ends with a one-line TLDR in that language that carries no fact the bullets lack
- ORA-3 · entry: a message to an owner whose language is English or unnamed · visible: the message is unchanged and carries no TLDR

## Open

Ask the owner once, in the CEO's first brief:

- Where the owner's language is declared (campus notes, `guardrail.toml` or the owner's first message).
- What counts as a brief: a delivery, a blocker, a recap, or any message past a length.
- How long the TLDR may be.
