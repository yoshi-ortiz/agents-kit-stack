# Goal

Run once, cured for life. One `bigbang` run puts a checkout on the rail; from then on **check** and **fix** keep every agent
on it, on every host, and the owner never steers the same thing twice. Pillars, parts and reward: [SPEC.md](SPEC.md).

## Cured

A campus is **cured** while no antipattern reaches the owner. [Nine classes](context/antipatterns.md) are judged as a trend
over the last `[cured] window` sessions (declared in `guardrail.toml`), by the gate and never by the agent's own word. Owner
as hands and owner as janitor read zero; the rest hold flat or fall. An antipattern is closed when it has a detector, a rule
in the leading tokens and a cold run that shows the behavior changed.

## Flow

Every campus runs the same steps, one skill each: `kit` (every agent in `PACK.md` has the harness core, the catalog and its
domain manifests) → `project` → `implement` → `ship-and-land` → `observe` → repeat, with `fix` as the pit crew (the old names `sketch`, `build`, `ship` and `check` retire at the pending hard cut, [spec](context/prompts-ontology.md#flow)). A step is done when its
`SKILL.md` says so: a seen prototype, a green test and a committed receipt, a landed ticket, a ledger row.

## Loops

1. **Context engineering.** The leading tokens written for agents are the weights: the `AGENTS.md` digest, skill
   descriptions and `SKILL.md` openings. [Leading words](context/leading-words.csv) anchor them, pointers branch, each
   meaning has one source.
2. **Pits and kaizen.** The reward is the computed verdict of an episode; a method edit is kept when it beats the previous row
   and reverted when it does not. Check measures every session end or park; fix repairs one cause and proves it cold. Owner-owned
   files change only on the owner's words with an `Owner-Approved` trailer.
3. **Guards.** A flat session stops or hands off at the owner's `[budget]`. A session ends tidy: every path has a home, and
   every agent worktree is railed, merged into base or pruned with a reason, never stranded.

## Invariants

- **Verbatim and instinct.** The owner's words stay [verbatim](context/requirements.md), dated and append-only: the trace.
  The agent leads with its [grounded instinct](context/instinct.md), which names its sources and yields to evidence.
- **Domain manifests.** Each campus declares its domains and their MCP servers in `guardrail.toml` and `PACK.md`; bigbang
  proposes the layout from them once and the owner approves it once.
- **Parity.** Every agent in `PACK.md` gets the harness core and the catalog; an agent not yet measured reads `unmeasured`.

## Measures

Four trends per campus, thresholds in `guardrail.toml`: dementia events, the flat-session share of tokens, tokens per
accepted receipt, and startup shot size. Status of every part lives in [TODO.md](TODO.md), never here.

## Scope

The suite is self-contained: outside evals and token tools have no part in it. Campus products live in their own roadmaps.
Delivery authority sits with each campus CEO. Model weights stay with the vendor.
