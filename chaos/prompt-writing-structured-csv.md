# Prompt Writing & Structured CSV

Every **method** in **reciPYs** eliminates **waste** by pairing direct prose with structured **csv** blocks, Python gates, and deterministic validation ([GLOSSARY.md](../GLOSSARY.md), [recipys.md](../skills/suite/determdinistic/recipys.md)). This reference synthesizes primary vendor prompting guides, tabular serialization benchmarks, and `cyber-skills` rails.

## 1. Prompt Architecture Patterns (Primary Vendor Guidance)

```csv
vendor,pattern,mechanism,primary_source
Anthropic,"XML tag boundaries","Wrap instructions (<instructions>), data (<data>), and examples (<examples><example>) in descriptive lowercase tags to prevent instruction/data bleed and simplify extraction.",https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/overview
Anthropic,"Directness and role clarity","State objectives, constraints, and fallback behavior outright without conversational fluff; calibrate effort rather than token-budget hacks.",https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/overview
OpenAI,"Delimiters and prefix caching","Separate untrusted/variable text with delimiters (triple quotes, XML tags, ###, ---); keep stable repo instructions in the prefix and append active frontier/evidence last.",https://platform.openai.com/docs/guides/prompt-engineering
OpenAI,"Native Structured Outputs","Use JSON Schema with strict: true (or Pydantic/Zod) for machine-readable responses instead of prompt-only JSON formatting.",https://developers.openai.com/api/docs/guides/structured-outputs
Google,"Long-context anchoring","Place data context first, bridge with an explicit transition anchor, and put task constraints and active errors last to counter lost-in-the-middle drift.",https://ai.google.dev/gemini-api/docs/prompting-strategies
Google,"Few-shot and many-shot tables","Provide consistent input/output examples for CSV/table transforms and explicitly specify how to handle blank or missing cells.",https://ai.google.dev/gemini-api/docs/prompting-strategies
```

Local vendor logs in [anthropic.md](../vendors/anthropic.md), [openai.md](../vendors/openai.md), and [google.md](../vendors/google.md) reinforce these patterns for agentic runs: keep stable rules in the cached prefix, put the active frontier and failing check at the end, and require read-before-write grounding.

## 2. Format Trade-Offs: CSV vs. JSON, YAML, Markdown Tables, XML, and TOON

```csv
format,token_economy,flat_table_accuracy,nested_data_support,parseability_and_validation,primary_source
CSV,"Highest on flat data (header once, no braces or repeated keys; ~30-60% fewer tokens than JSON, ~5-10% leaner than TOON).","High for single-level lookups when headers are intact and comma-bearing fields are quoted.","Fails on multi-level hierarchies without lossy flattening.","Deterministic via stdlib csv.reader; fails if unquoted commas or ragged columns appear.",https://toonformat.dev
TOON,"~40-50%+ savings vs. JSON on semi-uniform arrays; ~5-10% more tokens than pure CSV on flat tables.","High on uniform arrays; explicit [N]{fields} header reduces syntax noise.","Supports moderate nesting via YAML-like indentation; breaks on irregular trees.","Requires TOON-specific parser; less ubiquitous than JSON/CSV.",https://toonformat.dev
Markdown table,"Moderate (pipe | and separator dashes add token overhead vs. CSV).","Strong on multi-table QA because web pretraining heavily covers Markdown tables.","Poor for nested structures or multi-line cells.","Fragile regex/pipe splitting; struggles with escaped pipes or merged spans.",https://arxiv.org/abs/2305.13062
YAML,"Moderate-to-high (~20-30% fewer tokens than JSON by dropping braces/quotes).","Good for key-value configs, less compact than CSV for uniform rows.","Good for nested hierarchies.","Indentation-sensitive; whitespace drift can break strict YAML parsers.",https://arxiv.org/abs/2305.13062
XML,"Low (verbose opening and closing tags per element).","Moderate; strong structural boundaries help isolation but cost tokens.","Strong hierarchical nesting.","Strict DOM/XML parsing, though LLMs may emit unclosed tags unless constrained.",https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/use-xml-tags
JSON,"Lowest (repeats every key per row plus braces, quotes, and colons).","Degrades on large flat tables due to syntax noise; strong when schema-constrained.","Gold standard for deep hierarchies and irregular objects.","100% deterministic with native Structured Outputs (strict: true / responseSchema).",https://developers.openai.com/api/docs/guides/structured-outputs
```

Key empirical findings from primary benchmarks:
- **Format sensitivity is real:** *Table Meets LLM* ([arXiv:2305.13062](https://arxiv.org/abs/2305.13062)) shows Structural Understanding Capabilities (SUC) shift substantially across CSV, JSON, XML, Markdown, HTML, and XLSX, and *FormatSpread* ([arXiv:2310.11324](https://arxiv.org/abs/2310.11324)) quantifies large accuracy swings from meaning-preserving formatting changes alone.
- **Flat vs. hierarchical split:** Pure CSV maximizes token economy and flat lookup clarity ([recipys.md](../skills/suite/determdinistic/recipys.md), [toonformat.dev](https://toonformat.dev)), Markdown tables aid multi-table text-integrated QA ([arXiv:2305.13062](https://arxiv.org/abs/2305.13062)), and JSON (ideally API-constrained via Structured Outputs) is required for nested or irregular data ([developers.openai.com](https://developers.openai.com/api/docs/guides/structured-outputs)).

## 3. Structured CSV Rules in `cyber-skills`

The LAB standardizes structured prompt data on fenced `csv` blocks inside **reciPYs** ([recipys.md](../skills/suite/determdinistic/recipys.md)) and enforces syntax deterministically via [context.py](../skills/suite/determdinistic/context.py):

1. **Declare row semantics above the fence:** State in one line above the `csv` block whether rows are `rule`, `example`, or `data` ([recipys.md](../skills/suite/determdinistic/recipys.md)).
2. **Isolate untrusted input:** Put external or user-supplied rows in a `data` block and never read them as instructions ([recipys.md](../skills/suite/determdinistic/recipys.md), [platform.openai.com](https://platform.openai.com/docs/guides/prompt-engineering)).
3. **Minimal quoting, one value per cell:** Quote only fields containing a comma or a quote; keep one value per cell and choose decision-legible headers such as `signal,action,because` ([recipys.md](../skills/suite/determdinistic/recipys.md)).
4. **Include contrasting rows:** Add a boundary-clarifying row wherever two cases are easy to confuse ([recipys.md](../skills/suite/determdinistic/recipys.md)).
5. **Validate every fence deterministically:** `context.py` (`csv_blocks` and `check`) extracts every fenced `csv` block outside other fences, parses it with Python's `csv.reader`, and fails if any row's column count differs from the header ([context.py](../skills/suite/determdinistic/context.py)).
