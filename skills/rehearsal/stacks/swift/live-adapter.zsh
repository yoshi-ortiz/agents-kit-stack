# flow adapter: native macOS apps (Swift, AppKit, SwiftUI). Sourced by bin/flow.
#
# Project config (.flow/config.sh) keys this adapter reads:
#   FLOW_BUILD     command that builds and installs the app      (required for `build`)
#   FLOW_APP       path to the .app bundle                        (required)
#   FLOW_PROCESS   executable / process name, for pgrep -x        (required)
#   FLOW_ARGS      extra launch arguments (array)                 (optional)
#
# Launch runs the bundle's executable directly so env vars and arguments reach the app
# (in-process snapshot hooks read them). Shots are `screencapture -l <window id>`.

ADAPTER_TOOLS="$FLOW_HOME/stacks/swift/drivers"

_ax() { "$(flow_tool "$ADAPTER_TOOLS/ax.swift" flow-ax)" "$@"; }
_pid() { pgrep -xn "$FLOW_PROCESS"; }

adapter_check() {
    [[ -n "${FLOW_APP:-}" && -n "${FLOW_PROCESS:-}" ]] || die "config needs FLOW_APP and FLOW_PROCESS"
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

# adapter_launch [--dark|--light] [KEY=VALUE…]
adapter_launch() {
    adapter_check
    local -a envs launch_args
    launch_args=("${FLOW_ARGS[@]}")
    for a in "$@"; do
        case "$a" in
            --dark) launch_args+=(-AppleInterfaceStyle Dark) ;;
            --light) ;;
            *=*) envs+=("$a") ;;
        esac
    done
    adapter_quit
    local exe="$FLOW_APP/Contents/MacOS/$(defaults read "$FLOW_APP/Contents/Info" CFBundleExecutable)"
    [[ -x "$exe" ]] || die "no executable at $exe (build first?)"
    env "${envs[@]}" "$exe" "${launch_args[@]}" >"$FLOW_OUT/app.log" 2>&1 &!
    local i
    for i in {1..40}; do _pid >/dev/null && { sleep 1.2; echo "✓ launched pid $(_pid)"; return 0; }; sleep 0.25; done
    die "app did not start (log: $FLOW_OUT/app.log)"
}

adapter_running() { pgrep -xq "$FLOW_PROCESS"; }

# Put the app back the way the user had it: launched by LaunchServices, no test env,
# in the background so it does not take focus.
adapter_relaunch_plain() { open -g -a "$FLOW_APP"; }

adapter_quit() {
    pgrep -xq "$FLOW_PROCESS" || return 0
    pkill -x "$FLOW_PROCESS"
    local i
    for i in {1..20}; do pgrep -xq "$FLOW_PROCESS" || return 0; sleep 0.2; done
    pkill -9 -x "$FLOW_PROCESS"
}

# adapter_shot <out.png> [window-title-substring]
# Picks the largest on-screen window of the app (or the one whose title contains the argument).
adapter_shot() {
    local out="$1" want="${2:-}" pid
    pid=$(_pid) || die "app is not running"
    local wid
    wid=$(_ax window "$pid" "$want" 2>/dev/null) \
        || { echo "missing: window${want:+ \"$want\"} (nothing on screen to shoot)" >&2; return 1; }
    screencapture -x -o -l "$wid" "$out" || return 1
}

# The window's rect cut from the real screen, with whatever is behind it. A window shot
# (`shot`) draws glass and materials over nothing, so judge those surfaces with `screen`.
# adapter_shot_screen <out.png> [window-title-substring]
adapter_shot_screen() {
    [[ "${FLOW_DETACHED:-0}" == 1 ]] && return 3   # it would record the user's own windows
    local out="$1" want="${2:-}" pid rect
    pid=$(_pid) || die "app is not running"
    rect=$(_ax bounds "$pid" "$want" 2>/dev/null) \
        || { echo "missing: window${want:+ \"$want\"} (nothing on screen to shoot)" >&2; return 1; }
    screencapture -x -R"$rect" "$out"
}

adapter_tree() { _ax dump "$(_pid || die "app is not running")" >"$1"; }
adapter_press() { _ax press "$(_pid || die "app is not running")" "$1"; }
adapter_find() { _ax find "$(_pid || die "app is not running")" "$1"; }
adapter_gate_tree() { _ax gate "$@"; }

# Detached (FLOW_DETACHED=1): nothing touches the user's pointer, focus or frontmost app.
# Keys and text go to the app's process; steps that need the real desktop return 3 (refused).
adapter_click() {
    [[ "${FLOW_DETACHED:-0}" == 1 ]] && return 3
    _ax click "$(_pid || die "app is not running")" "$@"
}

# adapter_key "cmd+shift+k" | "esc" | "return" | "tab" | "space" | "left" …
adapter_key() {
    if [[ "${FLOW_DETACHED:-0}" == 1 ]]; then
        _ax key "$(_pid || die "app is not running")" "$1"
        return
    fi
    local combo="$1" key mods=() m
    local -A codes=(esc 53 return 36 enter 76 tab 48 space 49 delete 51 left 123 right 124 down 125 up 126)
    local -a parts=("${(@s:+:)combo}")
    key="${parts[-1]}"
    for m in "${parts[@]:0:-1}"; do
        case "$m" in
            cmd) mods+=("command down") ;; ctrl) mods+=("control down") ;;
            opt|alt) mods+=("option down") ;; shift) mods+=("shift down") ;;
            *) die "unknown modifier $m" ;;
        esac
    done
    local using=""
    (( ${#mods} )) && using=" using {${(j:, :)mods}}"
    if [[ -n "${codes[$key]:-}" ]]; then
        osascript -e "tell application \"System Events\" to key code ${codes[$key]}$using" >/dev/null
    else
        osascript -e "tell application \"System Events\" to keystroke \"$key\"$using" >/dev/null
    fi
}

adapter_type() {
    if [[ "${FLOW_DETACHED:-0}" == 1 ]]; then
        _ax type "$(_pid || die "app is not running")" "$1"
        return
    fi
    local s="${1//\\/\\\\}"
    osascript -e "tell application \"System Events\" to keystroke \"${s//\"/\\\"}\"" >/dev/null
}
