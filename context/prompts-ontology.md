# Prompts ontology, behavioral spec

The ontology is the typed map of every **runbook**, **method**, gate and hand-off in the suite. This file is its
behavioral spec. It holds the decisions the owner settled in the grilling of 2026-12-07 and the proof each one needs.
Words are the [glossary](../GLOSSARY.md)'s. The owner's own words are in [requirements](requirements.md).

Status: decided, partly built. Every line below is either checked by a named test or marked `unproven`. `watch.py`
and `rsi.py` already detect pushback and run the reward loop (REF-23, REF-38). Everything else is `unproven` until its
build step lands.

## Why

Agents spent months arguing over decided work instead of moving the roadmap. The cause was not a model. Nothing was
defined as a hard logic flow, so each session rebuilt the behavior from prose and drifted. The ontology defines each
behavior once. The editor shows it. The gates run it.

## Stack

Four layers, each a different job.

| Layer | Job |
| --- | --- |
| `kit` | Loads skills on demand, guards the context window, publishes by the runbook header. |
| `determdinistic` | Audits Markdown fields, tracks ticket links, and tests the context. |
| reciPYs | The prompt grammar: prose for the mission, Python for gates, CSV for structure. |
| PSEUDOgate | The gate dialect of reciPYs. A linter checks it and a generator compiles it into runnable hooks. |

## Ontology

A node is a runbook, a method, a gate fence, a hand-off link, or a layout position.

