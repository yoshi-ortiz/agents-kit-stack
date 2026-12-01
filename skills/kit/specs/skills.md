# Spec: First-party skills — V1

Status: proposed, 2026-11-27. Covers every first-party skill under `skills/*` (`kit`, `bigbang`,
`determdinistic`, and the new `fix`). Catalog skills (`PACK.md # Batteries included`) are out of scope.

Shipping increment, 2026-11-27: the owner requested “promote pits to the fix skill and ship it”.
`skills/fix/SKILL.md`, `skills/fix/runbooks/pits.md`, and `scripts/pits.py` now implement the Pits
entry point as a model-invocable core skill. `bigbang pits` delegates to that script;
project Pits templates route to the canonical runbook. This promotion does not
complete the token bench, dedicated troubleshoot/debug runbooks, or collection upgrade below.

## Capability map

| Module id | Responsibility | Depends on |
| --- | --- | --- |
| `skills-spec` | This file: the doctrine, the runbook model, the token bench | — |
| `bench` | The `$0` report: tree-sitter sections, reuse, token counts per `SKILL.md` and runbook path | `skills-spec` |
| `fix` | A new core skill: pit crew, troubleshooter and debugger for agentic codebases and agent setups | `skills-spec`, `bench` |
| `collection-upgrade` | Move `kit`, `bigbang`, `determdinistic` onto the runbook model and `scripts/` | `skills-spec`, `bench` |

Build order: `skills-spec` → `bench` → `fix`, then `collection-upgrade`. Each module after this one gets its
own delta spec in `skills/kit/specs/` once this map is approved.

## Objective

The skills should cost less to load and be fixed more often, by the same people who use them.

1. **Doctrine.** Every first-party skill is a universal, agnostic generalist. It works on all six hosts in
   `PACK.md # Agents`, on any domain and any stack, with no host-, vendor- or stack-specific steps in its
   router. Anything specific is a runbook a domain or host swaps in, or a catalog skill loaded through `kit`.
   The house uses its own skills on itself first: this repo is set up by `bigbang`, its tickets are read by
   `determdinistic`, its catalog is loaded through `kit`, and its own breakages are fixed by `fix`. When a
   first-party runbook covers a job, the agent uses it, not a catalog skill or a method it makes up. When a
   catalog skill keeps being used for one general job, that job becomes a first-party runbook.
2. **Runbooks, not walls of prose.** A skill is a small router (`SKILL.md`) plus interchangeable
   runbooks. A runbook is a procedure the agent follows: Markdown steps, each with a *done when*. A
   subrunbook is one reusable step group that other runbooks call. Scripts are different: code that runs
   the same way every time. Runbooks call scripts; scripts never call runbooks.
3. **Small windows, measured.** Every `SKILL.md` and every runbook path should load as small a window as
   the job allows, and the bench measures each one in tokens at `$0`. V1 reports the numbers; it commits to
   no budget until the skills are benchmarked against other skill packages.

Success: an agent on any of the six hosts finishes a routed request by loading `SKILL.md` and only the
runbooks on that request's path, and the bench shows the count.

## The runbook model

```
skills/<skill>/
  SKILL.md                 router: intent → runbook id, nothing else that a runbook could hold
  runbooks/<runbook>.md    one job, end to end
  runbooks/_<sub>.md       subrunbook used only by this skill (leading underscore)
  scripts/                 code the runbooks call (.py, .sql, .toml data, …)
  agents/                  per-host metadata (openai.yaml), unchanged
skills/kit/runbooks/_<sub>.md   the shared shelf: a subrunbook two or more skills call
```

- **Ids.** A runbook is `<skill>/<runbook>`, a subrunbook `<skill>/_<sub>`. A subrunbook on the shared shelf
  is `kit/_<sub>`. A runbook calls one as `→ kit/_handoff`.
- **Shared shelf.** A subrunbook called by one skill lives in that skill's `runbooks/`. Once a second skill
  calls it, it moves to `skills/kit/runbooks/`. The bench's `reuse:` line names the move.
