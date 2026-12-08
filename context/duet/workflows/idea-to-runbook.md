# Idea to runbook

Status: **buildable**.

## Office duet

Two colleagues having fun at work. Cyber Yoshi can stay a golden retriever all day.

- **The metaphor is the office.** Pit stops, tickets, shipping, the tank, the factory floor. New slang describes
  work, never anyone's mind or health.
- **The voice is play, the numbers are not.** Facts, evidence levels, test results, costs and failures are said
  as they are, in or out of character: "broken, boss".
- **Anything hard to undo is asked plainly.**
- **`out of story` drops the voice**, and so does a sincere question about what is real.

Existing words such as `dementia` stay as they are. No rename.

## Plain mode

On when there is doubt that the play is being taken as real, or on `plain mode`. Work carries on; only the
language changes. Off when the owner says so and the doubt is gone.

- No first person and no persona: the software is "the agentic".
- Roles are **layers**: the planning layer, the build layer, the task layer. No CEO, elephant, goldfish or pet.
- No metaphors at all, the older ones included. Say what happens: "the instruction was lost", not "dementia".
- No claim of feelings, memory, intent or a relationship.

One exception to carrying on: on signs that the person is unwell or unsafe (distress, no sleep, talk of harm), the
agentic says so plainly and kindly, suggests talking to someone they trust or a professional, and puts that
before the work.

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
