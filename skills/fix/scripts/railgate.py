"""railgate: enforce a rail at the tool boundary, not in the model's discretion, from the contract list's checks.

  brief   for a PreToolUse hook on `mcp__ccd_turn__wrap_up`: refuses an owner brief whose ask is a decided step
          (contracts.DECIDED) or whose recap is not in the owner's language when the campus notes declare it
          (contracts.spanish_share).
  session  for a PreToolUse hook on `start_session`, `send_message` and `detach_session`: refuses a detach of a CEO, CTO or
          goldfish (nesting), a message to a LAB session that does not open with `method:` (bubbling), and a `shot ROADMAP.md`
          start outside a campus folder (misplacement). It reads the tree snapshot `jump.py --record-tree` writes
          (`~/.claude/tree.json`, or TREE_FILE), so it needs no session listing at hook time.
  campus-work  for a PreToolUse hook on Edit, Write and Bash: refuses a LAB session that writes or commits in a campus.
  codex-launch  read-only preflight for an explicit model on a pending Codex launch.
Each rule is a function over the pending call, so a new rail is one entry here and one contract, never new prose.
Installed at user level in ~/.claude/settings.json on the owner's machine (audit 2026-12-06). The `session` rules read the
tree snapshot and pass every call when `~/.claude/tree.json` is missing, so they act only after `jump.py --record-tree` ran.
"""
import importlib.util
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


def from_lab(cwd):
    lab = Path(__file__).resolve().parents[3]
    return bool(cwd) and lab in (Path(cwd).resolve(), *Path(cwd).resolve().parents)


def starts_manager(call):
    prompt, title = str(call.get("prompt", "")), str(call.get("title", ""))
    return bool(re.match(r"(?i)\s*shot\s+@?ROADMAP\.md\b", prompt) or re.search(r"(?i)\byou are (the |a |our )?(manager|ceo)\b", prompt)
                or re.search(r"(?i)\bceo\b|^\s*manager\b", title))


APP_SESSIONS = Path.home() / "Library/Application Support/Claude/claude-code-sessions"
READ_ONLY_AGENTS = ("Explore", "Plan", "web-fetch", "claude-code-guide")


def caller_title(session_id, root=APP_SESSIONS):
    """The desktop app's title for a hook's session_id; '' when it cannot be read."""
    for f in Path(root).glob("*/*/local_*.json") if session_id else ():
        try:
            text = f.read_text()
            if session_id in text and (row := json.loads(text)).get("cliSessionId") == session_id:
                return str(row.get("title", ""))
        except (OSError, ValueError):
            continue
    return ""


def transcript_title(path):
    """The last title a transcript records; a terminal session has one there and none in the desktop app's files."""
    try:
        found = re.findall(r'"customTitle":\s*("(?:[^"\\]|\\.)*")', Path(path).read_text(errors="ignore"))
    except (OSError, TypeError):
        return ""
    return json.loads(found[-1]) if found else ""


def nesting(payload, title=None, err=sys.stderr):
    """Manager > Architect > Genius, and the Genius is the last level. Exit 2 refuses; an unknown caller passes."""
    import jump
    title = caller_title(payload.get("session_id")) or transcript_title(payload.get("transcript_path")) if title is None else title
    who, name, call = jump.role({"title": title}), str(payload.get("tool_name", "")), payload.get("tool_input") or {}
    starts = name.endswith(("start_session", "hand_off_to_session"))
    problem = None
    if who == "swe" and (starts or name == "Agent"):
        problem = "a Genius (goldfish) is the last nesting level: it starts no session and no subagent. Do the work, or report to your Architect"
    elif name == "Agent" and (who in ("cto", "ceo", "lab") or from_lab(payload.get("cwd"))) and call.get("subagent_type") not in READ_ONLY_AGENTS:
        problem = "a specialist is a nested session the owner can see in the sidebar, not a hidden subagent: start_session with a title that opens `Genius:`, a named model and effort"
    elif (who == "cto" and starts and not starts_manager(call)
          and not (call.get("proposal_id") or jump.role({"title": call.get("title", "")}) == "swe")):
        problem = "name the specialist's session `Genius: <ticket>` so it is held as the last level"
    if (not problem and starts and jump.role({"title": call.get("title", "")}) == "swe"
            and call.get("initiation") != "offer" and not call.get("proposal_id")):
        model, effort = str(call.get("model") or ""), call.get("effort")
        wrong = []
        if not re.search(r"sonnet|haiku", model) or effort != ("high" if "haiku" in model else "low"):
            wrong.append("a Genius runs Sonnet at low effort or Haiku at high effort: pass model and effort")
        if not re.search(r"(?im)^\s*eval:\s*\S", str(call.get("prompt", ""))):
            wrong.append("a Genius hill-climbs an eval: the brief needs an `Eval: <command and the number it prints>` line")
        if not re.search(r"(?im)^\s*skill:\s*[\w.-]+:[\w.-]+", str(call.get("prompt", ""))):
            wrong.append("a Genius loads its method: the brief needs `Skill: publisher:skill`, which it loads first with the kit")
        prompt = str(call.get("prompt", ""))
        if not re.search(r"(?im)^\s*owner'?s (?:exact )?words?:\s*\S", prompt):
            wrong.append("a brief carries the owner's words, copied: add an `Owner's words: \"...\"` line, so the goldfish does the job he asked for and no wider")
        if re.search(r"(?i)\b(?:by|via|with)\s+(?:a\s+)?send_?message\b|reply (?:to me )?by send_?message", prompt):
            wrong.append("a goldfish started here cannot message back without the owner's click: tell it to report by commit and a REPORT.md in its destination folder")
        problem = "; ".join(wrong) or None
    if problem:
        print(f"rail gate: {problem}", file=err)
    return 2 if problem else 0


