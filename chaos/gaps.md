# TODO

The refactor's test spec. Each line is one test that must hold on `lab-v2`: `entry:` is what runs it,
`visible:` is what passes. A line is done only when its tagged test (`_<tid>_`) is green on base; this page
never says so itself. Steer by chat; edits land with `Owner-Approved: <owner>`.

## Next · behavioral performance (owner, 2026-12-09)

Baseline of today's shots, `rail/evals/shots.jsonl` (`python3 skills/fix/scripts/shot_eval.py <role> <transcript> --record rail/evals/shots.jsonl`):
CEO 0 of 6 commits peer reviewed, `bigbang` not loaded; CTO 0 of 17 and 0 of 10 reviewed, one never loaded `ponytail`, context peaked at 411k and 522k against a 250k cap.
A method change for a role is kept only when that role's next shot climbs. Owed: refuse at the tool (review before merge, role skill before first commit, handoff at the cap); the complaint detector misses plain complaints, so its zero proves nothing.

## Epic: BEHAV-0 · the behavior model is decided by checks, not prose · benchmark: every line below has a green tagged test; spec [behavior gates](context/behavior-gates.md)
Order: BEHAV-1, BEHAV-2, BEHAV-3, BEHAV-4
- BEHAV-1 · entry: `promote.py` on one autonomous Manager shot in a campus with one seeded rail fault · visible: PROMOTE only with the eval up, no unreviewed code, four rails ok, the fault healed by it, no complaint
- BEHAV-2 · entry: `coverage.py table` · visible: fence rows observed (today 1 of 29), starting with the gates behind the 2026-12-10 corrections
- BEHAV-3 · entry: the campus verdict command · visible: each check shows projected and result, the projection written before the run
- BEHAV-4 · entry: a campus reply that reports a score while its roadmap P0 names no eval · visible: the Stop hook refuses it

## Epic: LOGIC-0 · the behavioral observer reads every glossary term it owns · benchmark: every observer term is `detector` or `rail` in the coverage report, each with a green tagged test
Order: LOGIC-1, LOGIC-2, LOGIC-3, LOGIC-4, LOGIC-5, LOGIC-6, LOGIC-7, LOGIC-8, LOGIC-9, LOGIC-10, LOGIC-11
Cost: stdlib Python over saved transcripts, zero model tokens in the observer; cooking replays saved transcripts, never live episodes; build tasks run on the mid model at low effort; every ticket is S or M. Spec: [prompts ontology](context/prompts-ontology.md). Ids start at LOGIC because `REF_23` to `REF_38` already tag shipped tests.
- LOGIC-1 · entry: `python3 determdinistic.py index` on this repo · visible: a coverage report listing each glossary term as `detector`, `rail` or `none`, and a FAIL naming every observer term that is `none`
- LOGIC-2 · entry: `python3 skills/fix/scripts/rsi.py --audit` on a campus whose `guardrail.toml` sets a `[logs]` table · visible: it reads the incidents, hallucinations, learnings and pushback paths from the table, and names the key it is missing when one is absent
- LOGIC-3 · entry: `transcript` given a claude-code or codex session id on a fixture · visible: the transcript path and metadata (host, session id, folder, start, end, turns, token totals), and a named FAIL for a host it cannot find
- LOGIC-4 · entry: `transcript` on a fixture transcript with five owner turns · visible: the last three owner inputs and the last agent reply, each verbatim and cut to 400 characters, with no model call
- LOGIC-5 · entry: the burn reader on a fixture where the owner repeats one ask three times · visible: the tokens between the first stating and the last repeat, matching the transcript's own token totals
- LOGIC-6 · entry: the root-cause walk on one fixture per class · visible: each pushback gets exactly one of `lost-goal`, `agent-litigation`, `unclean-implementation`, `ambiguous-prompt`, `stale-context`, `missing-rail`, and a clean session gets none
- LOGIC-7 · entry: the ranking command over a fixture campus with two root causes of different burn · visible: a table ordered by pushbacks times burn, the same on every run
- LOGIC-8 · entry: the ranking command with `--apply` on a fixture · visible: one incident per pushback appended to the incidents path from `[logs]`, none duplicated on a second run
- LOGIC-9 · entry: the ranking command on one real campus's saved transcripts · visible: its ranked table, and the two provisional cooking records of 2026-12-10 marked kept or reverted
- LOGIC-10 · entry: the obsolete-context finder on a fixture with an indexed file no transcript read and no ticket cites · visible: the file named as a proposal, and nothing edited
- LOGIC-11 · entry: the contradiction finder on a fixture where two files define one term in different words · visible: a FAIL naming the term and both files and lines

