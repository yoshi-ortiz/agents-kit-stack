# Sketch pack

What the sketch step loads on demand, never at startup. `kit <skill>` loads a catalog skill; `mcp:<name>`
is a server declared in [kit's PACK.md](../kit/PACK.md). A campus adds rows with `[pack.sketch]` in its
`guardrail.toml`.

```csv
load,when
matt-pocock:grilling,the owner's idea still has open decisions
matt-pocock:research,a choice needs outside evidence
anthropic:frontend-design,prototyping a visible surface
determdinistic,reading the backlog through the ORM or the domain index
mcp:chrome-devtools,capturing a prototype headless at desktop and phone width
```