def session(payload, err=sys.stderr, snapshot=None):
    """Exit 2 for a call that breaks nesting, bubbling or placement; 0 otherwise (and for a target the snapshot does not know)."""
    import jump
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
    elif name.endswith(("start_session", "hand_off_to_session")) and from_lab(payload.get("cwd")) and starts_manager(call):
        problem = ("a Manager is never nested under the LAB: do not start it from here. The Super Human opens it top-level in the campus "
                   "folder; coach its Architect instead")
    elif (name.endswith("start_session") and from_lab(payload.get("cwd")) and jump.role({"title": call.get("title", "")}) == "swe"
          and call.get("cwd") and not from_lab(call.get("cwd"))):
        problem = ("a campus Genius is nested under the campus Architect, not under the LAB: message the CTO to start it on its own turn, "
                   "or ask the owner to click its card")
    elif name.endswith("start_session") and str(call.get("prompt", "")).strip() == "shot ROADMAP.md":
        folder = Path(str(call.get("cwd") or ""))
        if not call.get("cwd") or "/.claude/worktrees/" in str(folder) or not (folder / "guardrail.toml").is_file():
            problem = (f"a `shot ROADMAP.md` start belongs in its campus folder (a directory holding guardrail.toml), not "
                       f"{call.get('cwd') or 'the starter\'s folder'}")
    if problem:
        print(f"rail gate: {problem}", file=err)
    return 2 if problem else 0

GIT_WRITE = re.compile(r"\bgit\s+(?:-C\s+(\S+)\s+)?(?:add|commit|push|merge|rebase|reset|checkout|switch|cherry-pick|revert|apply|am)\b")


def campus_of(path):
    """The campus folder (holds guardrail.toml, outside the LAB) that contains path, or None."""
    path = Path(path).resolve()
    # a folder whose `.claude/worktrees` holds this path is the checkout the worktree was cut from: the same repo, never a campus
    return next((p for p in (path, *path.parents) if (p / "guardrail.toml").is_file() and not from_lab(p)
                 and (p / ".claude" / "worktrees") not in path.parents), None)


def campus_work(payload, err=sys.stderr):
    """A LAB session coaches a campus Architect; it does not write or commit in the campus itself. Reads pass."""
    cwd, call, name = payload.get("cwd"), payload.get("tool_input") or {}, payload.get("tool_name")
    if not from_lab(cwd):
        return 0
    targets = []
    if name in ("Edit", "Write", "NotebookEdit"):
        targets = [call.get("file_path") or call.get("notebook_path")]
    elif name == "Bash":
        command, here = str(call.get("command", "")), cwd
        for part in re.split(r"&&|\|\||[;\n|]", command):
            if m := re.match(r"\s*cd\s+(\S+)", part):
                here = Path(here) / Path(m[1].strip("\"'")).expanduser()
            elif m := GIT_WRITE.search(part):
                targets.append(Path(here) / Path((m[1] or ".").strip("\"'")).expanduser())
    campus = next(filter(None, (campus_of(Path(cwd) / t) for t in targets if t)), None)
    if campus:
        print(f"rail gate: {campus.name} is a campus: its Architect does this work. Coach them by message, ending with an echo request", file=err)
    return 2 if campus else 0

def curated(payload, err=sys.stderr):
    """Stop: a curated file that cites a disregarded folder holds the reply once (guardrail `[context] curated`)."""
    if payload.get("stop_hook_active"):
        return 0
    path = Path(__file__).resolve().parents[2] / "suite/determdinistic/context.py"
    spec = importlib.util.spec_from_file_location("context", path)
    context = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(context)
        bad = [f"{where}: {what}" for where, what in context.check(payload.get("cwd") or ".")[0] if what.endswith("a disregarded folder")]
    except (OSError, ValueError):
        return 0
    if bad:
        print(f"rail gate: {bad[0]}. Curate the fact into the spec, or drop the link", file=err)
    return 2 if bad else 0

