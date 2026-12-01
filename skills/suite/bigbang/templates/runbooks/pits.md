# Pits (`fix/pits`)

Flow: check · Skill: fix

Use when: a shot needs a pit stop or its agent setup fails.
Reads: the failing steps, affected checkout and available usage transcripts.
Done when: the Fix Pits runbook proves the repair or names the exact remaining blocker.

Read the installed `fix` skill and its `runbooks/pits.md`; it owns diagnosis,
repair and verification. For transcript measurement run:

```bash
python3 ~/.agents/skills/fix/scripts/pits.py <transcript.jsonl>...
```

Existing `python3 ~/.agents/skills/kit/packages.py bigbang pits <transcript.jsonl>...`
commands delegate to the same implementation. Measurements remain in
`.bigbang/pits.jsonl` in the affected project.
