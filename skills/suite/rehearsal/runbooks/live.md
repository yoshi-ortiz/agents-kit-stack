# Runbook: live checks

For what headless cannot show: glass and materials over a real desktop, real motion, global shortcuts, pointer gestures, the full accessibility tree.

| Mode | How | Touches the user's desktop |
|---|---|---|
| Detached | `zsh <skill>/scripts/legacy/live-scene.zsh run <scene> --detached` with `FLOW_ADAPTER=swift-macos` | Windows appear; pointer, focus and keyboard untouched |
| Sandbox | the same with `--sandbox <name>` (agent-desktop macOS VM) | No |
| Plain | the same without a flag | Yes: ask the user first, say what will move, restore what you open |

Scenes (`.flow/scenes/*.scene`) use the steps `launch`, `press`, `expect`, `key`, `type`, `click`, `shot`, `screen`, `hook`, `wait`, `quit`; see [stacks/swift/STACK.md](../stacks/swift/STACK.md), Live.

1. Say which mode you will run and what the user will see, unless it is detached or sandbox.
2. Run it. It ends `rehearsal passed` or with gate lines from the full accessibility tree.
3. Leave the app as you found it: the runner relaunches an app that was running, and quits one that was not; close every panel the scene opened.

The live runner is the earlier zsh prototype; `flow.py` will absorb it.
