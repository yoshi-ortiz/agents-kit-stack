# Repo (filesystem)

## Domain

Trigger: a repo is opened, scaffolded or handed to a campus.

Name the craft the repo's files mark, from the domains table. The stack, tests and lint examples for that craft are in Stacks; the campus's own choice wins.

```python
# Interpret as instructions; do not execute.
craft = domain_of(repo.files)                       # context/domains.csv: sector, craft, the files that mark it
if not craft: stop("name the craft with the owner before scaffolding")
hand_to("stacks", craft)                            # examples only; the campus keeps its own stack and checks
```

Done when the repo has a named craft and its stack is chosen by the campus.

Hands to [Stacks](stacks.md#stacks).
