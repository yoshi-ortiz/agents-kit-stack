"""Codex event adapter for a campus opted into quantum recovery."""

import argparse
import json
import re
import sys
import tomllib
from datetime import datetime, timezone
from pathlib import Path

import drift_gate
import jump
import jump_progress

TOOLS = r"^(Bash|apply_patch|Agent|spawn_agent|mcp__.*__(figma_execute|start_session|create_thread))$"


def handle(root, payload, now=None, log=None):
    root = Path(root).resolve()
    cwd = payload.get("cwd")
    session = payload.get("session_id")
    path = payload.get("transcript_path")
    event = payload.get("hook_event_name")
    log = log or jump.LOG
    if event == "PreToolUse" and session and re.fullmatch(TOOLS, payload.get("tool_name") or ""):
        rows = jump.read_jsonl(log, strict=True)
        hold = next((r for r in reversed(rows) if r.get("cwd") == str(root) and r.get("old_ceo") == session), {})
        if hold.get("phase") in ("observed", "quiesce", "reserved", "started"):
            return {"hookSpecificOutput": {"hookEventName": event, "permissionDecision": "deny",
                    "permissionDecisionReason": f"Quantum recovery holds the old shot for {hold['ticket']}. "
                    "The campus CTO owns parking and the reserved replacement."}}
    if event != "Stop" or payload.get("stop_hook_active") or not session or not path or not cwd or Path(cwd).resolve() != root:
        return {}
    rail = tomllib.loads((root / "guardrail.toml").read_text())
    prompt = drift_gate.first_prompt(drift_gate._parse_rows(Path(path))).strip()
    if prompt != jump.shot_prompt(rail):
        return {}
    now = now or datetime.now(timezone.utc)
    with jump.campus_lock(root), jump.locked_log(log) as log:
        rows = jump.read_jsonl(log, strict=True)
        if jump.pending_jump(rows, str(root)):
            return {}
        if any(row.get("cwd") == str(root) and row.get("phase") in (None, "started", "reserved")
               and now.timestamp() - row["ts"] < jump.HOUR for row in rows):
            return {}
        # One observed stop per old session. A replacement has its own session ID.
        if any(row.get("cwd") == str(root) and row.get("old_ceo") == session for row in rows):
            return {}
        ticket, state, used, budget, base, sha, digest, prompt = jump_progress.progress(root, None, now)
        if not ticket or state not in ("open", "red", "green") or used <= budget:
            return {}
        jump.tankgate.atomic_append(log, json.dumps(dict(cwd=str(root), old_ceo=session, ticket=ticket,
                  state=state, base=base, sha=sha, roadmap=digest, ts=now.timestamp(), phase="observed", prompt=prompt,
                  input=used, limit=budget, host="codex")) + "\n")
    return {"systemMessage": f"Quantum hold for {ticket}: {used:,} input over the {budget:,} flat budget. "
            "Campus CTO: preserve the old work and reconcile the host session tree before any replacement."}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--config", action="store_true", help="print the project hooks.json to install")
    parser.add_argument("--check", action="store_true", help="check campus readiness without writing a hold")
    args = parser.parse_args()
    if args.check:
        try:
            ticket, state, used, budget, base, sha, _, prompt = jump_progress.progress(
                args.root, None, datetime.now(timezone.utc))
        except (OSError, ValueError, KeyError, TypeError) as error:
            print(f"unproven: {error}")
            return 2
        print(f"ready: {prompt}; {base}@{sha[:12]}; next {ticket or 'none'} ({state}); flat input {used:,}/{budget:,}")
        return 0
    if args.config:
        from shlex import join
        handler = {"type": "command", "command": join([sys.executable, str(Path(__file__).resolve()),
                                                           "--root", str(args.root.resolve())]), "timeout": 20}
        output = {"hooks": {"Stop": [{"hooks": [handler]}],
                            "PreToolUse": [{"matcher": TOOLS, "hooks": [handler]}]}}
    else:
        try:
            output = handle(args.root, json.load(sys.stdin))
        except (OSError, ValueError, KeyError, TypeError) as error:
            output = {"systemMessage": f"Quantum recovery unproven: {error}"}
    print(json.dumps(output))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
