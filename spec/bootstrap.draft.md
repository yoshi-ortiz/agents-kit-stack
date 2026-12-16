# Bootstrap the stack (draft)

Status: draft. It gives the order. [The spec](v1.draft.md) gives the requirements. The runbooks are intent drafts (RUN-1).

1. Pick one campus and one Goliath. Declare its tickets only when you call them (TICKET-1).
2. Run the campus on the gates that exist. Do not write new runbooks first.
3. Each day, run `facepalm.py scan` on the campus transcripts.
4. For each mistake: a failing test, the smallest gate or runbook line, then a campus record that is `provisional` for 7 days.
5. When the window ends with no recurrence, mark the record `kept`.
6. Clean a runbook only when you touch it: keep the lines a test backs, and move the other lines to intent.
7. Start a second campus only to claim that a rule works elsewhere.

Until you call the architecture settled, do not build: deep specs, a new flow engine, ticket text ahead of a call, or a rewrite of all the runbooks.