- The Markdown files stay the only source of truth. The page `rail/runbooks.html` stores nothing of its own.
- The layout lives in `rail/runbooks.layout.csv`. A hand-off is a `Hands to` link inside a method body.
- One writer persists every change to a runbook file. It writes a temp file and renames it. It writes
  deterministically for a single fence of one language or a generated `Hands to` line. Anything else returns
  `left_for_bot` and changes nothing. Locking and every other shared write target follow
  [State ownership](#state-ownership).
- A local API wraps the writer. The page, the stdio MCP server and an optional WebMCP layer are its clients.
- WebMCP tools live in an open page, so a CLI agent cannot call them. The stdio MCP server is the path for every
  agent in [PACK.md](../skills/kit/PACK.md).

`unproven`: the API, the stdio server and WebMCP layer.

### Runbook header

A runbook is published and invokable by default. A header tag `runbook` marks an internal runbook. An internal
runbook is reached only by a `Hands to` link and is never published.

- An untagged runbook in the six flow files is model-visible.
- Any other untagged runbook is slash-invokable and explicit-only, which keeps the zero-context catalog rule.
- Any skill may hold runbooks. Runbooks outside the main flow stay under `skills/suite/`.
- The canvas groups runbooks by home, the skill directory or the suite, and shows the tag.
- REF-8 changes to: `kit` publishes every untagged runbook and no tagged one.

`unproven`: the tag, the publish rule and the REF-8 change.

### Editor tools

The MCP server exposes these tools. Every write returns its diff and an `undo_token`.

| Tool | Kind | Effect |
| --- | --- | --- |
| `get_graph` | read | Runbooks, methods, links and positions. |
| `lint` | read | PSEUDOgate and context-test findings. |
| `create_runbook`, `create_block`, `move_method`, `link`, `unlink` | write | Structure only. |
| `place` | write | Layout only. |

The server never commits, never rewrites method text inside a fence, and has no delete-runbook tool.

## Flow

One flow of six runbooks replaces the two flows that exist now (`sketch → build → ship → check` and
`project → implement → ship-and-land → observe`). Each runbook is a skill with its own goal doc at
`context/<name>.md`.

| Runbook | Goal |
| --- | --- |
| `kit` | Worktree convergence so no upgrade is lost, bigbang manifesting, the skill caller, the babysitter, domain understanding. |
| `project` | Log requirements verbatim, ground instinct for sourcing and extensions, sketch the product from the prompt's intent. |
| `implement` | Domain filesystem standard and repo conventions: code hygiene, asset management, pre-suffixing. |
| `ship-and-land` | A stable, secure public release. |
| `observe` | Performance audit, project state and RSI. |
| `fix` | The pit crew: rail gating and codebase hygiene. |

The old step names `sketch`, `build`, `ship` and `check` are retired with a hard cut and no aliases. `kit verify`
fails on any leftover old name in an agent's skill directory.

Rewrite order is `observe`, `project`, `kit`, `implement`, `ship-and-land`, `fix`, one at a time. Each rewrite writes
the goal doc first and is kept only through [cooking](#cooking).

`unproven`: the rename, the goal docs and the leftover check.

## PSEUDOgate

PSEUDOgate turns a gate from prose into code. A gate that only reads as prose can be skipped.

1. A gate fence is a `python` block that starts with `# Interpret as instructions; do not execute.` It needs three things: a `Trigger:` line in its method, an exit (`stop`, `proceed`, `ask` or `return`), and a named hand-off (`hand_to("x")`, or a `stop` or `ask` message that names the act).
2. The linter fails a fence that lacks any of the three. Run `python3 skills/fix/scripts/pseudogate.py lint`.
3. The generator compiles a fence into a Stop hook. The dialect is small: an assignment from a known check, `if <checks>: stop("...")`, and `proceed()`. A fence outside the dialect is refused, not guessed.
4. A hook blocks the move when its gate says `stop`. Install is never automatic: the CEO asks the owner once before anything lands in settings.

Status, 2026-12-09:

- The linter works. This count is a cell: `determdinistic.py run context/prompts-ontology.md --check` fails when it goes stale. The gate fences that fail lack an exit and a hand-off. They log or measure, so they are procedures, not gates.

```bash run
cd .. && python3 skills/fix/scripts/pseudogate.py lint | tail -1
```

```output
15 of 22 gate fences have a trigger, an exit and a named hand-off
```

- The generator compiles one fence, `skills/fix/scripts/grantgate.fence`. The compiled hook gives the same verdict as the hand-written `grantgate.py` on every test case.
- `unproven`: the other checks a fence may call, and the install approval.

## Transcript

`transcript` is a new skill. It finds the transcript object of any agent in [PACK.md](../skills/kit/PACK.md). Goal doc:
`context/transcript.md`. It parses nothing and gives no verdict.

Input: an agent name, a session id or a campus folder.

Output:

- **Briefing**: where the conversation left off. The last three owner inputs and the last agent response, verbatim,
  each cut to 400 characters by a script. No model summarizes. The briefing exists so a reader can interpret the
  owner's intent.
- **Metadata**: host, session id, path, folder, start and end times, turn count and token totals.

The skill fails loudly for a host it cannot find. `jump.py --agent` and the RSI statistics read the objects it finds.

`unproven`: the skill and one adapter per host.

## Pushback and frustration

The signal is the owner's frustration at not getting a clean implementation. Frustration comes first because the
owner's words show a failure no gate caught. The root cause comes second, and the count last.

### Detect

`watch.py` already reads owner turns only, as [quantum-jump](quantum-jump.md#what-it-reads) records.

| Finding | Signal |
| --- | --- |
| `frustration` | The owner repeats a request, interrupts, says "I already said", swears or shouts. `test_REF_23_a_repeated_owner_request_is_frustration`. |
| `pushback` | Two owner corrections share 30% of their words. `test_REF_23_the_same_correction_twice_is_pushback_once_is_not`. |

Frustration is read first. A pushback is the frustration that restates an earlier ask. The `patronizing` and
`sabotage` findings are secondary evidence.

`built`: both detectors. The 30% threshold stays in `watch.py`.

### Find the root cause

For each pushback, walk back from the event to the first turn that stated the ask. The root cause is the earliest agent
move after that turn that did not serve it. Assign one class from this table.

```csv
class,signal,cause,lane
lost-goal,"the agent's next move names no goal or ticket id",dementia,method
agent-litigation,"the agent argues or re-asks a question the owner answered",rule has no gate,rail
unclean-implementation,"the owner repeats an ask after a delivery that passed its tests",missing repo convention,method
ambiguous-prompt,"two agents read the same prompt in different ways",prompt wording,method
stale-context,"the agent acts on a line a later owner turn contradicts",obsolete context,context
missing-rail,"the same class recurs in a later session",rule has no gate,rail
```

### Rank

Each pushback carries its **burn**: the tokens spent from the first stating of the ask to the turn where the owner
stops repeating it. The Pareto ranks root-cause classes and the rule or prompt behind each by pushbacks times burn.
All ranking is deterministic statistics, never a model's judgment.

`unproven`: the root-cause walk, burn and the ranking.

## RSI

RSI is learning from the owner to deliver better results each time. It does not spend tokens on dementia. It has
three outcomes, in this order.

1. **Behavioral prompt design.** The top-ranked rule or prompt gets a proposed rewrite.
2. **Rail alignment.** A class that recurs gets a gate or a pits check.
3. **Obsolete context.** A file is obsolete when it is indexed, no transcript read it in the last `[rsi] sessions`
   sessions, and no ticket cites it.

`rsi.py` already computes the keep or revert reward, promotes rules that recur across sessions into the learnings log,
and flags expired provisional records (REF-38). It stays the one RSI program. The three outcomes extend it.

Authority is split by file class.

- **Methods** (runbooks, gate fences, the babysitter, skills): RSI proposes. Cooking decides. Methods come first.
- **Context files** (specs, notes, glossary entries): RSI edits them directly to clear a contradiction. Each edit cites
  the transcript evidence and the two lines that conflict.

Each kept change appends one **learning** to the learnings ledger with its evidence and its baseline-versus-result
numbers. A later contradiction corrects a learning through the context path above.

`unproven`: ranking by cause times burn, prompt-design proposals, obsolete-context edits, and reading the log paths
from `[logs]` (`rsi.py` hardcodes `context/learnings.md`).

## State ownership

The rule: when several actors write one file, ask first whether they share one object or publish independent facts.
Independent facts get their own file per writer and merge where they are read. Only a real invariant is serialized,
and it is serialized by structure (a lock, a single writer, a compare-and-swap). A sentence in a prompt is not
concurrency control. The writers here are the page, the MCP agents, RSI, hooks, humans and every agent worktree.

### Audit of the shared write targets

| State | Writers | Verdict | Shape |
| --- | --- | --- | --- |
| Text of one runbook file | page, MCP agents, humans | Real invariant, per file | A compare-and-swap on the content hash the writer read. A stale write is refused with `stale: reread`. The global `rail/.runbooks.lock` goes, so edits to different runbooks never wait. |
| Flow log `rail/runbooks.flow.csv` (pending blocks, reorders, links) | page, MCP agents | Independent facts | One log per writer, `rail/log/<writer>.csv`, merged on read by time and writer. The old file stays as the compacted base, written only by compaction. |
| Layout `rail/runbooks.layout.csv` | page, MCP agents | Independent facts | Moves are `place` rows in the per-writer logs. The latest row per runbook wins when read. The CSV is the compacted base. |
| Compaction of the two bases | the LAB | Real invariant | One writer, run with no live editor session, never during a shot. |
| `rail/runbooks.html` | `runbooks.py --write` | Derived | Not a write target. Build it on read. See the owner choice below. |
| `context/contracts.md` | `contracts.py --write` | Derived | Regenerate after a merge, never merge by hand. |
| Incidents, hallucinations, learnings | RSI, `fix`, humans | Independent facts | A log path may be a directory. One file per entry, named by date and a short hash. An entry id is its file name, never a counter. The single-file view is generated by one writer. |
| Session ledger | every live role | Independent facts | One ledger file per session, merged on read. This is the [worktree graph](worktrees.md#requirement-the-worktree-graph-merges-like-a-crdt). |
| Cooking records | one per method change | Already separate | The model for the rest. |
| `.bigbang/pushback.jsonl`, the tank ledger | hooks | Append only | `O_APPEND` of one short line is atomic. No change. |
| `GLOSSARY.md`, `AGENTS.md`, `leading-words.csv`, `TODO.md` | humans, RSI | Real invariant, per line | Git merges by line. No change until the hotspot report below says otherwise. |

### Rules

1. A writer owns the files it creates. No actor appends to another actor's file.
2. A state that two files could both describe has one owner and one reader that merges.
3. A derived file is never edited. It is rebuilt, and a failed build names its sources.
4. A counter that every writer must increment is replaced by an id a writer makes alone: a file name from the date
   and a hash.
5. A rule that says "one writer" needs a structural check. A check is a lock, a compare-and-swap, a path owned by one
   tool, or a test. A prompt line alone does not count.

### Owner choices

An experiment cannot settle these. Each has a recommendation.

- Stop committing `rail/runbooks.html`. Recommended: yes. Every worktree that touches a runbook regenerates a 980 KB
  file, and the stale-page check already failed twice this session. The cost is that the page is built on demand with
  `python3 skills/suite/determdinistic/runbooks.py --write`.
- Move `INCIDENTS.md` and `HALLUCINATIONS.md` to one file per entry for this repo. Recommended: later. The directory
  form is supported first, and the LAB's own files migrate when a conflict shows up.
- Split `TODO.md` into one file per epic. Recommended: only if the hotspot report ranks it high.

### Proof

Tickets: epic STATE-0 in [TODO.md](../TODO.md). `unproven`: every row above except the cooking records and the
append-only ledgers.

## Cooking

A change to a method runs the same [episode](../GLOSSARY.md#work) as its baseline. It is kept only on a better reward
and reverted otherwise. The two provisional records, `rail/evals/cooking/2026-12-07-runbooks-sketch.md` and
`2026-12-07-ora-skill.md`, expire 2026-12-10. The first RSI statistics run settles them.

## Logs

The glossary defines **incident**, **hallucination** and **learning**. A campus declares where each lives in a
`[logs]` table in `guardrail.toml`. No tool hardcodes a path.

```toml
[logs]
incidents = "INCIDENTS.md"
hallucinations = "HALLUCINATIONS.md"
learnings = "context/learnings.md"
pushback = ".bigbang/pushback.jsonl"
```

RSI appends pushback and token-waste incidents to the incidents log, false facts it finds to the hallucinations log,
and kept changes to the learnings log. Each log entry has one writer. Rules for a log that many actors write are in
[State ownership](#state-ownership).

`unproven`: the `[logs]` table and the path lookup.

## First walk and build order

The first Pareto walk is the statistics command on a real campus. It finds the campus's transcripts through
`transcript`, prints a ranked table of root-cause class by pushbacks times burn, appends the incidents, and settles the
2026-12-10 cooking records.

1. Glossary terms and the `[logs]` table.
2. The `transcript` skill.
3. The RSI statistics: extend `rsi.py` with root cause, burn and the ranking.
4. The PSEUDOgate linter and generator.
5. The writer extensions, the API, then the stdio MCP server.
6. The runbook tag and the REF-8 change.
7. The skill rewrites, `observe` first.
8. The hard cut of the old step names.

## Open

- The merge order of `dev.runbook`, `dev.skill/ora` and `dev.skill/kit`, and the one-line `AGENTS.md` conflict.
- The editor's pending blocks in `rail/runbooks.flow.csv`.
- Whether `INCIDENTS.md` entries use the old stall meaning of pushback. The code already uses the owner-correction
  meaning. See **Stall** in the glossary.
- Method and code files that still state the old flow. These are proposals for cooking, not edited here:
  `skills/sketch|build|ship|check/SKILL.md` openings, `skills/suite/project.md` line 5, the `sketch --> build` diagram
  in `skills/suite/determdinistic/recipys.md`, the `*-helper` names, REF-8 and REF-9 in `TODO.md`, the "Flow umbrellas"
  and "Fixes travel" rows declared in `skills/fix/scripts/contracts.py`, the bigbang `AGENTS.md` index template, and
  the `skills/<old>/` rows of `context/leading-words.csv`.
