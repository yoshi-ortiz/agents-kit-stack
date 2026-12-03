# Spec: the LAB

This repo is the LAB campus: the harness every classmate's project (a **campus**) runs on, so no campus
waits on outside evals or token tools. Words are in [GLOSSARY.md](GLOSSARY.md); the behaviour every role
runs is the [babysitter](skills/suite/babysitter.md).

## Pillars

Every rule, method and detector here serves one pillar or is deleted.

```csv
pillar,promise,measured as,read by
waste,zero tolerance for tokens that move no Goliath,input tokens per accepted receipt,check (pits)
Goliath burndown,owner goals won by substantial receipted results,Goliaths won and live tickets over totals,check (ORM)
```

**Splendor** is how a win looks when it lands: a neat checkout, plain words, held safety gates and the
owner's stars. Its gate and the nine [antipatterns](context/antipatterns.md) are checks that feed a pillar,
never peers of one.

## Reward and kaizen

```python
# Interpret as instructions; do not execute.
if episode.breach in ("owner as hands", "owner as janitor", "false green"): reward = 0
else: reward = (episode.goliath_burn, -episode.waste)         # ordered, never a weighted blend
keep(method_edit) if reward > ledger.previous(campus) else revert(method_edit)
```

An **episode** is one cold run of the loop on a **fixture**: a real campus frozen at a pinned commit in a
throwaway worktree, with scripted owner turns, under `[tanks]` budget. The trainable layer is the leading
tokens only: the `AGENTS.md` digest, skill descriptions and `SKILL.md` openings. Code and the glossary hold
still during an episode, so a change in reward is pinned on a context edit. `determdinistic context` tests
that layer on every commit: leading words in their windows, every indexed file reached from `AGENTS.md`.

## Parts

```csv
part,owns
skills/sketch|build|ship|check,"the flow: one step per skill, core runbook in SKILL.md, loads in PACK.md"
skills/kit,"persona: the catalog, agents, domains, MCP servers, verify; bigbang's CLI"
skills/fix,"persona: the pit crew; diagnosis, repair, dementia intervention"
skills/suite/determdinistic,"the ORM: Markdown audit, the many-to-many ticket index, context tests"
skills/suite,"disciplines: runbooks of reciPYs methods, linked from steps, never published as skills"
rail,"tanks (fixtures, prompts, oracles) and evals (receipts, cold runs, cooking)"
```

The [Codex and ChatGPT compatibility spec](skills/kit/specs/agents.md#codex-and-chatgpt-compatibility)
defines how Kit shares skills across OpenAI surfaces and what each surface must prove.

## Campus autonomy

The LAB ships a schema, not a backlog format. Each campus declares in its `guardrail.toml` where its
backlog lives, its id patterns and its domains and capabilities; the ORM reads any convention as
campus, domain, capability, Goliath and ticket joined many-to-many. A campus extends a step's pack with
`[pack.<step>]`. The cross-campus **domain index** holds pointers and tags only and is regenerated outside
every repo; each campus sees it as its own `context/domains.external.md`.

## Campus visit

1. Read the campus's `AGENTS.md`, `guardrail.toml` and backlog. They win over this repo.
2. A campus without `guardrail.toml` runs `bigbang core` first.
3. Deliver through the campus's tickets, receipts and safety gates.
4. A suite failure becomes an incident and a ticket here; campus facts stay on the campus.

## Out of scope

Campus products, their tickets and their facts. Model weights stay with the vendor.