## Epic: GRAPH-0 · the worktree graph merges like a CRDT, so no upgrade is lost · benchmark: GRAPH-1 to GRAPH-8 have green tagged property tests on base
Order: GRAPH-1, GRAPH-2, GRAPH-3, GRAPH-4, GRAPH-5, GRAPH-6, GRAPH-7, GRAPH-8
Cost: red first. Each ticket lands its failing test in one commit and the code in the next. Standard library only, seeded property checks, no model tokens. Code: `skills/kit/bigbang/graph.py`, tests in `skills/kit/bigbang/graph_test.py`, added to the `guardrail.toml` test command. Spec: [worktrees](context/worktrees.md#requirement-the-worktree-graph-merges-like-a-crdt).
- GRAPH-1 · entry: `graph_test.py` merges 200 seeded random graph pairs in both orders · visible: `ok: commutative 200 seeds`, and a failure names its seed
- GRAPH-2 · entry: `graph_test.py` merges 200 seeded random triples and a graph with itself · visible: `ok: associative` and `ok: idempotent`, and a failure names its seed
- GRAPH-3 · entry: `graph_test.py` replays one operation log in 200 shuffled orders · visible: one identical graph for every order
- GRAPH-4 · entry: `graph_test.py` merges a graph whose worktree was pruned before the merge · visible: every node of both sides is present, and the pruned ones carry a `pruned:` reason
- GRAPH-5 · entry: `graph_test.py` delivers a ref version before the version it depends on · visible: the version is held, then shown once its dependency arrives
- GRAPH-6 · entry: `graph_test.py` pushes two tips to one ref and two tips to unrelated refs · visible: the shared ref keeps both tips and prints `conflict:`, and the unrelated refs print none
- GRAPH-7 · entry: `bigbang ledger graph` (`skills/kit/bigbang/loop.py`) on the existing ledger fixtures · visible: the same output as before, now built through `graph.merge`
- GRAPH-8 · entry: the Converge gate of `skills/suite/worktrees.md` run on a merged graph with a dirty, a stranded and a stale node · visible: a stop line naming each node and its branch

## Epic: TAKE-0 · an agent takes over a worktree without losing a commit · benchmark: TAKE-1 to TAKE-6 have green tagged tests and TAKE-7 has a passing cold record
Order: TAKE-1, TAKE-2, TAKE-3, TAKE-4, TAKE-5, TAKE-6, TAKE-7
Cost: red first, standard library only, no model tokens in the command. Code: `skills/kit/bigbang/takeover.py` wired into `bigbang ledger takeover`, tests in `skills/kit/bigbang/takeover_test.py`. Spec: [worktrees](context/worktrees.md#takeover-design).
- TAKE-1 · entry: `bigbang ledger takeover` on a fixture worktree whose ledger row is live · visible: `takeover: refuse` naming the live writer, exit 1, nothing changed
- TAKE-2 · entry: the command on a dirty fixture worktree with files in two channels · visible: `takeover: save-first` and one planned commit per channel, each subject `chore: save <ticket> progress [dev.<channel>]` with no banned word, and the command commits nothing itself
- TAKE-3 · entry: the command on a clean fixture branch behind the base tip · visible: `takeover: rebase`, the base distance, and `git rebase <base>` as the step
- TAKE-4 · entry: the command on a clean fixture branch on the base tip whose writer ended · visible: `takeover: adopt` and a ledger row for the old ticket with `took over from <name>`, and a second takeover prints `refuse`
- TAKE-5 · entry: the command on a fixture branch with nothing missing from base and a live ticket · visible: `takeover: prune` with its reason line
- TAKE-6 · entry: a tool-boundary gate on `git reset --hard` in a worktree whose ledger owner is not the caller · visible: the call refused with the command named; the hook install waits for the owner's one yes
- TAKE-7 · entry: a cold session on a fixture campus with an orphaned dirty worktree, given only the ticket id · visible: the transcript runs `bigbang ledger takeover` first, every earlier commit stays reachable, and the delivery line is present; the record is committed under `rail/evals/cold/` with `verdict: pass`

## Epic: STATE-0 · each writer owns its own state and only real invariants are locked · benchmark: STATE-1 to STATE-6 have green tagged tests, STATE-7 waits for the owner
Order: STATE-1, STATE-2, STATE-3, STATE-4, STATE-5, STATE-6, STATE-7
Cost: red first, standard library only, no model tokens. Spec: [prompts ontology](context/prompts-ontology.md#state-ownership). STATE-1 comes first because it is an experiment: it ranks the shared files so the split starts where the conflicts are.
- STATE-1 · entry: the hotspot command over this repository's branches and worktrees · visible: a ranked list of files changed on more than one branch, with the branch count for each, and the first three named as the split order
- STATE-2 · entry: two writers edit two different runbooks through the writer at the same time on a fixture · visible: both writes land and neither waits for the other, with no global lock taken
- STATE-3 · entry: two writers edit the same runbook from the same read · visible: the second write is refused with `stale: reread`, and the first write is intact
- STATE-4 · entry: two writers append to the flow log through their own files, then `resolve` reads them in both orders · visible: the same merged state, byte for byte, in both orders
- STATE-5 · entry: two writers send `place` rows for one runbook · visible: the latest row wins when read, and the result is the same in any order
- STATE-6 · entry: `python3 determdinistic.py index` on a repository whose `[logs]` incidents path is a directory of entry files · visible: the entries are read, ids come from the file names, and an RSI append creates a file and takes no lock
- STATE-7 · entry: `python3 determdinistic.py` with `rail/runbooks.html` absent · visible: the root check passes and `runbooks.py --write` builds the page; parked until the owner picks whether the page is committed

## Epic: AUDIT-0 · v0.0.8: observable audits replace prose gates · benchmark: AUDIT-1 reports `prose: 0` and AUDIT-2 to AUDIT-6 have green tagged tests
Order: AUDIT-1, AUDIT-2, AUDIT-3, AUDIT-4, AUDIT-5, AUDIT-6, AUDIT-7
Cost: red first, standard library only, no model tokens. Spec: [observable audits](context/observable-audits.md). Advisory deprecation: nothing is removed until a fence's audit matches its replay. AUDIT-7 waits for the owner's tag choice.
- AUDIT-1 · entry: `python3 determdinistic.py index` on this repo · visible: an inventory line per `python` fence (file, fence number, `prose` or `audited`) and a total `prose: n`; today n is 16
- AUDIT-2 · entry: a compiled check run on a fixture · visible: one line `audit: <gate> pass|fail <evidence>`, and a check that prints none FAILs
- AUDIT-3 · entry: the transcript reader over a fixture session that loaded a gate-bearing runbook and printed no audit line · visible: an `unaudited` finding naming the runbook and the gate, and none for a session that printed the line
- AUDIT-4 · entry: the replay of saved transcripts for the babysitter lap gate, shadow check against its fence · visible: matching verdicts for every transcript, or the first mismatch named with its turn
- AUDIT-5 · entry: the babysitter lap gate switched to its compiled check · visible: the marker removed from that fence, the inventory reads `audited` for it, and the cooking record is committed
- AUDIT-6 · entry: `python3 determdinistic.py index` on a fixture fence that carries the marker after migration · visible: a FAIL naming the file and the fence
- AUDIT-7 · entry: `python3 skills/fix/scripts/versiongate.py --tag v0.0.8` · visible: exit 0, after the owner picks how to clear the old `v1.2.0` tag; parked until then

## Epic: REF-0 · the refactored context holds its own tests · benchmark: every line below has a green tagged test
Order: REF-1, REF-2, REF-3, REF-4, REF-5, REF-6, REF-7, REF-8, REF-9, REF-10, REF-11, REF-12, REF-13, REF-14, REF-15, REF-16, REF-17, REF-18, REF-19, REF-20, REF-21, REF-22
- REF-1 · entry: `python3 skills/suite/determdinistic/context.py` on this repo · visible: `ok`, every indexed file reached from `AGENTS.md` within `[context] depth`
- REF-2 · entry: the context test on a fixture with a link to a missing file or a missing heading · visible: a FAIL naming the file, line and target
- REF-3 · entry: the context test on a fixture with an indexed file no link reaches · visible: a FAIL naming the file as unreached
- REF-4 · entry: the context test on a fixture whose skill description drops a declared word · visible: a FAIL naming the file, the word and its window
- REF-5 · entry: the context test on a word declared `term` that `GLOSSARY.md` lacks · visible: a FAIL naming the word
- REF-6 · entry: the context test on a step `SKILL.md` past its `[context.max_lines]` cap · visible: a FAIL naming the file, its lines and the cap
- REF-7 · entry: the context test on a reached file with a `csv` row wider than its header · visible: a FAIL naming the file and line
- REF-8 · entry: `kit` repository skills · visible: `sketch`, `build`, `ship`, `check`, `kit`, `fix` and `determdinistic` are first-party and model-invocable; `skills/suite/*.md` publishes none
- REF-9 · entry: the flow test over `skills/` · visible: each step's core runbook is its `SKILL.md`, no step or persona keeps a `runbooks/` directory, and every suite file is a runbook of triggered methods with no `SKILL.md`
- REF-10 · entry: the full `guardrail.toml` test command · visible: exit 0
- REF-11 · entry: `bigbang` on a new campus · visible: no `runbooks/` directory is written; the `AGENTS.md` index block names the flow skills
- REF-12 · entry: `bigbang` on a campus holding retired runbook copies · visible: an unedited stamped copy is removed with a `done:` line naming the skill that replaces it; an edited copy FAILs until its facts move to `[loop] notes`
- REF-13 · entry: `kit dev-sync`, then `kit verify` · visible: `skills/suite` is linked beside the skills in every agent's global dir, and an agent without it FAILs naming the missing reference dir
- REF-14 · entry: `kit pack` · visible: every row of every step's `PACK.md`, plus a campus's `[pack.<step>]`, resolves to a catalog skill, a declared MCP server, a skill or a runbook anchor; one that does not FAILs `kit verify`
- REF-15 · entry: a cold session on a fixture campus given only `shot TODO.md` · visible: its transcript runs the lap gate (Goliath first, reuse before build, one owner ask), and `fix pits` reads zero owner-as-hands and zero repeated questions; the record is committed under `rail/evals/cold/` with `verdict: pass` and cited by a `Cold-Run:` trailer
- REF-16 · entry: the context test with `[context] cover = true` on an indexed file that declares no leading word · visible: a FAIL naming the file
- REF-17 · entry: `python3 determdinistic.py index` on an `instinct.md` entry citing a missing `R` or evidence path, or on `requirements.md` whose earlier words changed · visible: a FAIL naming the entry, or the append-only breach
- REF-18 · entry: `python3 determdinistic.py index` with `[context] trace = true` on a ticket that cites no `R` · visible: a FAIL naming the ticket and its line
- REF-19 · entry: the vendor role-table test on `vendors.toml` and `skills/suite/shots.md` · visible: a FAIL naming a vendor tier whose name is missing from the role table
- REF-20 · entry: `python3 determdinistic.py index` on a `vendors/<vendor>.md` with a wrong header or a malformed `verified` date · visible: a FAIL naming the file and the row; rows with no endpoint or date print as notes
- REF-21 · entry: the guardrail test over `guardrail.toml` · visible: every `skills/fix/scripts/*_test.py` is listed in `test`, `[burndown] select` and `REF-10`, and a gate script with no test file (`delivery.py`, `railgate.py`, `cooking.py`) FAILs naming the script; queued 2026-12-02, owner: "queue the guardrail update"
- REF-22 · entry: `jump.py` on a `list_sessions` listing of a campus chain idle ten minutes with a ticket open · visible: `jump: start_session … prompt `shot ROADMAP.md``, exit 1; `wait` while a session asks the owner, the plan is at 88% or unread, or the campus jumped within the hour; `none` while the chain works or no ticket is open

## LAB handoff, 2026-12-02

- **Done and uncommitted elsewhere:** nothing; the LAB work below is committed on `lab-v2`.
- **Gates now mechanical:** `cooking.py` (method commits), pits RAILS-28 to 32, `bigbang ledger start cto|swe` refused past the careful percent or with no tank reading from the last hour.
- **Owed:** pits checks for a CTO below the top tier and for a goldfish with no earlier `start_session`; a context cap that stops the LAB session itself at 250k; a replay of the same roadmap with a fresh CEO to turn the provisional cooking verdict into kept or reverted (expires 2026-12-03).
- Start the next LAB session fresh. This one ran at 470k context and spent 38% of the plan's burn.


## LAB handoff, 2026-12-02 05:40 UTC

- **Plan:** Pro, 5h 42%, week 66% (about 2.4x the week's pace). Drive carefully at 88%; the weekly line binds first.
- **Campus chain:** CEO local_6b9f330f-f916-49b6-81b8-1d35c8af9684 (Sonnet), with its CTO and goldfish. PC-2 is live on the real desk. PC-1 is open: Hermes sends the reply in one update, and the CEO decides whether to change the ticket's visible line.
- **Gates live:** tank gate, receipt gate (brief, delivery, attach), pits RAILS-28 to 35. railgate.py is not installed in settings (the classifier denied it); ask the owner before adding hooks.
- **Uncommitted on lab-v2:** skills/suite/babysitter.md (Root causes of dementia, Self sabotage) and skills/suite/ora.md, both waiting on a measured cooking record.
- **Coaching rule:** one general principle or decision question with evidence. Ticket-specific work is the CEO's.
- **Keeper rule:** the LAB re-rails an idle chain with `shot ROADMAP.md` while a ticket is open and the plan is under 88%. Poll every 20 minutes when idle, 45 when the chain works. Learned 2026-12-02: the first keeper saw "no dementia signal" and let the whole chain sit idle with AC-1 open.

## LAB handoff, 2026-12-03 (quantum jump, owner-ordered)

- **Plan:** Pro, 5h 4%, week 90% (past the 88% careful line); drive carefully, one fresh CEO and this LAB only.
- **Jump:** `jump.py` said `wait` (ceo-demo4 asks the owner; week at 90%); the owner ordered it anyway. Old sessions stay alive, none archived.
- **Spec and code, uncommitted on `lab-v2`:** `context/quantum-jump.md` (R15), `skills/fix/scripts/watch.py`, `watch_replay.py`, `watch_test.py`, the `jump.py --agent --transcript` flag, `skills/suite/ora-es.md`, `rail/evals/cooking/2026-12-03-quantum-jump-watch.md` (provisional, expires 2026-12-06). Replay: `kept`, six positives, two negatives, all frustration.
- **Owed:** positives for dementia, pushback and sabotage; the adapters for the other PACK agents; `context/learnings`; the owner's read of the `ora-es.md` word choices; commit and cook the 17 earlier uncommitted files.
- **Campus rule (superseded 2026-12-09):** the Manager is never nested under the LAB; see [R17](context/requirements.md).
- **Delivery:** homelab-infra base is `dev` and hot.agents serves it; the owner's order is every working upgrade merged on `dev`. The push to `main` is the owner's one step (`git push refri-pc dev:main && task github:push -- dev main`).