- **Contract.** Every runbook and subrunbook opens with three lines: `Use when:`, `Reads:` (inputs) and
  `Done when:` (the evidence it ends on). Two runbooks with the same contract are interchangeable: a domain
  or host can swap one in without editing the caller.
- **Depth.** A subrunbook calls no other subrunbook. A path is at most `SKILL.md` → runbook → subrunbooks.
- **Router.** `SKILL.md` keeps the frontmatter, what shorthands like `B` mean, a table of intents mapped to
  runbook ids, and the owner-owned rules. Everything procedural moves to a runbook.
- **Scripts.** Every non-Markdown file a skill runs moves to `scripts/`: `skills/kit/scripts/packages.py`,
  `skills/kit/bigbang/scripts/modules.py`, `skills/suite/determdinistic/scripts/determdinistic.py`, and their tests.
  `collection-upgrade` does the move and updates every path that names one (`AGENTS.md` commands, the `B`
  definition, the `kit` stubs, `dev-sync`).
- **Project templates stay.** `skills/kit/bigbang/templates/` are files written *into* a project
  (`skills/build/runbooks/loop.md`). They are output, not this skill's runbooks, and the bench does not count them.

## Sections via tree-sitter

The bench reads skills as syntax trees, not as text. `tree-sitter-language-pack` (1.28.0, tree-sitter
0.27.0, run through `uvx` like the `tree-sitter` MCP server `bigbang core` already configures) parses
every `SKILL.md` and runbook with the `markdown` grammar. Checked on this repo today: `bigbang`'s
`SKILL.md` parses into six `section` nodes, each with its heading, byte span, token count and content hash.

- **Section = node.** A `section` node (heading plus body) is the unit the bench counts, hashes and moves.
  A runbook file is one top-level section; a subrunbook is one section any runbook can call.
- **Reuse.** The bench hashes each section after normalizing whitespace and prints every hash found in two
  or more files as `reuse: <hash> · <file:line>, <file:line> · → extract to kit/_<sub>`. After extraction its
  tokens are counted once per path.
- **Calls.** A tree-sitter query over inline code nodes finds every `→ <skill>/<id>` call, so the bench
  resolves each path from the tree, fails a call that names no file, and fails a subrunbook that calls
  another subrunbook.
- **Agents use the same tree.** On a host with the `tree-sitter` MCP server, an agent patching a skill finds
  the section by node, not by searching the text. On a host without it, the bench's printed `file:line`
  spans do the same job, so the result is identical on all six agents.
- **No new dependency in the stdlib scripts.** `packages.py` stays stdlib-only; it shells out to
  `uvx --with tree-sitter-language-pack==1.28.0` for the parse, as the `mcp` module already shells out to
  `uvx`. No `uvx` → the bench prints `FAIL: bench: uvx missing · fix: install uv`.

## The token bench

- **Units.** Tokens at bytes ÷ 4, the same estimate `shot:` lines use for estimated hosts, so every host
  is measured one way at `$0`. A `--paid` run may add the vendor's own count; it never replaces the `$0` one.
- **What is measured, per skill:**
  - `listing`: the frontmatter `description` (what every session pays, all the time);
  - `router`: the `SKILL.md` body (what every invocation pays);
  - `path:<runbook>`: router + that runbook + every subrunbook it calls (one request, end to end).
- **No budgets in V1.** The bench reports counts and their change since the last card; it gates nothing on
  size. The only size gate kept is the existing `MAX_LISTING_BYTES` cap on the startup listing.
- **Card.** The bench writes `skills/<skill>/bench.json` (counts, section hashes, the tree hash) so a diff
  shows the change in tokens. A stale card fails like `tanks/card.json` does.
- **Baseline today** (bytes ÷ 4 per tree-sitter section): `bigbang` 1021 (largest section "Every session",
  392), `kit` 532, `determdinistic` 338.

## `fix` (outline; its delta spec follows the map)

