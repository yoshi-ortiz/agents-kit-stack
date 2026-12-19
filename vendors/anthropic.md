# Anthropic

Claude models and the Claude Code harness, by version. Tiers and the CEO, CTO and goldfish mapping: [vendors.toml](../skills/kit/bigbang/vendors.toml); the other vendor is [openai](openai.md).

```csv
model,version,doc,endpoint,coaching,verified
claude-opus-5-5,5.5,prompting guide,https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5.md,"top tier (Architect, the CTO and babysitter; a promoted CEO may also run it): start at medium, its default, and measure; a text-only end_turn is a report, not done: keep a checklist and name open items; give elapsed time against a budget in multiagent runs",2026-12-01
claude-sonnet-5-5,5.5,prompting guide,https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5-5.md,"mid tier (CEO, and goldfish at low): at low or medium it may check in before the work is done and at low report done with no real check: tell it to carry work through and to run the tests or build",2026-12-01
claude-haiku-5-5,5.5,prompting guide,https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-haiku-5-5.md,"small tier (boilerplate and CLI chores): in a long agent prompt at low it can stop early: say 'keep working until everything asked is done'; budget_tokens returns a 400, use effort",2026-12-01
claude-fable-5-2,5.2,prompting guide,https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2.md,alias fable is not in a vendors.toml tier yet: default effort high; at low or medium it may end a turn by listing what is left: add a finish-the-whole-task line; say who owns the code or it adds to the structure,2026-12-01
claude,,docs map,https://platform.claude.com/llms.txt,fetch the map first; every page has a Markdown twin; the same docs are served by an MCP server at /docs/mcp,2026-12-01
claude-code,2.1.309,memory and AGENTS.md,https://code.claude.com/docs/en/memory,reads AGENTS.md itself only when no CLAUDE.md exists (v2.1.277 and later): keep CLAUDE.md as the one line @AGENTS.md so the digest loads first,2026-12-01
claude-code,2.1.309,skills,https://code.claude.com/docs/en/skills,"disable-model-invocation: true keeps a skill's description out of context; the default puts every description in context, so a catalog skill sets it",2026-12-01
claude-code,2.1.309,subagents,https://code.claude.com/docs/en/sub-agents,"a subagent's model is the per-invocation alias, then its definition, then CLAUDE_CODE_SUBAGENT_MODEL, then the main model: set model and effort in the definition",2026-12-01
claude-code,2.1.309,model config,https://code.claude.com/docs/en/model-config,"aliases are sonnet, opus, haiku and fable; a subagent on another model does not take the session's effort",2026-12-01
claude-code,,desktop actions,https://code.claude.com/docs/en/desktop.md,"sessions, PR and tool actions in the Code tab are summarized in anthropic/claude-code.desktop.md; in Auto or Bypass permissions a session is archived with no approval card",2026-12-18
```

`verified` is the date the endpoint was last read: the four prompting guides and the docs map fetched on 2026-12-01 (HTTP 200),
and the Claude Code pages read through Context7 the same day; `claude --version` reported 2.1.309. Cold behaviors are what each
guide says about a fresh, unattended session at the stated effort; a coaching line is a lead to test with a cold run, not a result.

Desktop app actions: [claude-code.desktop](anthropic/claude-code.desktop.md).
