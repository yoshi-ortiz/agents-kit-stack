# Ora

The **owner** reads the agent's last message in their own language, and every brief closes with a short translated TLDR.
Nothing else is Ora's job. It carries no format, emoji, cadence or lexicon rules of its own, and it replaces the retired
`skills/suite/ora.md` and `ora-es.md`.

## Goal

When won, the owner sees two things and nothing more:

1. **The last message, translated.** The agent's final message of a turn arrives in the owner's native language. Facts,
   identifiers, commands and paths are unchanged; only the prose is translated.
2. **A closing TLDR on briefs.** A brief ends with a TLDR in the owner's language, in `pstack:bro` bullets: plain, one fact
   each, result first.

## Walks

Each walk is one test that must hold, in the form the roadmap uses.

- ORA-1 · entry: a turn's final message in English for an owner whose notes name another language · visible: the same message in that language, with every identifier, command, path and number identical to the source
- ORA-2 · entry: a brief for that owner · visible: it ends with a TLDR in that language, as `bro` bullets, and the bullets carry no fact the brief lacks
- ORA-3 · entry: a message to an owner whose language is English or unnamed · visible: the message is unchanged and carries no TLDR

## Open

Ask the owner once, in the CEO's first brief:

- Where the owner's language is declared (campus notes, `guardrail.toml` or the owner's first message).
- What counts as a brief: a delivery, a blocker, a recap, or any message past a length.
- How long the TLDR may be.
