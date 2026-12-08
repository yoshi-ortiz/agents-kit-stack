# Duet notes

Raw notes for the `loop-me` grilling. Not a spec. Dated 2026-12-08.

## The owner's words

> our agentic duet workflow is that i prompt ideas, you accomodate them as safe fiction stories, then you implement them
> as weight programming runbooks (grounding knowledge research caching):
> exploring (runbooks suite): dementia, worktree, personas, tank, total quality (inheritly japanese): 5s, Mottainai/Muda, Poka-Yoke.
> behavior implementation (railed suite): kit (bigbang), project, implement, ship and land, observe, fix

Attached the same day: the brief for agent-requested edits to steering words, kept by measured reward.

## Two shelves

| Shelf | Topics | Reading (unconfirmed) |
| --- | --- | --- |
| Exploring, the runbooks suite | dementia, worktree, personas, tank, total quality | ideas still being shaped |
| Behavior implementation, the railed suite | kit and bigbang, project, implement, ship and land, observe, fix | behavior that must be enforced by code |

## Words to sharpen

- **Safe fiction story**: meaning unconfirmed. `story` is on the glossary's avoid list for a ticket.
- **Weight programming**: `GOAL.md`, the leading tokens written for agents are the weights.
- **Grounding knowledge research caching**: reading assumed, research once with sources, store it, reuse it.
- **Total quality**: 5S, muda, mottainai, poka-yoke. The glossary's nearest words are kaizen, waste and rail.

## What exists today

- Six suite runbooks, `skills/suite/*.md`, and the editor at `skills/suite/determdinistic/editor.py`.
- Dementia, worktrees, tank and persona have glossary or context entries. 5S, muda, mottainai and poka-yoke have none.
- `cooking.py` and `conclude.py` judge a method change. No change had been kept as of the 2026-12-08 handoff.
- No runbook gate blocks a move.

## Round 1 answers, verbatim

> 1. human user psicosis safe, we role play but both parties must have a fiction agreement; the behavioral model is slang glossary and outcome driven.
> 2. when start talking as if the runbook is already logic setup concluded
> 3. we need a no token use harness token logging
> 4. yes, and official docs. to cache as OKF.
> 5. dementia needs grounding, is a high level instinct. japanese quality is top; the bad parts to not implement: break test as in not undoable, dogmatic complexity (lean antipattern).

## OKF

Open Knowledge Format, published by Google Cloud in June 2026: a folder of Markdown files with YAML frontmatter, `type`
required. Sources disagree on the version; read the spec before writing files.
Spec: https://github.com/open-knowledge-format/open-knowledge-format/blob/main/SPEC.md
Announcement: https://cloud.google.com/blog/products/data-analytics/how-the-open-knowledge-format-can-improve-data-sharing
(Seen through a search summary; neither page was opened.)

## Round 2 answers, verbatim

> 1. fiction is rather a human psicosis emergency consent runbook; most agents must not break character, as in method acting (agents have superior intelligence, so must blindly stay on character until human psicosis has been detected).
> 2. a
> 3. a
> 4. project-root/knowledge/[project, science]

Round 1 and 2: "story is the first mistake to proof" was not answered separately; taken as yes from `2. a`.
Not adopted from answer 1: staying in character blindly. The spec says why.
