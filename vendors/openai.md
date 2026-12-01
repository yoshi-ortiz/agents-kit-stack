# OpenAI

Codex's models and harness docs, by version. Tiers and the CEO, CTO and goldfish mapping: [spec](../skills/kit/specs/vendors/openai.md).

```csv
model,version,doc,endpoint,coaching,verified
gpt-6.2-sol,6.2,model list,codex debug models,top tier: CTO and CEO; 500k context against the 250k handoff cap,2026-12-01
gpt-6.2-astra,6.2,model list,codex debug models,top tier: CTO and CEO; 272k context: hand off before 250k,2026-12-01
gpt-6.1-terra,6.1,model list,codex debug models,mid tier: goldfish at low effort,2026-12-01
gpt-6-luna,6,model list,codex debug models,small tier: boilerplate and CLI chores only,2026-12-01
codex,,docs map,https://learn.chatgpt.com/docs/llms.txt,fetch the map first; every page has a Markdown twin at /docs/<slug>.md,2026-12-01
codex,,AGENTS.md instructions,https://learn.chatgpt.com/docs/agent-configuration/agents-md.md,Codex reads AGENTS.md: the digest in it is the whole startup context,2026-12-01
codex,,skills,https://learn.chatgpt.com/docs/build-skills.md,keep a skill explicit-only through agents/openai.yaml,2026-12-01
codex,,subagents,https://learn.chatgpt.com/docs/agent-configuration/subagents.md,a goldfish is a Codex subagent under the CTO,2026-12-01
codex,,config reference,https://learn.chatgpt.com/docs/config-file/config-reference.md,MCP servers and rules live in .codex/config.toml,2026-12-01
```

`verified` is the date the endpoint or command was last read: `codex debug models` on 2026-12-01 for the model rows, and the
docs map fetched the same day (HTTP 200) for the rest. The four page endpoints are listed in that map and have not been
fetched one by one.