`fix` is the pit crew, troubleshooter and debugger for agentic codebases and agent setups. Something is wrong
with how agents work on a checkout (a vendor burns tokens, a skill is missing on one host, an MCP server
won't start, a hook or gate fails, `AGENTS.md` bloats the context, an agent gave the wrong answer): `fix`
diagnoses it from evidence, applies the smallest repair the owner confirms, and proves the repair. It is a
core skill, so it is model-invocable on every host, and a generalist: it works on any checkout and any host,
not only this repo.

Three entry points, one per way a problem shows up:

- **Pits** (`fix/pits`, as in a racing pit stop): no symptom named, or "check everything". Runs every check, reports findings.
  Pits now lives in `skills/fix/runbooks/pits.md`; the transcript command lives in
  `skills/fix/scripts/pits.py`. `bigbang pits <transcript>` remains a compatibility route.
- **Troubleshooter** (`fix/troubleshoot`): a symptom named in the owner's words ("codex can't see kit",
  "the MCP hangs"). Narrows from the symptom to one cause by checks, not guesses.
- **Debugger** (`fix/debug`): a concrete failure with output (a failing test, gate, hook, tool call or
  script traceback). Reproduces it, isolates it, finds the root cause, fixes it behind a regression test.

All three end in the same repair runbooks below.

| Runbook | Job | Done when |
| --- | --- | --- |
| `fix/pits` | the entry point: run the checks (`B`, `verify`, per-agent skill dirs, MCP start, hooks) and route each finding to a runbook below | every finding is `ok`, routed, or handed to the owner as its exact line |
| `fix/troubleshoot` | a named symptom → `fix/_triage` → one check at a time, each ruling causes in or out, until one cause is left → its repair runbook | the symptom is gone when the owner's own steps are repeated |
| `fix/debug` | a failure with output → reproduce with one command → shrink to the smallest failing case → root cause → fix with a regression test | the reproduce command passes, the regression test fails without the fix and passes with it |
| `fix/setup` | an agent's install or config is wrong: missing or stale skills, plugins, MCP servers, hooks, settings | `verify` shows full core coverage and catalog access for every agent |
| `fix/spend` | a vendor burns context or tokens → `B --compass tanks` evidence → fixes the owner confirms | a fresh `shot:` (and `tank:` with `--paid`) shows the drop |
| `fix/codebase` | the checkout's agent surface is wrong: `AGENTS.md`/`CLAUDE.md`/`GEMINI.md`, the index, owner-owned files, guardrail | `B` exits 0 and the index points only at files that exist |
| `fix/skill-gap` | an agent gave the wrong answer → the section that should have answered → smallest patch | the corrected request routes to the right runbook and its test is green |
| `fix/_triage` | expected vs done, in the owner's words | one line each, quoted |
| `fix/_record` | the breach and its root cause into `INCIDENTS.md` | entry committed with the fix |
| `kit/_handoff` | work goes to another open session: send only the skill invocation in that host's form | the other session ran the skill itself |

`kit/_handoff` is on the shared shelf from the start: `bigbang` and `fix` both call it.

Today's two edits to `skills/kit/bigbang/SKILL.md` ("Context and token spend", "Every session" step 3) move
out of the router: the first becomes `fix/spend`, the second becomes `kit/_handoff`.

## Commands

Paths are after `collection-upgrade`; until then the scripts stay where they are today.

```
Unit tests:   python3 -m unittest skills/kit/scripts/packages_test.py skills/suite/determdinistic/scripts/determdinistic_test.py skills/kit/bigbang/scripts/modules_test.py
Verify:       python3 skills/kit/scripts/packages.py                 # now also runs the bench and checks 4/4 core skills per agent
Bench:        python3 skills/kit/scripts/packages.py bench [<skill>] # prints listing/router/path counts and reuse lines; writes bench.json
Sync:         python3 skills/kit/scripts/packages.py dev-sync
Codex probe:  codex debug prompt-input "hello"
```

## Project structure