RELEASE_WRITE = re.compile(r"(>>?|\btee\b|\bcp\b|\bmv\b|\brm\b|\bsed -i|\btouch\b|\bmkdir\b)[^;&|]*\breleases/v\d")


def release(payload, err=sys.stderr):
    """releases/v*/ is written only through Edit or Write, where the president is asked (permissions.ask)."""
    command = str((payload.get("tool_input") or {}).get("command", ""))
    if payload.get("tool_name") == "Bash" and RELEASE_WRITE.search(command):
        print("rail gate: a release page is a president-approved delivery: write it with Write or Edit, so the president is asked", file=err)
        return 2
    return 0


def patronizing(call):
    text = f"{call.get('recap', '')} {call.get('ask', '')}"
    hits = watch.patronizing_hits(text)
    if hits:
        rule, matched = hits[0]
        return (f'patronizing phrasing [{rule}] ("{matched}") in owner brief: speak plainly as a peer, '
                'result first, say "broken" when it is broken, and retry')


def invalid_topic(call):
    return dementia_gate.prefix_topic_error(str(call.get("ask") or ""))


HELD = "a CTO leads, it does not type"


def hands_on(payload):
    """A CTO's brief is held once when it committed code itself and never started a goldfish (docs commits pass)."""
    import jump
    path = payload.get("transcript_path")
    title = caller_title(payload.get("session_id")) or transcript_title(path)
    if jump.role({"title": title}) != "cto":
        return None
    try:
        lines = Path(path).read_text(errors="ignore").splitlines()
    except (OSError, TypeError):
        return None
    typed = False
    for line in lines:
        try:
            content = (json.loads(line).get("message") or {}).get("content")
        except (ValueError, AttributeError):
            continue
        for b in content if isinstance(content, list) else []:
            if not isinstance(b, dict):
                continue
            if b.get("type") == "tool_result" and HELD in str(b.get("content")):
                return None   # said once
            name, call = str(b.get("name", "")), b.get("input") or {}
            if name.endswith("start_session") and jump.role({"title": call.get("title", "")}) == "swe":
                return None   # it leads one
            command = str(call.get("command", ""))
            if name == "Bash" and re.search(r"\bgit\b[^\n;&|]*\bcommit\b", command) and not re.search(r"\bdocs[(:]", command):
                typed = True
    if typed:
        return (f"{HELD}: you committed code yourself with no goldfish open. Before your next ticket call start_session with a title "
                "that opens `Genius:`, model claude-sonnet-5-5 at effort low, and `Skill: publisher:skill` and `Eval: <command and its number>` lines in the prompt; "
                "then read its diff and run the deciding check")


def brief(payload, err=sys.stderr):
    call = payload.get("tool_input") or {}
    problems = [p for p in (decided_ask(call), invalid_topic(call), wrong_language(call, owner_language(payload.get("cwd") or ".")), patronizing(call), hands_on(payload)) if p]
    for problem in problems:
        print(f"rail gate: {problem}", file=err)
    return 2 if problems else 0


def codex_launch(payload, err=sys.stderr):
    """Compare a proposed launch with the owner's choice and the host catalog."""
    if not isinstance(payload, dict):
        print("Codex launch held: expected a JSON object.", file=err)
        return 2
    model = payload.get("model")
    requested = payload.get("requested_model")
    available = payload.get("available_models")
    if not isinstance(model, str) or not model.strip():
        problem = "pass an explicit model"
    elif requested and requested != model:
        problem = f"use the requested model {requested}"
    elif not isinstance(available, list) or model not in available:
        problem = f"{model} is unavailable on this launch surface"
    elif "astra" in model.casefold() and payload.get("approved_model") != model:
        problem = f"obtain explicit owner approval for this launch on {model}"
    else:
        return 0
    print(f"Codex launch held: {problem}.", file=err)
    return 2


def main(argv, stdin=sys.stdin):
    try:
        payload = json.load(stdin)
    except ValueError:
        return codex_launch(None) if argv[:1] == ["codex-launch"] else 0
    if argv[:1] == ["codex-launch"]:
        return codex_launch(payload)
    if argv[:1] == ["session"]:
        return session(payload)
    if argv[:1] == ["release"]:
        return release(payload)
    if argv[:1] == ["curated"]:
        return curated(payload)
    if argv[:1] == ["campus-work"]:
        return campus_work(payload)
    return brief(payload) if argv[:1] == ["brief"] else 0


if __name__ == "__main__":
    import io, json, firing
    raw = sys.stdin.read()
    code = main(sys.argv[1:], stdin=io.StringIO(raw))
    try:
        session = json.loads(raw).get("session_id")
    except (ValueError, AttributeError):
        session = None
    if session and (sys.argv[1:2] in (["brief"], ["session"], ["campus-work"])):
        firing.log("railgate-" + sys.argv[1], code, session)
    raise SystemExit(code)
