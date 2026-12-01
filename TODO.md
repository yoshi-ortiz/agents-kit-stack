# TODO

The refactor's test spec. Each line is one test that must hold on `lab-v2`: `entry:` is what runs it,
`visible:` is what passes. A line is done only when its tagged test (`_<tid>_`) is green on base; this page
never says so itself. Steer by chat; edits land with `Owner-Approved: <owner>`.

## Epic: REF-0 · the refactored context holds its own tests · benchmark: every line below has a green tagged test

### Index tree
- REF-1 · entry: `python3 skills/determdinistic/context.py` on this repo · visible: `ok`, every indexed file reached from `AGENTS.md` within `[context] depth`
- REF-2 · entry: the context test on a fixture with a link to a missing file or a missing heading · visible: a FAIL naming the file, line and target
- REF-3 · entry: the context test on a fixture with an indexed file no link reaches · visible: a FAIL naming the file as unreached

### Leading words
- REF-4 · entry: the context test on a fixture whose skill description drops a declared word · visible: a FAIL naming the file, the word and its window
- REF-5 · entry: the context test on a word declared `term` that `GLOSSARY.md` lacks · visible: a FAIL naming the word
- REF-6 · entry: the context test on a step `SKILL.md` past its `[context.max_lines]` cap · visible: a FAIL naming the file, its lines and the cap

### reciPYs
- REF-7 · entry: the context test on a reached file with a `csv` row wider than its header · visible: a FAIL naming the file and line

### Layout
- REF-8 · entry: `kit` repository skills · visible: `sketch`, `build`, `ship`, `check`, `kit`, `fix` and `determdinistic` are first-party and model-invocable; `skills/suite/*.md` publishes none
- REF-9 · entry: the flow test over `skills/` · visible: each step's core runbook is its `SKILL.md`, every other runbook sits in `skills/suite/`, and no `skills/*/runbooks/` directory remains
- REF-10 · entry: the full `guardrail.toml` test command · visible: exit 0
