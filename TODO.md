# TODO

The refactor's test spec. Each line is one test that must hold on `lab-v2`: `entry:` is what runs it,
`visible:` is what passes. A line is done only when its tagged test (`_<tid>_`) is green on base; this page
never says so itself. Steer by chat; edits land with `Owner-Approved: <owner>`.

## Epic: REF-0 · the refactored context holds its own tests · benchmark: every line below has a green tagged test
Order: REF-1, REF-2, REF-3, REF-4, REF-5, REF-6, REF-7, REF-8, REF-9, REF-10, REF-11, REF-12, REF-13, REF-14, REF-15, REF-16, REF-17, REF-18, REF-19, REF-20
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

## LAB handoff, 2026-12-02

- Done and uncommitted elsewhere: nothing; the LAB work below is committed on `lab-v2`.
- Gates now mechanical: `cooking.py` (method commits), pits RAILS-28 to 32, `bigbang ledger start cto|swe` refused past the careful percent or with no tank reading from the last hour.
- Owed: pits checks for a CTO below the top tier and for a goldfish with no earlier `start_session`; a context cap that stops the LAB session itself at 250k; a replay of the same roadmap with a fresh CEO to turn the provisional cooking verdict into kept or reverted (expires 2026-12-03).
- Start the next LAB session fresh. This one ran at 470k context and spent 38% of the plan's burn.

