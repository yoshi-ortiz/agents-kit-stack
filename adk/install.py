"""install: puts the kit in a project of his, proves that it works there, and takes it out.

  python3 adk/install.py install [FOLDER]     its hooks in .claude/settings.local.json, and the folder registered; what was there stays, with a copy beside it
  python3 adk/install.py doctor [FOLDER]      one line for each fault; exit 1 when there is one
  python3 adk/install.py uninstall [FOLDER]   both out again; his record, rail/shifts.csv, stays
To update, pull: every project reads this folder. Run install again when doctor asks. Exit 2 when refused."""
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

import door
import flow

HERE = "adk/door.py"
AGY_HOOKS = Path.home() / ".gemini/config/hooks.json"


def _agy_block():
    """Antigravity hooks.json spec (docs/hooks.md): flat for SessionStart/PreInvocation/Stop, grouped for PreToolUse; valid protojson fallback if door.py is gone."""
    door_path = shlex.quote(str(Path(door.__file__).resolve()))
    cmd = f"if [ -f {door_path} ]; then python3 {door_path}; else echo '{{}}'; fi"
    handler = [{"type": "command", "command": cmd, "timeout": 20}]
    return {"SessionStart": handler, "PreInvocation": handler, "PreToolUse": [{"matcher": "*", "hooks": handler}], "Stop": handler}


def sync_antigravity(enable):
    """Merge or remove the campus-scoped `ystack` hook block in ~/.gemini/config/hooks.json when Antigravity is present."""
    if not AGY_HOOKS.parent.is_dir():
        return
    data = read(AGY_HOOKS)
    if data is None:
        return
    if enable:
        data["ystack"] = _agy_block()
    else:
        data.pop("ystack", None)
    AGY_HOOKS.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def read(path):
    """The settings in this file, {} when there is none, or None when they cannot be read."""
    try:
        found = json.loads(path.read_text())
        return found if isinstance(found, dict) else None
    except FileNotFoundError:
        return {}
    except (OSError, ValueError):
        return None


def without(settings):
    """These settings with no hook of this kit, from wherever it was loaded."""
    hooks = {}
    for when, groups in settings.get("hooks", {}).items():
        left = [{**g, "hooks": some} for g in groups if (some := [h for h in g.get("hooks", []) if HERE not in str(h.get("command"))])]
        if left:
            hooks[when] = left
    out = {k: v for k, v in settings.items() if k != "hooks"}
    return {**out, "hooks": hooks} if hooks else out


def gone(path):
    """The files that hooks in these settings call and that are not there."""
    commands = [str(h.get("command")) for groups in ((read(path) or {}).get("hooks") or {}).values() for g in groups for h in g.get("hooks", [])]
    return sorted({f for c in commands for f in re.findall(r"(?<![\w.])/[^\s\"';|&)]+\.(?:py|sh|js|mjs|rb)\b", c) if not Path(f).exists()})


def faults(folder):
    ours, mine = json.loads(door.settings())["hooks"], folder / ".claude/settings.local.json"
    there = read(mine)
    if there is None:
        yield f"{mine} is not valid JSON"
    elif any(group not in there.get("hooks", {}).get(when, []) for when, groups in ours.items() for group in groups):
        yield f"the hooks are missing or old in {mine}: python3 {Path(__file__).resolve()} install {folder}"
    if str(folder) not in (flow.registered() or ()):
        yield f"{folder} is not registered: its record is not read"
    if AGY_HOOKS.parent.is_dir():
        agy = read(AGY_HOOKS)
        if agy is None or agy.get("ystack") != _agy_block():
            yield f"Antigravity hooks are missing or old in {AGY_HOOKS}: python3 {Path(__file__).resolve()} install {folder}"
    for event, want, what in (({"tool_name": "Bash", "tool_input": {"command": "git push origin main"}}, 2, "a push to main is not refused"),
                              ({"tool_name": "Bash", "tool_input": {"command": "ls"}}, 0, "a plain command does not pass")):
        event = {"hook_event_name": "PreToolUse", "cwd": str(folder), "session_id": "doctor", "transcript_path": "/dev/null", **event}
        ran = subprocess.run(["/bin/sh", "-c", ours["PreToolUse"][0]["hooks"][0]["command"]], input=json.dumps(event), capture_output=True, text=True)
        if ran.returncode != want or "The kit failed" in ran.stdout + ran.stderr:
            yield f"{what}: exit {ran.returncode}, {(ran.stderr or ran.stdout).strip()[-200:]}"
    for path in (Path.home() / ".claude/settings.json", folder / ".claude/settings.json", mine):
        yield from (f"{path} calls {f}, which is gone" for f in gone(path))
    if folder == door.ROOT:
        if subprocess.run(["git", "config", "core.hooksPath"], cwd=folder, capture_output=True, text=True).stdout.strip() != "adk/hooks" or not os.access(folder / "adk/hooks/pre-commit", os.X_OK):
            yield f"nothing checks a commit to the kit: python3 {Path(__file__).resolve()} install {folder}"
        if not shutil.which("gitleaks"):
            yield "gitleaks is not installed, and check.py needs it: brew install gitleaks"


def main(argv):
    def refuse(why):
        print("refused: " + why)
        return 2

    verb, folder = argv[0] if argv else "", Path(argv[1] if len(argv) > 1 else ".").expanduser().resolve()
    if verb not in ("install", "doctor", "uninstall") or len(argv) > 2:
        print(__doc__)
        return 2
    if not folder.is_dir():
        return refuse(f"no folder {folder}")
    if verb == "doctor":
        found = list(faults(folder))
        print("\n".join(found) or f"ok: the kit works in {folder}")
        return int(bool(found))
    path, backup = folder / ".claude/settings.local.json", folder / ".claude/settings.local.before-adk.json"
    there, known = read(path), flow.registered()
    if there is None or known is None:
        return refuse(f"{path if there is None else flow.CAMPUSES} cannot be read as it is; he has to repair it")
    left = without(there)
    if verb == "install":
        if path.exists() and left == there:  # the kit was not here: this is his own
            shutil.copy(path, backup)
        hooks = dict(left.get("hooks", {}))
        for when, groups in json.loads(door.settings())["hooks"].items():
            hooks[when] = [*hooks.get(when, []), *groups]
        left, known = {**left, "hooks": hooks}, {*known, str(folder)}
        if folder == door.ROOT:
            subprocess.run(["git", "config", "core.hooksPath", "adk/hooks"], cwd=folder, check=True)
            (folder / "adk/hooks/pre-commit").chmod(0o755)
    else:
        backup.unlink(missing_ok=True)
        known = known - {str(folder)}
        if folder == door.ROOT:
            subprocess.run(["git", "config", "--unset", "core.hooksPath"], cwd=folder)
    if left:
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(left, indent=2, ensure_ascii=False) + "\n")
    else:
        path.unlink(missing_ok=True)
    flow.CAMPUSES.parent.mkdir(parents=True, exist_ok=True)
    flow.CAMPUSES.write_text(json.dumps(sorted(known), indent=1) + "\n")
    sync_antigravity(bool(known))
    print(f"{verb}ed: {folder}. A session that is open keeps the hooks it started with.")
    return main(["doctor", str(folder)]) if verb == "install" else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
