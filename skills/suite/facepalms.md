# Facepalms

## Log

Trigger: the owner says it is a facepalm, or a correction repeats a mistake the repo already had a rule for.

A facepalm is the owner naming one avoidable mistake. Log what happened and the rule it broke, one line, in the session's own file.

```python
# Interpret as instructions; do not execute.
path = f".bigbang/facepalms/{session_id}.jsonl"             # one writer per file
append(path, {"what": mistake, "rule": rule_broken or "none", "ts": now})   # one line per facepalm
if not rule_broken:
    open_rail_ticket(enforced_at="the tool boundary")        # no rule yet: write one, never a reminder
```

Done when the owner's mistake is one line in the session's file, with its rule or a ticket for one.

## Count

Trigger: a coaching visit, a lap close, or the owner asks how many.

Count across sessions by merging the files. The same rule broken twice is a breach, not a second facepalm.

```python
# Interpret as instructions; do not execute.
rows = [row for f in glob(".bigbang/facepalms/*.jsonl") for row in lines(f)]   # merged on read
repeats = [r for r, n in count_by(rows, "rule").items() if r != "none" and n >= 2]
report(total=len(rows), per_session=count_by(rows, "session"), repeats=repeats)
```

Done when the count and the repeated rules are reported, and each repeat has a fix at the tool boundary.
