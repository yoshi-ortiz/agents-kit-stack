"""railgate: enforce a rail at the tool boundary, not in the model's discretion, from the contract list's checks.

  brief   for a PreToolUse hook on `mcp__ccd_turn__wrap_up`: refuses an owner brief whose ask is a decided step
          (contracts.DECIDED) or whose recap is not in the owner's language when the campus notes declare it
          (contracts.spanish_share).
  session  for a PreToolUse hook on `start_session`, `send_message` and `detach_session`: refuses a detach of a CEO, CTO or
          goldfish (nesting), a message to a LAB session that does not open with `method:` (bubbling), and a `shot ROADMAP.md`
          start outside a campus folder (misplacement). It reads the tree snapshot `jump.py --record-tree` writes
          (`~/.claude/tree.json`, or TREE_FILE), so it needs no session listing at hook time.
Each rule is a function over the pending call, so a new rail is one entry here and one contract, never new prose.
Installed at user level in ~/.claude/settings.json on the owner's machine (audit 2026-12-06). The `session` rules read the
tree snapshot and pass every call when `~/.claude/tree.json` is missing, so they act only after `jump.py --record-tree` ran.
"""
import json
import os
import re
import sys
import tomllib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import contracts  # noqa: E402
import dementia_gate  # noqa: E402
import watch  # noqa: E402


def owner_language(cwd):
    guard = Path(cwd) / "guardrail.toml"
    try:
        notes = Path(cwd) / (tomllib.loads(guard.read_text()).get("loop") or {}).get("notes", "")
        return "es" if re.search(r"briefs are in Spanish", notes.read_text()) else ""
    except (OSError, ValueError):
        return ""


def decided_ask(call):
    ask = str(call.get("ask") or "")
    if ask and contracts.DECIDED.search(ask):
        return (f'the ask "{ask[:80]}" is a step a rail or the roadmap already decided. Act on it and brief after; '
                "ask the owner only a product choice or a physical step")


def wrong_language(call, lang):
    text = f"{call.get('recap', '')} {call.get('ask', '')}"
    share = contracts.spanish_share(text)
    if lang == "es" and share is not None and share < 0.5:
        return "this brief is not in Spanish, the owner's language. Rewrite it in Spanish and retry"


def tree():
    try:
        return json.loads(Path(os.environ.get("TREE_FILE", Path.home() / ".claude/tree.json")).read_text())
    except (OSError, ValueError):
        return {}


def lookup(snapshot, target):
    target = str(target or "")
    return next((v for i, v in snapshot.items() if len(target) >= 12 and (i == target or i.startswith(target) or target.startswith(i))), None)


def session(payload, err=sys.stderr, snapshot=None):
    """Exit 2 for a call that breaks nesting, bubbling or placement; 0 otherwise (and for a target the snapshot does not know)."""
    snapshot = tree() if snapshot is None else snapshot
    call, name = payload.get("tool_input") or {}, str(payload.get("tool_name", ""))
    problem = None
    if name.endswith("detach_session"):
        who = lookup(snapshot, call.get("session_id"))
        if who and who.get("role") in ("ceo", "cto", "swe"):
            problem = (f"detaching {who.get('role').upper()} {who.get('name')} breaks the nesting: reports and wakes follow it, "
                       "and a detach cannot be undone. Leave it nested")
    elif name.endswith("send_message") or name.endswith("SendMessage"):
        who = lookup(snapshot, call.get("to") or call.get("session_id"))
        if who and who.get("role") == "lab" and not str(call.get("message", "")).lstrip().lower().startswith("method:"):
            problem = (f"{who.get('name')} is a LAB session, outside the delivery path: deliver to your parent, or to the owner "
                       "through the CEO's brief. A method fix the LAB must make opens with `method:`")
    elif name.endswith("start_session") and str(call.get("prompt", "")).strip() == "shot ROADMAP.md":
        folder = Path(str(call.get("cwd") or ""))
        if not call.get("cwd") or "/.claude/worktrees/" in str(folder) or not (folder / "guardrail.toml").is_file():
            problem = (f"a `shot ROADMAP.md` start belongs in its campus folder (a directory holding guardrail.toml), not "
                       f"{call.get('cwd') or 'the starter\'s folder'}")
    if problem:
        print(f"rail gate: {problem}", file=err)
    return 2 if problem else 0


def patronizing(call):
    text = f"{call.get('recap', '')} {call.get('ask', '')}"
    hits = watch.patronizing_hits(text)
    if hits:
        rule, matched = hits[0]
        return (f'patronizing phrasing [{rule}] ("{matched}") in owner brief: speak plainly as a peer, '
                'result first, say "broken" when it is broken, and retry')


def invalid_topic(call):
    return dementia_gate.prefix_topic_error(str(call.get("ask") or ""))


def brief(payload, err=sys.stderr):
    call = payload.get("tool_input") or {}
    problems = [p for p in (decided_ask(call), invalid_topic(call), wrong_language(call, owner_language(payload.get("cwd") or ".")), patronizing(call)) if p]
    for problem in problems:
        print(f"rail gate: {problem}", file=err)
    return 2 if problems else 0


def main(argv, stdin=sys.stdin):
    try:
        payload = json.load(stdin)
    except ValueError:
        return 0
    if argv[:1] == ["session"]:
        return session(payload)
    return brief(payload) if argv[:1] == ["brief"] else 0


if __name__ == "__main__":
    import io, json, firing
    raw = sys.stdin.read()
    code = main(sys.argv[1:], stdin=io.StringIO(raw))
    try:
        session = json.loads(raw).get("session_id")
    except (ValueError, AttributeError):
        session = None
    if session and (sys.argv[1:2] in (["brief"], ["session"])):
        firing.log("railgate-" + sys.argv[1], code, session)
    raise SystemExit(code)
