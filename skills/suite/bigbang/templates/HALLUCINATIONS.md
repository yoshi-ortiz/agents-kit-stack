# Hallucinations

Before acting on a remembered fact, check it against the owner below. The owner wins.

| Claim about | Owner |
| --- | --- |
| project facts (base, test, limits, ticket ids) | `guardrail.toml` |
| the owner's requirements | `docs/specs/requirements.md` |
| ticket state | `bigbang` output (`burndown:` lines), never a tracker status |
| token cost of a session | `bigbang brief` `spend:` line (`.bigbang/pits.jsonl`) |
| token cost per vendor | `tanks/card.json` |

## Log

One dated entry per **hallucination**: a fact an agent stated or acted on that its owner above
contradicts. Newest first.

| Date | Claim | Truth and source | Rail that now checks it |
| --- | --- | --- | --- |
