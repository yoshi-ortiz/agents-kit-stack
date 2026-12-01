#!/bin/zsh
# flow: build, drive and look at a real UI, then gate it. Stack-agnostic runner;
# everything stack-specific lives in stacks/<name>/live-adapter.zsh. Headless journeys: scripts/flow.py.
#
#   flow init <adapter>              write .flow/config.sh and a starter scene
#   flow build                       build (and install) the app
#   flow run <scene> [--dark] [--build]
#                                        play .flow/scenes/<scene>.scene, shoot, gate, sheet
#   flow approve <scene> [--dark]    copy the last run's shots to the goldens
#   flow launch [--dark] [K=V…] | quit | shot <name> [window] | tree | press <q> | key <combo>
#                                        one step at a time, into <out>/adhoc/
#   --detached                           with any command: never take the pointer, focus or keyboard
#   --sandbox <name>                     with any command: run in an agent-desktop macOS VM
#
# Every run ends with `rehearsal passed` or `rehearsal failed: N line(s)`.
set -uo pipefail
zmodload zsh/datetime

FLOW_HOME="${0:A:h:h:h}"   # the skill root
die() { echo "✗ $*" >&2; exit 2; }

# Compiles a Swift helper once and reuses it until its source changes.
flow_tool() {
    local src="$1" name="$2" bin="${XDG_CACHE_HOME:-$HOME/.cache}/flow/bin/$2"
    if [[ ! -x "$bin" || "$src" -nt "$bin" ]]; then
        mkdir -p "${bin:h}"
        swiftc -O -o "$bin" "$src" >&2 || die "could not compile $name"
    fi
    print -r -- "$bin"
}
png() { "$(flow_tool "$FLOW_HOME/scripts/legacy/png.swift" flow-png)" "$@"; }

find_root() {
    local d="$PWD"
    while [[ "$d" != / ]]; do
        [[ -f "$d/.flow/config.sh" ]] && { print -r -- "$d"; return 0; }
        d="${d:h}"
    done
    return 1
}

# Global flags, anywhere on the line:
#   --detached        never touch the pointer, focus or frontmost app; skip steps that need them
#   --sandbox <name>  run in an agent-desktop sandbox (macOS VM): nothing on the user's desktop
typeset -a rest_args
while (( $# )); do
    case "$1" in
        --detached) export FLOW_DETACHED=1 ;;
        --sandbox) export FLOW_SANDBOX="${2:?--sandbox needs a name}"; export FLOW_DETACHED=1; shift ;;
        *) rest_args+=("$1") ;;
    esac
    shift
done
set -- "${rest_args[@]}"