```
skills/<skill>/SKILL.md, runbooks/, scripts/, bench.json   first-party skills (kit, bigbang, determdinistic, fix)
skills/kit/runbooks/_<sub>.md                              shared subrunbooks
skills/kit/scripts/packages.py                             bench + gate code
skills/kit/scripts/sections.py                             the tree-sitter parse, run under uvx; prints JSON
skills/<group>/<skill>/                                    internal dev tooling (internal:*), explicit-only, unchanged
skills/kit/specs/skills.md                                       this spec; delta specs beside it (skills-fix.md, …)
INCIDENTS.md                                               breaches recorded by fix/_record
```

## Style

A runbook, in full:

```markdown
# Handoff

Use when: work goes to another open agent session.
Reads: the host of that session and the skill the work needs.
Done when: that session printed the skill's own output.

1. Send only the skill invocation in that host's form: `/bigbang` (Codex `$bigbang`, Pi `/skill:bigbang`).
   *Done when* the message holds nothing else.
```

Short imperative steps, one *done when* per step, no restated evidence. A fact the scripts print is
read from the script, never copied into a runbook.

## Testing strategy

- `packages_test.py`: bench counts on fixture skills; a stale card, a subrunbook calling a subrunbook, a
  call that resolves to no file, and a duplicated section (`reuse:`) each produce the expected line.
- `sections.py` gets a fixture test: a known Markdown file parses into known section spans and hashes.
- `modules_test.py`: `bigbang` routes still resolve after the move to runbooks and `scripts/`.
- `fix/pits` gets fixture checkouts, one per finding type (missing core skill on one agent, a dead MCP
  server, a stale index, an over-cap listing), each routed to the runbook the table names.
- `fix/troubleshoot` and `fix/debug` get replay cases: a symptom sentence or a captured failure output, and
  the runbook and cause they must reach.
- Live, per host (AGENTS.md rule 4): `fix` appears in each agent's real skill directory and in
  `codex debug prompt-input`, and the four core skills total under the listing cap.
- Regression cases: each `fix/skill-gap` run adds the owner's corrected request as a case the router test
  checks.

## Boundaries

- **Always:** keep parity across all six agents; keep core skills model-invocable and generalist; run the
  bench before committing a skill change; put the owner's words in the commit body.
- **Ask first:** every repair `fix` proposes outside the repo (agent configs, global skill dirs, plugins);
  promoting a catalog skill's job into a first-party runbook; `--paid` runs; `kit prune`; anything in an
  owner-owned file.
- **Never:** preload the catalog; put host-, vendor- or stack-specific steps in a router; let a script call
  a runbook; count lockfiles or stubs as proof that a skill is installed or a repair worked.

## Success criteria

1. `python3 skills/kit/scripts/packages.py bench` prints `listing`, `router`, every `path:` count and every
   `reuse:` line for all four core skills, and the gate fails on a broken call, a nested subrunbook call or
   a stale card.
2. Each core `SKILL.md` body is a router with no procedure, and every script sits under its skill's
   `scripts/`.
3. The bench prints no `reuse:` line across the four core skills after the upgrade.
4. `fix` is installed and model-visible on all six agents (`verify` prints `4/4 core` for each).
5. `fix/pits` on this checkout reproduces today's findings from evidence alone (codex startup shot,
   unmeasured codex tank, unused plugins, stale tank card) and routes each one.
6. `fix/debug` on a captured failure (today's `FAIL: gate: tanks/card.json is stale`) reproduces it with one
   command and names its root cause; `fix/troubleshoot` on "codex is just flushing tokens" reaches
   `fix/spend`.
7. Replaying today's case ("write the prompt for the claude session to fix the context") routes through
   `kit/_handoff` and answers `/bigbang` and nothing else.
8. The startup listing for the four core skills stays under `MAX_LISTING_BYTES`.

## Out of scope (deferred)

- Token budgets: committed only after benchmarking against other skill packages.
- Benchmarking against other skill packages: comes after V1, once `bench.json` exists to compare against.
- Vendor-exact token counts in the `$0` bench: needs API keys or paid runs; stays a `--paid` extra.
- Near-duplicate (not identical) section detection: V1 matches normalized hashes only.
- Runbooks for catalog skills: their publishers own them.

## Open questions

None.
