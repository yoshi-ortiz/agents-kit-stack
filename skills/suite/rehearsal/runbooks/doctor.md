# Runbook: doctor

`flow.py doctor` (in a project) or `flow.py doctor --stack <stack>` (anywhere).

It prints, per tool in the stack's manifest, `✓` ready, `✗` required and missing, `·` optional and missing, with the install command; per MCP server, whether it is registered or stale, with the register command and its fully qualified tools (`server:tool`); the docs lookup order; and the stack's capabilities. It ends `doctor: ready` or `doctor: N required tool(s) missing`.

Tell the user what is missing and what it costs them (for example: no Xcode MCP means no `xcode:RenderPreview` fast previews). Never install a tool or register a server without their go-ahead.
