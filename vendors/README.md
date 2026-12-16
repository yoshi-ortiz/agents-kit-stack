# Vendors

Agentic endpoints that fetch each vendor's model and harness docs and specs. The index is by model version, so an agent
coaches the model it runs on. Fetched copies of those docs are the authoritative clones in [docs](../docs/README.md);
`CLAUDE.md`, `GEMINI.md` and the other root memory files point here.

One file per vendor, `vendors/<vendor>.md`, holding one CSV block of its models and one of its harness docs:

```csv
model,version,doc,endpoint,coaching,verified
```

- `model`, `version`: the family and the exact id an agent reads from its own harness.
- `doc`: what the endpoint serves (model card, prompting guide, tool-use spec, skill spec).
- `endpoint`: the URL an agent fetches; the clone lands in `docs/<vendor>/`.
- `coaching`: the LAB's prompt guidance for that model, in the leading words of [the glossary](../GLOSSARY.md).
  A vendor release supports the capability claim. A campus receipt establishes whether the guidance worked.
- `verified`: the date an agent last fetched the endpoint and read it.

A row with no `endpoint` or `verified` date is a declaration, not evidence: the index gate lists it as unverified.

The [campus behavior entry](../skills/babysit/MODEL.md) is shared across agents. Use this vendor layer and the
[host shot routes](../skills/suite/fat/shots.md) for the effective model, context loading, launch, wait, transcript and
hook support. Record proof for each host separately. A successful launch or imported file does not prove a gate ran.

Per-host guard numbers (slang risk 0 to 1, and the input tokens a turn may use with no commit before flat-burn blocks it) are rows in [guards.csv](guards.csv). Every row is a hand-set default until a replay verifies it.

Indexed vendors: [anthropic](anthropic.md), [cursor](cursor.md), [google](google.md), [openai](openai.md), [xai](xai.md).

OKF v0.2 vendor behavior indexes (progressive disclosure): [google/behaviors](google/behaviors.md), [openai/behaviors](openai/behaviors.md).

File suffixes under `vendors/<vendor>/raw/`: `.okf.md` for OKF v0.2 concept documents (picked up by `*.md` globs and `context.py`), `.md.txt` for raw inert fetched snapshots, and `.md.html` for generated HTML views (never `.okf.txt` / `.ofk.txt`).
Always read `vendors/*.md` for current model IDs before running external web searches; never seed queries with older model numbers.
