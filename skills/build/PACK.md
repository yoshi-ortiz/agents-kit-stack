# Build pack

What the build step loads on demand, never at startup. `kit <skill>` loads a catalog skill; `mcp:<name>`
is a server declared in [kit's PACK.md](../kit/PACK.md). A campus adds its stack's rows with
`[pack.build]` in its `guardrail.toml`.

```csv
load,when
ponytail,"writing any code: apply it to the whole change across interfaces, data and state"
ponytail-review,reviewing the diff before the receipt
matt-pocock:tdd,writing the red test
matt-pocock:diagnosing-bugs,the test is red for a reason the ticket does not name
matt-pocock:codebase-design,the ticket crosses a module seam
matt-pocock:handoff,a goldfish nears its context cap
mcp:tree-sitter,locating every site the ticket touches
mcp:context7,using a library or framework API
```
