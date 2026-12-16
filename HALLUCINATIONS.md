# Hallucinations

Before acting on a remembered fact, check it against the owner below. The owner wins.

| Claim about | Owner |
| --- | --- |
| project facts (base, test, limits, ticket ids) | `guardrail.toml` |
| the owner's requirements | `context/requirements.md` |
| ticket state | `bigbang` output (`burndown:` lines), never a tracker status |
| token cost of a session | `bigbang brief` `spend:` line (`.harness/pits.jsonl`) |
| token cost per vendor | `.harness/tanks/card.json` |

## Log

One dated entry per **hallucination**: a fact an agent stated or acted on that its owner above
contradicts. Newest first.

| Date | Claim | Truth and source | Rail that now checks it |
| --- | --- | --- | --- |
| 2026-11-29 | A Codex session with 74 measured calls had zero owner turns and no tool results | Its response-item transcript contains six owner messages and tool outputs; replay through `fix pits` now reads them | RAILS-22: `test_RAILS_22_codex_turns_tools_and_repeated_questions_are_visible` |
| 2026-11-28 | `bigbang` is a command on PATH | no binary; it is `python3 ~/.agents/skills/kit/packages.py bigbang` (shell) | runbooks define the command on line 3 |
| 2026-11-27 | the ticket id `MVP-0a` matches `MVP-[0-9]+` | it does not; burndown failed for days (`bigbang` FAIL line) | babysitter: no burndown, no build |
