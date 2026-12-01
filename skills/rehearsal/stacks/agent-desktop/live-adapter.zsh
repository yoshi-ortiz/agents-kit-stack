# flow adapter: any desktop app through vercel-labs/agent-desktop (macOS, Windows, Linux).
# Sourced by bin/flow. Headless by default: AX actions, keys posted to the app's process,
# no pointer and no focus. With FLOW_SANDBOX (or `flow --sandbox <name>`) every call runs
# in an agent-desktop sandbox, a macOS VM, so nothing appears on the user's desktop.
#
# Project config (.flow/config.sh) keys this adapter reads:
#   FLOW_BUILD      command that builds the app                       (required for `build`)
#   FLOW_APP        path to the built .app on the host                 (required)
#   FLOW_APP_NAME   the app's name as agent-desktop lists it            (required; `agent-desktop list-apps`)
#   FLOW_ARGS       extra launch arguments (array)                      (optional)
#   FLOW_SANDBOX    sandbox name; same as --sandbox                     (optional)

command -v agent-desktop >/dev/null || die "agent-desktop is not installed: npm install -g agent-desktop"
command -v jq >/dev/null || die "the agent-desktop adapter needs jq"

AD_GATE_TOOLS="$FLOW_HOME/stacks/swift/drivers"

_ad() {
    if [[ -n "${FLOW_SANDBOX:-}" ]]; then
        agent-desktop sandbox exec "$FLOW_SANDBOX" -- "$@"
    else
        agent-desktop "$@"
    fi
}
_ok() { jq -e '.ok == true' >/dev/null; }

adapter_check() {
    [[ -n "${FLOW_APP:-}" && -n "${FLOW_APP_NAME:-}" ]] || die "config needs FLOW_APP and FLOW_APP_NAME"
    if [[ -n "${FLOW_SANDBOX:-}" ]]; then
        agent-desktop sandbox status "$FLOW_SANDBOX" | jq -e '.. | .state? == "running"' >/dev/null \
            || die "sandbox $FLOW_SANDBOX is not running: agent-desktop sandbox start $FLOW_SANDBOX"
    fi
}

adapter_build() {
    [[ -n "${FLOW_BUILD:-}" ]] || die "config needs FLOW_BUILD"
    local log="$FLOW_OUT/build.log"
    mkdir -p "$FLOW_OUT"
    if eval "$FLOW_BUILD" </dev/null >"$log" 2>&1; then
        echo "✓ built"
    else
        echo "✗ build failed (log: $log)"
        grep -E "error:" "$log" | sort -u | head -12
        return 1
    fi
}

# The sandbox mounts <state root>/sandboxes/<name>/vm/share/ read-only at /Volumes/My Shared Files.
# The app is copied there before each launch so the guest runs the build you just made.
# `launch` takes an app name or bundle id, not a path (agent-desktop 1.3.1: INVALID_ARGS), so the
# app is launched by its bundle id. shortcut: in a sandbox this relies on the guest's LaunchServices
# finding the copy on the shared volume; unverified until a sandbox is set up.
_launch_target() {
    if [[ -n "${FLOW_SANDBOX:-}" ]]; then
        local share="${AGENT_DESKTOP_HOME:-$HOME/.agent-desktop}/sandboxes/$FLOW_SANDBOX/vm/share"
        [[ -d "$share" ]] || { echo "✗ no share folder at $share" >&2; return 1; }
        rm -rf "$share/flow"; mkdir -p "$share/flow"
        ditto "$FLOW_APP" "$share/flow/${FLOW_APP:t}"
    fi
    defaults read "$FLOW_APP/Contents/Info" CFBundleIdentifier
}

# adapter_launch [--dark|--light] [KEY=VALUE…]
adapter_launch() {
    adapter_check
    local -a opts=(--no-attach)
    local a
    for a in "${FLOW_ARGS[@]}"; do opts+=("--arg=$a"); done
    for a in "$@"; do
        case "$a" in
            --dark) opts+=(--arg=-AppleInterfaceStyle --arg=Dark) ;;
            --light) ;;
            *=*) opts+=(--env "$a") ;;
        esac
    done
    local target; target=$(_launch_target) || return 1
    adapter_quit
    # A failed launch returns instead of exiting, so the runner still puts the user's app back.
    _ad launch "$target" "${opts[@]}" | _ok || { echo "✗ agent-desktop could not launch $target" >&2; return 1; }
    sleep 1.2
    echo "✓ launched ${FLOW_APP_NAME}${FLOW_SANDBOX:+ in sandbox $FLOW_SANDBOX}"
}

adapter_running() {
    _ad list-apps 2>/dev/null | jq -e --arg n "$FLOW_APP_NAME" '[.. | objects | select(.name? == $n)] | length > 0' >/dev/null
}

