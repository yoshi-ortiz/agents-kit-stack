# Light loop

Flow: build · Skill: bigbang

`bigbang` below means `python3 ~/.agents/skills/kit/packages.py bigbang` (the kit skill every agent shares); there is no `bigbang` on PATH.

One agent, one ticket at a time. `bigbang` is the only judge of state; act on what it prints. When
`guardrail.toml` sets `[loop] notes`, read that file after this one: project facts that add to these steps,
never override them.

Keep the owner's end-to-end acceptance walk beside the active ticket: starting
state, action, observable pass/fail result, retained evidence and cleanup. Each
prerequisite advances that walk; only the final runtime journey proves the whole
outcome. For physical work, obey the project's admission, exact-unit geometry,
Stop and independent-observation contracts. Simulated success is software evidence.
Temporary breakage stays in an isolated ticket worktree with scope and rollback;
remove scaffolding before the final full static and runtime verification.

1. **Read.** Run `bigbang`. Done when every setup module prints `ok`. A setup `FAIL` is the work: fix it, then run
   again.
2. **Steer.** Act on what the owner said in chat first: a new `Order:`, a changed or new ticket line in
   `ROADMAP.md`, committed with `Owner-Approved: <owner>`. With the goals layer, an `uncovered: R<n>` line also
   asks for tickets.
3. **Take** the `next:` ticket. Every agent (Claude, Codex, any vendor) writes in its own worktree, never the
   main checkout: `git worktree add .worktrees/<branch> -b <branch> <base>`, then, from there,
   `bigbang ledger start swe <name> <session-id> <ticket>` (it refuses the main checkout and a worktree another
   session holds; `bigbang ledger graph` shows who writes where). Branch from `base` as `<lid>-<slug>`: the id lowercased, non-alphanumerics as `-`
   (`ENG-123` → `eng-123-pdf-opens`). `next: none` → write the push brief and stop.
4. **Skeleton.** Locate every site the ticket touches (tree-sitter MCP when the host has it, else `rg` and the
   source). Write `TODO(<id>)` at each site, and a test named with `_<tid>_` (`test_ENG_123_pdf_opens`) or
   `<id>: ` (`test("ENG-123: pdf opens")`) that walks the ticket's `entry:` and asserts its `visible:` result.
   Done when that test runs red for the reason the ticket names. The skeleton stays uncommitted until step 5.
5. **Burn.** Implement until the `[burndown] select` command for the id exits 0 and `git grep -c 'TODO(<id>)'`
   prints nothing.
6. **Receipt.** Walk the ticket from its `entry:` to its `visible:` result as an end user would, and save
   `receipts/<id>/journey.md` (each step, with the capture it produced). Its first line names the kind, and the
   splendor gate checks the evidence beside it: `kind: ui` (screenshots or a GIF of the visible result, from the
   host's capture tool), `kind: cli` (a `.txt` transcript: command, output, exit code), `kind: fix` (bug
   clearance: `red.txt`, the repro test failing before the fix, and `green.txt`, passing after), `kind: upgrade`
   (a model, dependency or backend change: `before.txt` and `after.txt`, the same eval or benchmark on each).
   Commit code, test and receipt together with the id first in the subject (`ENG-123: …`); one ticket per
   commit. Without a committed receipt the ticket reads `green`, never `live`.
7. **Prove.** `git checkout <base> && git merge --no-ff <branch>` (the hook runs the gate), then `bigbang`. Done when
   the ticket reads `live`, or `green` with its failing `[evidence]` command named.
8. **Blocked** at any point (a `limit:`, an owner-level operation, a missing permission) → add the ticket and its
   one command to the push brief, return to 3 in the same turn. A safety gate (hardware, data, money) is not a
   question for the owner. It names the evidence it lacks, so design the smallest non-destructive experiment
   that produces that evidence: a dry run, a simulator, an empty tool, a pen on paper instead of a blade,
   bounded steps from a known safe point. Run whatever fits inside the gate. Ask the owner once for the one
   physical step it needs, with exact setup and abort instructions. Never weaken the gate, and never re-ask
   for evidence the experiment can produce.
9. **Brief.** Screenshot the project as it stands now into `.bigbang/status/`, run `bigbang brief`, and post
   its Markdown with the status screenshot and each new receipt attached. Then return to 1.

**Epic burndown.** Only `live` tickets burn an epic down; commits, specs and audits don't.
- **One ticket, one visible result.** A ticket whose work finds several results (an audit, an umbrella) is
  split into one `ROADMAP.md` line per result under the epic, with its own `entry:`, `visible:` and tag,
  before step 4 runs on any of them. Commit the split with `Owner-Approved:`.
- **Specs freeze.** While the epic has an open ticket, base takes ticket commits only: a subject or branch
  that names a ticket. `bigbang`'s `drift:` line counts the rest; drift above 0 is the work to stop. A spec edit
  goes in only as the ticket's own line, or when the owner asks.
- **Gates first.** At the epic's start, every owner-level step of every ticket (a `limit:`, an owner yes, a
  physical install) goes to the owner as one question in the first brief, not when the loop reaches it.
- **Parallel tickets, per-ticket locks.** Up to `[loop] swe` tickets run at once, one goldfish each:
  `bigbang ledger start swe <name> <session-id> <ticket>` refuses a second session on the same ticket. Pick
  tickets whose step-4 sites share no file. Each branch is cut from `base` only; the gate refuses a stacked
  branch. Merging is compare-and-swap on `base`: the gate refuses a branch without the current base tip, so
  merge `base` into it, rerun its ticket test, and retry.
- **Run size.** `[loop] max_steps` covers the open tickets of the epic; only the owner raises it.
- **Brief.** Every brief opens with the `burndown:` line (`live n/total`, and what it was) and the `drift:` line.

Stop on the first of: `next: none`; `[loop] max_steps` tickets taken this run; a plan-limit or rate-limit
message; a cost cap. The last message is the burndown and the push brief.

**Push brief.** Once, at the stop: the `bigbang brief` output with its screenshots, the epic benchmark and its
result against the owner's acceptance walk, each blocked or parked ticket with its
one command, and the push to main as the owner's one command. A limit, an empty
queue or green software tests with missing physical evidence leaves the requested
outcome incomplete; name the next acceptance step. Before declaring completion,
run the full configured tests on the final revision, complete runtime acceptance,
commit receipts, stop temporary processes and account for every changed file and
worktree without discarding another session's work.