cmd="${1:-help}"
(( $# )) && shift

if [[ "$cmd" == init ]]; then
    die "live scenes need .flow/config.sh (FLOW_ADAPTER, FLOW_APP, FLOW_PROCESS); see stacks/swift/STACK.md, Live"
fi

ROOT=$(find_root) || die "no .flow/config.sh here or above; run: flow init <adapter>"
cd "$ROOT" || exit 2
FLOW_ARGS=()
FLOW_OUT="build/flow"
FLOW_MIN_TARGET=16
FLOW_INSET=8
FLOW_DIFF_MAX=0.5
source .flow/config.sh
[[ -n "${FLOW_ADAPTER:-}" ]] || die ".flow/config.sh needs FLOW_ADAPTER"
# A sandbox is an agent-desktop desktop; the project's config may name a different adapter for local runs.
[[ -n "${FLOW_SANDBOX:-}" ]] && FLOW_ADAPTER=agent-desktop
source "$FLOW_HOME/stacks/${FLOW_ADAPTER%-macos}/live-adapter.zsh" || die "unknown adapter $FLOW_ADAPTER"
mkdir -p "$FLOW_OUT"

# Retries a step for up to 4s; UI appears asynchronously. Status 3 (refused) is final.
retry() {
    local i rc
    for i in {1..16}; do
        "$@" 2>/dev/null; rc=$?
        (( rc == 0 || rc == 3 )) && return $rc
        sleep 0.25
    done
    "$@"
}

run_scene() {
    local scene="$1" look="$2"
    local file=".flow/scenes/$scene.scene"
    [[ -f "$file" ]] || die "no scene $file"
    local tag="$scene${look:+-${look#--}}"
    local out="$FLOW_OUT/$tag" golden=".flow/golden/$tag"
    rm -rf "$out"; mkdir -p "$out"
    local -a faults shots manual accepted accept
    local was_running=0 n=0 line verb rest name png_path g p
    adapter_running && was_running=1
    # .flow/accept.txt: gate lines judged and kept on purpose, one per line, `line  # why`.
    [[ -f .flow/accept.txt ]] && accept=("${(@f)$(sed -e 's/[[:space:]]*#.*$//' -e '/^$/d' .flow/accept.txt)}")

    fault() {
        # An accept line matches with or without the trailing [shot] tag.
        if [[ -n "${accept[(r)$1]:-}" || -n "${accept[(r)${1% \[*\]}]:-}" ]]; then accepted+=("$1"); return; fi
        faults+=("$1"); echo "  $1"
    }
    # Status 3 from a step: detached mode refused it. Not a fault, but not checked either.
    refused() { manual+=("detached: $1 (line $n) skipped, it needs the real desktop; run without --detached to check it"); echo "  skipped (detached)"; }
    # Every image, whoever made it: not blank, and within budget of its golden if there is one.
    check_png() {
        local name="$1" file="$2" b d
        shots+=("$file")
        b=$(png blank "$file") || fault "$b"
        if [[ -f "$golden/$name.png" ]]; then
            d=$(png diff "$golden/$name.png" "$file" --out "$out/$name.diff.png" --max "$FLOW_DIFF_MAX") || fault "$d"
        else
            manual+=("no golden for $name: judge it by eye, then \`flow approve $scene${look:+ $look}\`")
        fi
    }

    while IFS= read -r line || [[ -n "$line" ]]; do
        n=$((n + 1))
        line="${line%%#*}"; line="${line## #}"; line="${line%% #}"
        [[ -z "${line// }" ]] && continue
        verb="${line%% *}"; rest=""; [[ "$line" == *" "* ]] && rest="${line#* }"
        local -a words=("${(z)rest}"); words=("${(Q)words[@]}")
        echo "▸ $line"
        case "$verb" in
            launch) adapter_launch ${look:+$look} "${words[@]}" || fault "launch: line $n failed" ;;
            quit) adapter_quit ;;
            wait) sleep "${words[1]:-1}" ;;
            press) retry adapter_press "${words[1]}" || fault "missing: ${words[1]} (press, line $n)" ;;
            expect) retry adapter_find "${words[1]}" || fault "missing: ${words[1]} (expect, line $n)" ;;
            key) adapter_key "${words[1]}"; (( $? == 3 )) && refused "key ${words[1]}" ;;
            type) adapter_type "$rest"; (( $? == 3 )) && refused "type" ;;
            click) adapter_click "${words[@]}"; case $? in 0) ;; 3) refused "click ${words[1]}" ;; *) fault "click: line $n failed" ;; esac ;;
            hook) typeset -f "hook_${words[1]}" >/dev/null || die "config has no function hook_${words[1]}"
                  "hook_${words[1]}" "$out" "${words[@]:1}" || { fault "hook: ${words[1]} failed (line $n)"; continue; }
                  for p in "$out"/*.png(N); do
                      [[ -n "${shots[(r)$p]:-}" || "$p" == *.diff.png ]] || check_png "${p:t:r}" "$p"
                  done ;;
            shot|screen)
                name="${words[1]}"; png_path="$out/${words[1]}.png"
                if [[ "$verb" == screen ]]; then retry adapter_shot_screen "$png_path" "${words[2]:-}"; else retry adapter_shot "$png_path" "${words[2]:-}"; fi
                case $? in
                    0) ;;
                    3) refused "$verb $name"; continue ;;
                    *) fault "missing: shot $name (line $n)"; continue ;;
                esac
                if typeset -f adapter_tree >/dev/null && [[ "$verb" == shot ]]; then
                    adapter_tree "$out/$name.tree.json"
                    while IFS= read -r g; do [[ -n "$g" ]] && fault "$g [$name]"; done < <(adapter_gate_tree "$out/$name.tree.json" \
                        --min-target "$FLOW_MIN_TARGET" --inset "$FLOW_INSET")
                fi
                check_png "$name" "$png_path" ;;
            *) die "$file:$n: unknown step '$verb'" ;;
        esac
    done <"$file"

    (( was_running )) && ! adapter_running && adapter_relaunch_plain
    (( ! was_running )) && adapter_quit

    (( ${#shots} )) && png sheet "$out/sheet.png" "${shots[@]}" >/dev/null && echo "sheet: $out/sheet.png"
    {
        echo "# $tag  $(strftime '%Y-%m-%d %H:%M' $EPOCHSECONDS)"
        printf '%s\n' "${faults[@]}"
        (( ${#accepted} )) && printf 'accepted: %s\n' "${(u)accepted[@]}"
        (( ${#manual} )) && printf 'manual: %s\n' "${manual[@]}"
    } >"$out/report.txt"
    (( ${#accepted} )) && echo "accepted: ${#${(u)accepted}} line(s) from .flow/accept.txt"
    printf 'manual: %s\n' "${manual[@]}" | grep -v '^manual: $'
    if (( ${#faults} )); then
        echo "rehearsal failed: ${#faults} line(s)"
        return 1
    fi
    echo "rehearsal passed"
}

case "$cmd" in
    build) adapter_build ;;
    run)
        scene="${1:-}"; [[ -n "$scene" ]] || die "usage: flow run <scene> [--dark] [--build]"
        shift; look=""; dobuild=0
        for a in "$@"; do case "$a" in --dark) look=--dark ;; --build) dobuild=1 ;; *) die "unknown flag $a" ;; esac; done
        (( dobuild )) && { adapter_build || { echo "rehearsal failed: build"; exit 1; } }
        run_scene "$scene" "$look" ;;
    approve)
        scene="${1:-}"; [[ -n "$scene" ]] || die "usage: flow approve <scene> [--dark]"
        tag="$scene${2:+-${2#--}}"
        [[ -d "$FLOW_OUT/$tag" ]] || die "no run at $FLOW_OUT/$tag"
        mkdir -p ".flow/golden/$tag"
        for f in "$FLOW_OUT/$tag"/*.png; do
            [[ "$f" == *.diff.png || "${f:t}" == sheet.png ]] && continue
            cp "$f" ".flow/golden/$tag/"; echo "golden: .flow/golden/$tag/${f:t}"
        done ;;
    launch) mkdir -p "$FLOW_OUT/adhoc"; adapter_launch "$@" ;;
    quit) adapter_quit ;;
    shot) [[ -n "${1:-}" ]] || die "usage: flow shot <name> [window]"
          mkdir -p "$FLOW_OUT/adhoc"; adapter_shot "$FLOW_OUT/adhoc/$1.png" "${2:-}" && echo "$FLOW_OUT/adhoc/$1.png" ;;
    tree) mkdir -p "$FLOW_OUT/adhoc"; adapter_tree "$FLOW_OUT/adhoc/tree.json" && echo "$FLOW_OUT/adhoc/tree.json" ;;
    press) adapter_press "${1:?query}" ;;
    key) adapter_key "${1:?combo}" ;;
    *) sed -n '2,15p' "$0" | sed 's/^# \{0,1\}//' ;;
esac