adapter_relaunch_plain() { [[ -z "${FLOW_SANDBOX:-}" ]] && open -g -a "$FLOW_APP"; }

adapter_quit() {
    adapter_running || return 0
    _ad close-app "$FLOW_APP_NAME" | _ok || _ad close-app "$FLOW_APP_NAME" --force >/dev/null
}

# Query → agent-desktop find flags. Surfaces are tried in order: window, popover, sheet, menu bar extras.
_find() {
    local q="$1" field="${1%%:*}" val="${1#*:}"
    local -a by
    case "$q" in
        extra) by=(--surface menu-bar-extras) ;;
        id:*) by=(--native-id "$val") ;;
        title:*|label:*) by=(--name "$val" --exact) ;;
        role:*) by=(--role "$val") ;;
        *) by=(--text "$q") ;;
    esac
    if [[ "$q" == extra ]]; then
        _ad snapshot --app "$FLOW_APP_NAME" --surface menu-bar-extras -i | jq -r 'first(.. | .ref_id? // empty)'
        return
    fi
    local s ref
    for s in window popover sheet; do
        ref=$(_ad find --app "$FLOW_APP_NAME" --surface "$s" "${by[@]}" --first 2>/dev/null | jq -r '.data.match.ref_id // empty')
        [[ -n "$ref" ]] && { print -r -- "$ref"; return 0; }
    done
    return 1
}

adapter_press() {
    local ref; ref=$(_find "$1") && [[ -n "$ref" ]] || return 1
    _ad click "$ref" | _ok
}
adapter_find() { [[ -n "$(_find "$1")" ]]; }

# Headless keys reach a background app only as return or escape, or when it has a focused element.
adapter_key() { _ad press "$1" --app "$FLOW_APP_NAME" | _ok; }
adapter_type() {
    local ref
    ref=$(_ad find --app "$FLOW_APP_NAME" --surface focused --first | jq -r '.data.match.ref_id // empty')
    [[ -n "$ref" ]] || { echo "type: nothing focused in $FLOW_APP_NAME" >&2; return 1; }
    _ad type "$ref" "$1" | _ok
}
adapter_click() { return 3; }   # pointer clicks need --headed; scenes use press

_window_id() {
    _ad list-windows --app "$FLOW_APP_NAME" | jq -r --arg w "${1:-}" '
        [.data[]? | select(($w == "") or ((.title // "") | contains($w)))]
        | sort_by(-((.bounds.width // 0) * (.bounds.height // 0))) | first | .id // empty'
}

# adapter_shot <out.png> [window-title-substring]
adapter_shot() {
    local out="$1" wid
    wid=$(_window_id "${2:-}")
    [[ -n "$wid" ]] || { echo "missing: window${2:+ \"$2\"}" >&2; return 1; }
    if [[ -n "${FLOW_SANDBOX:-}" ]]; then
        _ad screenshot --app "$FLOW_APP_NAME" --window-id "$wid" | jq -er '.data.data' | base64 -d >"$out"
    else
        _ad screenshot "$out:A" --app "$FLOW_APP_NAME" --window-id "$wid" | _ok
    fi
}

# In a sandbox the whole guest display is the app over a clean desktop: the glass shot without the
# user's windows. On the host it would record the user's own windows, so it is refused there.
adapter_shot_screen() {
    [[ -n "${FLOW_SANDBOX:-}" ]] || return 3
    _ad screenshot --screen 0 | jq -er '.data.data' | base64 -d >"$1"
}

# The gate reads the swift-macos tree format; agent-desktop roles are mapped back to AX roles.
adapter_tree() {
    _ad snapshot --app "$FLOW_APP_NAME" --include-bounds --max-depth 40 | jq '
        def ax: {button:"AXButton", menubutton:"AXMenuButton", textfield:"AXTextField", checkbox:"AXCheckBox",
                 switch:"AXCheckBox", link:"AXLink", menuitem:"AXMenuItem", radiobutton:"AXRadioButton",
                 slider:"AXSlider", combobox:"AXPopUpButton", window:"AXWindow", sheet:"AXSheet",
                 statictext:"AXStaticText", scrollarea:"AXScrollArea", menu:"AXMenu", popover:"AXPopover",
                 incrementor:"AXIncrementor", disclosure:"AXDisclosureTriangle", colorwell:"AXColorWell"}[.] // .;
        def node: {role: (.role | ax), title: .name, label: .description, help: .hint,
                   identifier: .native_id.value, value: .value,
                   frame: (if .bounds then [.bounds.x, .bounds.y, .bounds.width, .bounds.height] else null end),
                   children: [(.children // [])[] | node]} | with_entries(select(.value != null));
        [.data.tree | node]' >"$1"
}
adapter_gate_tree() { "$(flow_tool "$AD_GATE_TOOLS/ax.swift" flow-ax)" gate "$@"; }
