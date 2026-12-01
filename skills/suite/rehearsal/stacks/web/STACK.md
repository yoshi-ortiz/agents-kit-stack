# Stack: web (planned)

Real web apps. Invented marketing UI stays in Stageshow, which already films HTML; this stack is for a product's own pages.

Not built yet. The plan:

- **Stage and film:** Playwright, headless, Chromium and WebKit builds, with emulated color scheme and reduced motion and a fixed viewport and device scale. Where the app uses Stageshow's kit, its virtual clock makes motion deterministic.
- **Parts:** `data-part="<name>"`; UI SDK part names are used as-is when the app is built on it.
- **State:** `set` through the app's own test hooks; WebMCP tools (`document.modelContext`) where the app exposes them. WebMCP runs only behind Chromium origin trials, so it is a capability, not a requirement.
- **Tree:** Playwright's accessibility snapshot mapped to the AccessKit shape.
- **Inspection:** Chrome DevTools MCP (`chrome-devtools:take_screenshot`, `chrome-devtools:take_snapshot`, emulation, traces), started `--headless --no-usage-statistics`.
- **Real Safari:** `safaridriver` screenshots as a manual, never-golden tier: it has no headless mode and one session at a time. WebKit frames from Playwright are the reproducible ones.
- **Design references:** Figma frames through figma-context-mcp (`figma:get_figma_data` for layout and styles, `figma:download_figma_images` for the reference image), which needs only a Figma personal access token; it sends telemetry unless `FRAMELINK_TELEMETRY=off`.
