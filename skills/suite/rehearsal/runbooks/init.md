# Runbook: init

Wire a project for Flow. Ends with a first headless journey that renders.

1. **Detect the stack.** Match the project against each `stacks/*/manifest.toml` `[detect]` list (`Package.swift` or `*.xcodeproj` → `swift`; `Cargo.toml` with `accesskit` → `rust-accesskit`; `package.json` with a web framework → `web`). A stack whose STACK.md says "planned" has no boilerplate yet: tell the user, and use `agent-desktop` for live checks meanwhile.
2. **Doctor.** `flow.py doctor --stack <stack>`. Report what is missing; continue only if required tools are present.
3. **Copy the boilerplate** listed under the manifest's `[boilerplate] files` into the app's sources. For Swift, see [stacks/swift/STACK.md](../stacks/swift/STACK.md), Wiring.
4. **Register one surface** in the boilerplate's registry, built from fixtures only (no network, no live data, no `Date()`), and give the controls a journey will touch a part name.
5. **Write `.flow/config.toml`:**
   ```toml
   [project]
   stack = "swift"

   [build]
   command = "./build.sh --dev"          # whatever builds a debug binary

   [journey]
   command = "build/MyApp.app/Contents/MacOS/MyApp"   # the binary FlowStage runs in
   ```
   Add `build/flow/` to `.gitignore`. Commit `.flow/` (journeys, goldens, accept.txt, ratings.json, ledger.md).
6. **Write a first journey**, `.flow/journeys/smoke.journey`: `stage`, one `shot`, `poster`.
7. `flow.py run smoke --rerun`. It runs `[build]` first; a failed build ends the run with its `error:` lines.

| Result | Do |
|---|---|
| `rehearsal passed` or only gate lines | Done; read the frame, then [stage.md](stage.md) or [journey.md](journey.md) |
| `journey runner exited …` | Read `build/flow/smoke/app.log`; usually the runner call is missing at launch or the surface is not registered |
| `the journey wrote no frames` | The binary is not the one with FlowStage compiled in (it compiles only in debug or with `-D FLOW_STAGE`) |
| `nondeterministic:` | Something unfrozen reached the surface: a clock, random value, live data, animation |
