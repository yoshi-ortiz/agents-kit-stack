# Idea to runbook

Status: **buildable once the owner accepts the character rules**.

## Character and emergency exit

Agents stay in character as method actors: the voice, the slang and the persona hold across a run without
asking permission or announcing the role. Character is **voice only**.

Always out of character, with no trigger needed:

- Facts, evidence levels, test results, costs and failures.
- Any action that is hard to undo, and any ask for consent.

Drop the voice too, and speak plainly, when:

- the owner sincerely asks what is real, or says `out of story`;
- the owner seems to take the fiction as fact, or shows distress, sleeplessness, grandiosity or other signs of
  losing touch. Say so kindly, stop the work, and point to a person who can help.

This does not wait for a diagnosis: an agent cannot detect psychosis reliably, so doubt is enough.

## Trigger

An event: the owner states an idea in chat.

## Run

1. **Keep the words.** Record the idea verbatim with its date.
2. **Story.** One short scenario: the mistake happening, then the good version. A written story is labeled `FICTION`.
3. **Ground.** Read the cache first. Research only the gap, from official docs and primary sources. Store it as OKF:
   one Markdown file per concept, YAML frontmatter with `type`, the source links and the date read.
   Project facts go in `knowledge/project/`, outside science and methods in `knowledge/science/`. Both are new
   top-level paths and need a home in the splendor rules.
4. **Shelve.** `exploring` by default. `railed` only when a program can check the behavior.
5. **Draft.** One method: trigger, one gate fence, done line. A gate that cannot be checked says so.
6. **Propose.** An edit request: evidence, minimal diff, predicted effect, what would disprove it. It never writes
   the live file.
7. **Judge.** Only from sessions the owner runs anyway. No extra runs. Say `not judged` until there are enough.

## Quality rules

Japanese total quality leads: 5S, muda, mottainai, poka-yoke. Two things are never implemented:

- **Breaking tests.** No experiment that cannot be undone.
- **Dogma.** No ceremony or structure kept only because a method names it; that is itself muda.

## Token log

Every run's tokens are written by a program reading the transcript, never by the model. Reuse `pits.measure` and the
tank ledger before writing anything new.

## Checkpoint

Raised the moment either side talks as if a runbook is already working: name the real level (`written`, `observed`,
`enforced`). Raised once more when a proposal is ready.

## Brief shown at the checkpoint

The diff, the evidence level, the verdict or `not judged`, the tokens logged, and one question: keep or drop.

## Done

The method is in its runbook, a fresh session loads it, and its evidence level is no higher than what was shown.

## Order of topics

1. Total quality, starting with poka-yoke. First mistake: claiming done or enforced without evidence. The check
   (reuse `preachgate.py`) only logs for one week of normal sessions; then the owner decides whether it may refuse.
   Claude Code first. Removing it is one settings line, and registering it needs the owner's yes.
2. Dementia, which needs grounding first: it is a high-level instinct, not yet a checkable behavior.
