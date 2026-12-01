# Stack: agent-desktop (any desktop app, and sandboxes)

Live only: `FLOW_ADAPTER=agent-desktop` in `.flow/config.sh`, or `--sandbox <name>` with the live runner (`scripts/legacy/live-scene.zsh`). This adapter drives the app through [vercel-labs/agent-desktop](https://github.com/vercel-labs/agent-desktop) (Apache-2.0), a CLI that reads the OS accessibility tree on macOS (AX), Windows (UI Automation) and Linux (AT-SPI), and acts on refs. It is headless by default: "Ref actions use the accessibility API without moving the pointer or taking focus" (its README). Flow never passes `--headed`.

## When to use it instead of swift-macos

- **A sandbox.** `agent-desktop sandbox` runs a macOS VM on Apple Silicon. Every Flow call becomes `agent-desktop sandbox exec <name> -- …`, so nothing appears on the user's desktop. `screen` shoots the guest's display, so you get glass over a clean desktop with none of the user's windows.
- **Another OS, or an app without its own runbook.** The same scene format and gate work through agent-desktop's tree.
- Stay on `swift-macos` for menu bar apps on agent-desktop 1.3.1: it does not list a status item's panel window. Tested on Mac Toys: `list-windows` returned none. 1.4.0's changelog adds "macOS floating/panel windows and popovers" to `list-surfaces`, which may close this gap. Upgrade with `npm install -g agent-desktop@latest`.

## Setup

```sh
npm install -g agent-desktop       # or brew install agent-desktop
agent-desktop status               # accessibility and screen_recording must be "granted"
flow init agent-desktop            # then set FLOW_APP, FLOW_APP_NAME (from `agent-desktop list-apps`)
```

## Sandbox, once (from agent-desktop's `sandboxes/macos` docs)

```sh
agent-desktop sandbox install macos
agent-desktop sandbox create base --provider macos --set ipsw=latest   # the guest must run the macOS your app targets
agent-desktop sandbox start base                                       # opens the guest window
```

In the guest, a person has to: finish macOS setup and turn on automatic login, run `sh "/Volumes/My Shared Files/guest-setup.sh"`, and switch on **agent-desktop-guest** under Accessibility and under Screen & System Audio Recording. Then make a clone to work in, which needs no setup and starts headless:

```sh
agent-desktop sandbox stop base
agent-desktop sandbox create work --provider macos --set from=base
agent-desktop sandbox start work
flow run smoke --sandbox work
```

Before each launch, Flow copies `FLOW_APP` into the sandbox's read-only share (`<state root>/sandboxes/<name>/vm/share/flow/`, which the guest mounts at `/Volumes/My Shared Files`). It then launches the app by bundle id. Screenshots come back as base64 in the envelope. A sandbox isolates the desktop, not the network ("A sandbox separates the desktop, not the network or the host", its SKILL.md).

## Mapping

| Flow step | agent-desktop |
|---|---|
| `launch` | `launch <bundle id> --no-attach --env K=V --arg=…` (1.3.1 rejects a path with `INVALID_ARGS`) |
| `press <query>` | `find --app <name> --surface window\|popover\|sheet … --first`, then `click <ref>`; `extra` reads `--surface menu-bar-extras` |
| `expect` | the same `find` |
| `key` | `press <combo> --app <name>`. Headless, a background app gets only `return` and `escape`, or keys into its focused element |
| `type` | `type <focused ref> <text>` |
| `shot` | `list-windows` (title match or largest) → `screenshot --window-id` |
| `screen` | sandbox only: `screenshot --screen 0` |
| tree and gate | `snapshot --include-bounds`, roles mapped back to AX roles, the same gate as swift-macos |
| `click x,y` | refused: it needs `--headed` |

## Not verified

- The sandbox path: no sandbox is set up on this machine, and its first setup needs a person in the guest.
- Whether a guest's LaunchServices finds an app copied to the shared volume when launched by bundle id.
