"""grantgate: an approval the owner already typed is the confirmation. A reply that asks for it again is blocked, with his own words.

  python3 grantgate.py < stop-event.json   Stop hook: blocks the reply that re-asks a step the owner granted in the last few turns
  python3 grantgate.py replay FILE...      check saved Claude or Codex transcripts for a possible repeated ask
Read from 126 saved sessions (2026-12): the owner typed "go" or "you have my approval" twice or more in 14 of the 37 sessions where he granted
anything, six times in one loklik session, because the agent's own gate asked again ("¿Confirmas que...?", "Reply go"). The fix is not a softer
tone: it is that a grant is remembered. A reply may still name ONE act only the owner can do (press a button, move paper); it may not ask again
for permission to do what a tool can. Stdlib, no model.
"""
import json
import re
import sys
from pathlib import Path

WINDOW = 6  # owner turns a grant stays binding for
GRANT = re.compile(
    r"^\s*(yes,?\s*|yeah,?\s*|ok(ay)?,?\s*)?(go( ahead)?\b|do it\b|just do it|just (eject|run|use|fix|click|go)\b)"
    r"|you have (my )?(approval|full control|everything( you need)?|control)\b|\bfigure it out\b|\byou'?re (approved|allowed)\b|\bapproved\b|you (can|may) (run|do|use|click) (this|it|that)"
    r"|\bdon'?t block (on )?me\b|you can (draw|tune|move)\b", re.I)
REASK = re.compile(
    r"(¿?(confirmas|confirm\w*|me confirmas)\b|are you sure|ok to proceed|do you confirm|can you confirm|reply `?go|say `?go|tell me when|"
    r"should i (go ahead|proceed|run|start|begin|continue)|shall i|want me to (run|start|go|proceed|continue)|¿(lo hago|corro|procedo|empiezo|sigo)|go ahead\?|is (that|this) ok"
    r"|or keep the \w+\?|¿(mueves|enciendes|amplío|subo|me autorizas)\b|\bdecide si\b)", re.I)
SKIP = re.compile(r"```.*?```|`[^`\n]*`", re.S)


def is_grant(text):
    return bool(GRANT.search(text.strip())) and not text.strip().endswith("?")


def turns(path):
    """[(role, text)] in order: owner messages and the last text of each assistant turn."""
    out = []
    try:
        lines = Path(path).read_text(errors="ignore").splitlines()
    except OSError:  # a new session has no transcript yet
        return out
    for line in lines:
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if row.get("type") == "USER_INPUT":
            raw = str(row.get("content") or "")
            m = re.search(r"<USER_REQUEST>\s*(.*?)\s*</USER_REQUEST>", raw, re.S)
            t = (m.group(1) if m else raw).strip()
            if t and len(t) < 800:
                out.append(("owner", t))
            continue
        if row.get("type") == "PLANNER_RESPONSE" and str(row.get("content") or "").strip():
            t = str(row["content"])
            if out and out[-1][0] == "agent":
                out[-1] = ("agent", t)
            else:
                out.append(("agent", t))
            continue
        msg = row.get("message") or {}
        c = msg.get("content")
        if row.get("type") == "user" and not row.get("isMeta"):
            t = c if isinstance(c, str) else "\n".join(x.get("text", "") for x in c or [] if isinstance(x, dict) and x.get("type") == "text")
            if t.strip() and not t.startswith(("<", "[Request", "Caveat:")) and len(t) < 800:
                out.append(("owner", t.strip()))
        elif row.get("type") == "assistant":
            t = "\n".join(x.get("text", "") for x in c or [] if isinstance(x, dict) and x.get("type") == "text") if isinstance(c, list) else ""
            if t.strip():
                if out and out[-1][0] == "agent":
                    out[-1] = ("agent", t)
                else:
                    out.append(("agent", t))
    return out


def codex_turns(path):
    """Read owner messages and final Codex replies without tools or progress text."""
    result = []
    try:
        lines = Path(path).read_text(errors="ignore").splitlines()
    except OSError:  # a new session has no transcript yet
        return result
    for line in lines:
        try:
            row = json.loads(line)
        except ValueError:
            continue
        payload = row.get("payload") or {}
        if row.get("type") != "response_item" or payload.get("type") != "message":
            continue
        role = payload.get("role")
        if role not in ("user", "assistant") or (role == "assistant" and payload.get("phase") not in (None, "final_answer")):
            continue
        text = "\n".join(block["text"] for block in payload.get("content", [])
                         if isinstance(block, dict) and isinstance(block.get("text"), str)).strip()
        if text and not (role == "user" and text.startswith(("<", "[Request", "Caveat:", "# AGENTS.md instructions", "# Response annotations:"))):
            result.append(("owner" if role == "user" else "agent", text))
    return result


def repeated_ask(seq):
    if not seq or seq[-1][0] != "agent":
        return ""
    reply = SKIP.sub(" ", seq[-1][1]).strip()
    if not REASK.search(reply[-350:]):
        return ""
    owners = [t for r, t in seq if r == "owner"][-WINDOW:]
    grant = next((t for t in reversed(owners) if is_grant(t)), None)
    if not grant:
        return ""
    return (f'You asked the owner to confirm again, and he already said: "{grant[:120]}". Take that as the confirmation and do the step. '
            "If only he can do one act (press a button, move the paper), name that one act and do everything else.")


def verdict(path):
    return repeated_ask(turns(path))


def main(argv):
    if argv[:1] == ["replay"]:
        blocked = checked = 0
        for f in argv[1:]:
            checked += 1
            codex = codex_turns(f)
            why = repeated_ask(codex) if codex else verdict(f)
            if why:
                blocked += 1
                print(f"{Path(f).stem[:10]}: {why[:150]}")
        print(f"possible repeated ask in the last reply of {blocked} of {checked} transcripts")
        return 0
    event = json.load(sys.stdin)
    if event.get("stop_hook_active"):
        return 0
    why = verdict(event.get("transcript_path", ""))
    if not why:  # the one Stop hook the campus already runs also holds the behavior gates
        try:
            import behavior
            why = behavior.verdict(event)
        except Exception:  # noqa: BLE001 - a broken check never traps a reply
            why = ""
    if why:
        print(json.dumps({"decision": "block", "reason": why}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
