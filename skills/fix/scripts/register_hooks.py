"""register_hooks: put this repo's gates into Claude Code's project settings, then prove each one fires.

  python3 register_hooks.py            show what is missing from .claude/settings.json (exit 1 when any is)
  python3 register_hooks.py --write    add the missing hooks, keep everything else
  python3 register_hooks.py --probe    run each registered gate on a synthetic event and print what it did (exit 1 when a gate does not behave)
Hooks run the scripts in THIS checkout through $CLAUDE_PROJECT_DIR, never an installed copy. Stdlib, no model.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RUN = 'python3 "$CLAUDE_PROJECT_DIR/skills/fix/scripts/{}"{}'  # only the path is quoted; the arguments are separate words
# event, tool matcher (None: all), script and arguments
HOOKS = (
    ("PreToolUse", "Edit|Write|NotebookEdit", "proposalgate.py"),   # the board changes only through After
    ("PreToolUse", "Edit|Write|NotebookEdit|Bash", "drift_gate.py --claude-hook"),   # dementia: a derailed turn is refused
    ("PreToolUse", "SendMessage|mcp__ccd_session_mgmt__send_message", "babysitgate.py"),   # a coaching message asks for an echo
    ("PreToolUse", "Edit|Write|NotebookEdit|Bash", "railgate.py campus-work"),   # the LAB coaches, the campus CTO works
    ("PreToolUse", "mcp__ccd_session__start_session|mcp__ccd_session__hand_off_to_session", "railgate.py session"),   # no Genius or Manager under the LAB
    ("UserPromptSubmit", None, "facepalm.py hook"),   # a typed FACEPALM or an interrupt is logged at once
    ("Stop", None, "facepalm.py stop"),   # a facepalm with no gate holds the reply once
    ("PreToolUse", "mcp__ccd_turn__wrap_up", "railgate.py brief"),   # a decided ask; a CTO that types its own code
    ("PreToolUse", "Bash", "railgate.py release"),   # a release page is written only where the president is asked
    ("Stop", None, "railgate.py curated"),   # a curated file never cites a disregarded folder
    ("Stop", None, "uigate.py"),          # a UI claim needs a passing UI test of this app
    ("Stop", None, "preachgate.py"),      # an enforcement claim needs a check that exists
    ("Stop", None, "preachgate.py log"),  # done with nothing run after the last change, logged
    ("Stop", None, "askgate.py"),         # closing asks per session, logged
    ("Stop", None, "tankclaimgate.py"),   # a tank percent needs a fresh plan reading behind it
    ("Stop", None, "prosegate.py"),      # a final reply with a long prose paragraph is rewritten as results
    ("Stop", None, "behavioral_outcomes.py hook --host claude"),
    ("Stop", None, "grantgate.py"),       # an approval the owner typed is not asked for again
    ("Stop", None, "handoffgate.py"),     # audit only: logs a reply that shares no word with the handoff Goliath line
    ("Stop", None, "lapgate.py hook"),    # audit only: logs a run of agent turns that lost every anchor of the owner's ask
    ("Stop", None, "handoffsync.py"),     # audit only: lists this session's branch, worktree and commits not in dev
    ("Stop", None, "avalanchegate.py"),   # audit only: logs a long reply with no artifact in a project that has a spec
    ("Stop", None, "shiftwrite.py"),      # audit only: writes this session's Shift line in the handoff, `missing` when it has no goal or next step
    ("PreToolUse", "Bash", "mergegate.py"),   # audit only: logs a git merge the owner did not ask for
)


def command(script):
    name, _, args = script.partition(" ")
    return RUN.format(name, " " + args if args else "")


def broken(script):
    """The first registration wrote the arguments inside the quotes, so a shell looked for a file named `drift_gate.py --claude-hook`."""
    return f'python3 "$CLAUDE_PROJECT_DIR/skills/fix/scripts/{script}"' if " " in script else None


def commands(settings):
    return [h.get("command", "") for groups in settings.get("hooks", {}).values() for g in groups for h in g.get("hooks", [])]


def missing(settings):
    have = commands(settings)
    return [f"{event} {matcher or '*'}: {script}" for event, matcher, script in HOOKS if command(script) not in have]


def merge(settings):
    out = json.loads(json.dumps(settings))
    bad = {broken(s) for _, _, s in HOOKS} - {None}
    for groups in out.get("hooks", {}).values():  # a hook written the broken way is dropped, then written right below
        for g in groups:
            g["hooks"] = [h for h in g.get("hooks", []) if h.get("command") not in bad]
    hooks = out.setdefault("hooks", {})
    for event, matcher, script in HOOKS:
        if command(script) in commands(out):
            continue
        groups = hooks.setdefault(event, [])
        group = next((g for g in groups if g.get("matcher") == matcher), None)
        if group is None:
            group = {"hooks": []}
            if matcher:
                group["matcher"] = matcher
            groups.append(group)
        group["hooks"].append({"type": "command", "command": command(script)})
    return out


def settings_path(root):
    return Path(root) / ".claude" / "settings.json"


def read(root):
    p = settings_path(root)
    return json.loads(p.read_text()) if p.is_file() else {}


def write(root):
    p = settings_path(root)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(merge(read(root)), indent=2) + "\n")
    return p


HOST_SETTINGS = {
    "antigravity": (Path(".agents") / "hooks.json", "antigravity"),
    "codex": (Path(".codex") / "hooks.json", "codex"),
}


def host_command(root, host):
    script = Path(root) / "skills" / "fix" / "scripts" / "behavioral_outcomes.py"
    return f'python3 "{script}" hook --host {host}'


def merge_host(settings, root, host):
    """Add the agent-agnostic behavioral_outcomes hook for a non-Claude host, preserving existing entries."""
    if host not in HOST_SETTINGS:
        raise ValueError(f"Unsupported host: {host!r}")
    out = json.loads(json.dumps(settings))
    cmd = host_command(root, host)
    if host == "antigravity":
        group = out.setdefault("behavioral-outcomes", {})
        handlers = group.setdefault("PostInvocation", [])
    else:
        groups = out.setdefault("hooks", {}).setdefault("Stop", [])
        if any(h.get("command") == cmd for g in groups for h in g.get("hooks", [])):
            return out
        handlers = []
        groups.append({"hooks": handlers})
    if not any(h.get("command") == cmd for h in handlers):
        handlers.append({"type": "command", "command": cmd, "timeout": 10})
    return out


def write_host(root, host):
    if host == "claude":
        return write(root)
    if host not in HOST_SETTINGS:
        raise ValueError(f"Unsupported host: {host!r}")
    rel, key = HOST_SETTINGS[host]
    p = Path(root) / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    cur = json.loads(p.read_text()) if p.is_file() else {}
    p.write_text(json.dumps(merge_host(cur, root, key), indent=2) + "\n")
    return p


def fire(script_args, event, root):
    """Run one gate the way Claude Code does: the registered command line, through a shell, on one synthetic event: (exit code, stdout, stderr)."""
    env = {"CLAUDE_PROJECT_DIR": str(root), "PATH": f"{Path(sys.executable).parent}:/usr/bin:/bin:/usr/local/bin:/opt/homebrew/bin", "HOME": str(Path.home())}
    done = subprocess.run(command(script_args), shell=True, input=json.dumps(event), capture_output=True, text=True, env=env, cwd=root, timeout=60)
    return done.returncode, done.stdout.strip(), done.stderr.strip()


def probe(root=ROOT):
    """[(name, ok, what it did)]: a board edit is refused, a code edit passes, and the Stop gates stay quiet on a plain reply."""
    plain = Path(root) / ".harness" / "probe-transcript.jsonl"
    plain.parent.mkdir(parents=True, exist_ok=True)
    plain.write_text(json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": "Tests pass: 3 of 3."}]}}) + "\n")
    out = []
    rc, _, err = fire("proposalgate.py", {"tool_name": "Edit", "tool_input": {"file_path": str(Path(root) / "skills/suite/babysitting/babysitter.md")}, "cwd": str(root)}, root)
    out.append(("proposalgate refuses a board edit", rc == 2 and "propose" in err, f"exit {rc}: {err[:90]}"))
    rc, _, err = fire("proposalgate.py", {"tool_name": "Edit", "tool_input": {"file_path": str(Path(root) / "skills/fix/scripts/askgate.py")}, "cwd": str(root)}, root)
    out.append(("proposalgate lets a code edit pass", rc == 0, f"exit {rc}"))
    ev = {"transcript_path": str(plain), "cwd": str(root), "session_id": "probe", "hook_event_name": "Stop"}
    for script in ("uigate.py", "preachgate.py"):
        rc, so, err = fire(script, ev, root)
        out.append((f"{script} stays quiet on a plain result", rc == 0 and "block" not in so, f"exit {rc}: {(so or err)[:80] or 'no output'}"))
    claim = Path(root) / ".harness" / "probe-claim.jsonl"
    claim.write_text(json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": "After now shows the proposal on the board."}]}}) + "\n")
    with tempfile.TemporaryDirectory() as bare:  # a checkout with no UI test receipt for its app
        rc, so, _ = fire("uigate.py", {**ev, "transcript_path": str(claim), "cwd": bare}, root)
    out.append(("uigate blocks a UI claim with no UI test of this app", '"decision": "block"' in so, f"exit {rc}: {so[:90]}"))
    rc, so, err = fire("drift_gate.py --claude-hook", {"tool_name": "Bash", "tool_input": {"command": "ls"}, "transcript_path": str(plain), "cwd": str(root)}, root)
    out.append(("drift_gate answers on a tool call", rc in (0, 2) and "Traceback" not in err and "can't open" not in err, f"exit {rc}: {(so or err)[:80] or 'allowed'}"))
    plain.unlink(missing_ok=True)
    claim.unlink(missing_ok=True)
    return out


def main(argv):
    host = "claude"
    if "--host" in argv:
        idx = argv.index("--host")
        if idx + 1 < len(argv):
            host = argv[idx + 1]
    if "--write" in argv:
        targets = ("claude", "antigravity", "codex") if host == "all" else (host,)
        for target in targets:
            print(f"wrote {write_host(ROOT, target)}")
        if host not in ("claude", "all"):
            return 0
    left = missing(read(ROOT))
    if "--probe" in argv:
        bad = 0
        for name, ok, what in probe():
            print(f"{'ok  ' if ok else 'FAIL'}: {name}  ({what})")
            bad += not ok
        return 1 if bad or left else 0
    for m in left:
        print("missing:", m)
    if not left:
        print("every gate is registered in .claude/settings.json")
    return 1 if left else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
