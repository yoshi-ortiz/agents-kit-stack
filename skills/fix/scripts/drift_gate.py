#!/usr/bin/env python3
"""drift_gate: runtime PreToolUse and CLI gate that refuses dementia.

Single owner of the drift verdict:
- Current-turn check: once the active turn has produced an assistant step, edits or commands are denied unless
  the turn named an active epic or ticket id from the campus roadmap (ROADMAP.md / TODO.md).
- Ceiling check: denies tool calls when session derail ratio exceeds the fixed ceiling (default 0.50).
- Recovery: directs the caller to state the end state or perform a quantum jump cure (spawn fresh in a proper rail).

Modes:
- Claude Code PreToolUse (payload carries `transcript_path`; a deny is exit 2 with the reason on stderr):
    python3 drift_gate.py --claude-hook
- PreToolUse hook (reads Antigravity hook JSON on stdin, prints {"decision": "allow"|"deny", ...}):
    python3 drift_gate.py --hook [--root <dir>] [--ceiling 0.50]
- CLI check (exits 0 on allow, 1 on deny):
    python3 drift_gate.py <transcript.jsonl> [--root <dir>] [--ceiling 0.50]
"""
from dataclasses import dataclass
import importlib.util
import json
import os
from pathlib import Path
import re
import sys
import tomllib

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
# By path: `skills/kit/bigbang/pits.py` is a shim another test may have cached as `pits`.
_spec = importlib.util.spec_from_file_location("fix_pits", HERE / "pits.py")
pits = importlib.util.module_from_spec(_spec)
sys.modules["fix_pits"] = pits
_spec.loader.exec_module(pits)

DEFAULT_CEILING = 0.50
MIN_TURNS = 6  # a ratio over fewer turns is noise: two goldfish were denied at "0/3 turns" on 2026-12-02


@dataclass(frozen=True)
class GateVerdict:
    decision: str  # "allow" | "deny"
    reason: str = ""
    derail: float | None = None
    turn_stated: bool | None = None


def load_rail(root: Path) -> dict:
    path = root / "guardrail.toml"
    if not path.is_file():
        return {}
    try:
        return tomllib.loads(path.read_text())
    except (OSError, tomllib.TOMLDecodeError):
        return {}


def active_ticket_ids(root: Path, rail: dict | None = None) -> re.Pattern | None:
    rail = rail if rail is not None else load_rail(root)
    return pits.campus_ids(root, rail)


def first_prompt(rows: list[dict]) -> str:
    """The owner's first prompt, without the host's metadata block."""
    for row in pits.transcript_rows(rows):
        if row.get("type") != "user":
            continue
        content = (row.get("message") or {}).get("content")
        text = content if isinstance(content, str) else " ".join(
            p.get("text", "") for p in content or [] if isinstance(p, dict) and p.get("type") == "text")
        return text.split("<ADDITIONAL_METADATA>")[0]
    return ""


def prompt_ids(text: str, rail: dict | None = None) -> re.Pattern | None:
    """The ids the first prompt named (`shot CONF-1`): the end state of a campus with no roadmap ids."""
    pattern = ((rail or {}).get("ids") or {}).get("pattern", "[A-Z][A-Z0-9]*-[0-9]+")
    ids = sorted(set(re.findall(pattern, text)), key=len, reverse=True)
    return re.compile(r"(?<![\w-])(?:" + "|".join(map(re.escape, ids)) + r")(?![\w-])") if ids else None


def live_transcript_path(env: dict | None = None) -> Path | None:
    env = env if env is not None else os.environ
    cid = env.get("ANTIGRAVITY_CONVERSATION_ID", "").strip()
    app_dir = env.get("ANTIGRAVITY_APP_DATA_DIR", "").strip()
    if not cid or not app_dir:
        return None
    candidate = Path(app_dir) / "brain" / cid / ".system_generated" / "logs" / "transcript.jsonl"
    return candidate if candidate.is_file() else None


def _parse_rows(transcript_path: Path) -> list[dict]:
    rows = []
    for line in transcript_path.read_text().splitlines():
        if line.strip().startswith("{"):
            try:
                rows.append(json.loads(line))
            except ValueError:
                pass
    return rows


def current_turn_state(rows: list[dict], end_ids: re.Pattern) -> tuple[bool, bool]:
    """Return (has_assistant_step_in_turn, stated_active_id_in_turn) for the latest user turn."""
    norm = list(pits.transcript_rows(rows))
    last_user = -1
    for idx, row in enumerate(norm):
        if row.get("type") == "user":
            msg = row.get("message") or {}
            content = msg.get("content")
            parts = [content] if isinstance(content, str) else content or []
            if any((isinstance(p, str) and p.strip()) or (isinstance(p, dict) and p.get("type") == "text" and p.get("text", "").strip()) for p in parts):
                last_user = idx
    tail = norm[last_user:] if last_user >= 0 else norm
    has_assistant = False
    stated = False
    for row in tail:
        rtype = row.get("type")
        if rtype == "assistant":
            has_assistant = True
        msg = row.get("message") or {}
        content = msg.get("content")
        parts = [content] if isinstance(content, str) else content or []
        for p in parts:
            text = p if isinstance(p, str) else p.get("text", "") if isinstance(p, dict) and p.get("type") == "text" else ""
            if text and end_ids.search(text):
                stated = True
    return has_assistant, stated


CURE = ("call start_session with initiation own_initiative, context fresh, cwd {root} and the prompt "
        "`shot ROADMAP.md`, then end this turn; the fresh session takes over and this one stops editing")


def evaluate(
    root: Path,
    transcript_path: Path | None,
    ceiling: float = DEFAULT_CEILING,
    require_turn_id: bool = True,
) -> GateVerdict:
    root = Path(root)
    rail = load_rail(root)
    budget = rail.get("budget") or {}
    if "derail_ceiling" in budget:
        try:
            ceiling = float(budget["derail_ceiling"])
        except (TypeError, ValueError):
            pass
    if transcript_path is None or not Path(transcript_path).is_file():
        return GateVerdict(decision="allow", reason="no transcript")

    transcript_path = Path(transcript_path)
    rows = _parse_rows(transcript_path)
    if not rows:
        return GateVerdict(decision="allow", reason="empty transcript")
    # Only a shot is gated: a prompt naming an id or saying `shot`. A question has no end state to drift from.
    # A campus with no roadmap ids is gated on the ids its first prompt named.
    prompt = first_prompt(rows)
    named = prompt_ids(prompt, rail)
    if named is None and not re.search(r"\bshot\b", prompt):
        return GateVerdict(decision="allow", reason="not a shot: the first prompt named no id")
    end_ids = active_ticket_ids(root, rail) or named
    if end_ids is None:
        return GateVerdict(decision="allow", reason="no end state named by the roadmap or the first prompt")

    has_assistant, stated = current_turn_state(rows, end_ids)
    measured = pits.measure(transcript_path, end_ids=end_ids)
    derail = measured.get("derail")

    try:
        min_turns = int(budget.get("derail_min_turns", MIN_TURNS))
    except (TypeError, ValueError):
        min_turns = MIN_TURNS
    if derail is not None and derail > ceiling and measured.get("turns", 0) >= min_turns:
        return GateVerdict(
            decision="deny",
            reason=(
                f"Drift gate: derail {round(100 * derail)}% exceeds {round(100 * ceiling)}% ceiling "
                f"(end state restated in {measured.get('turns', 0) - measured.get('unstated', 0)}/{measured.get('turns', 0)} turns). "
                "Stop and perform a quantum jump cure: " + CURE.format(root=root)
            ),
            derail=derail,
            turn_stated=stated,
        )

    if require_turn_id and has_assistant and not stated:
        return GateVerdict(
            decision="deny",
            reason=(
                "Drift gate: current turn named no active epic or ticket id from the campus roadmap. "
                "State the epic, ticket, and visible result first, or perform a quantum jump cure: " + CURE.format(root=root)
            ),
            derail=derail,
            turn_stated=stated,
        )

    return GateVerdict(decision="allow", derail=derail, turn_stated=stated)


def hook_main(root: Path, ceiling: float = DEFAULT_CEILING) -> int:
    try:
        payload = json.loads(sys.stdin.read() or "{}")
    except ValueError:
        print(json.dumps({"decision": "allow"}))
        return 0
    cwd = Path(payload.get("cwd") or root)
    transcript = live_transcript_path()
    verdict = evaluate(cwd, transcript, ceiling=ceiling)
    out = {"decision": verdict.decision}
    if verdict.reason and verdict.decision == "deny":
        out["reason"] = verdict.reason
    print(json.dumps(out))
    return 0


def claude_hook_main(root: Path, ceiling: float = DEFAULT_CEILING) -> int:
    """Retired as a gate (2026-12-03): sessions that loaded the hook before it left settings.json still call this, and it
    denied a healthy CEO at "3/17 turns" and told it to jump. It now always allows; the verdict is `fix pits` and
    `jump.py`, taken by the LAB. Kept so an old hook entry fails open instead of erroring."""
    sys.stdin.read()
    return 0


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    root = Path.cwd()
    ceiling = DEFAULT_CEILING
    hook_mode = claude_mode = False
    target: Path | None = None
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg == "--hook":
            hook_mode = True
        elif arg == "--claude-hook":
            claude_mode = True
        elif arg == "--root" and i + 1 < len(argv):
            root = Path(argv[i + 1])
            i += 1
        elif arg == "--ceiling" and i + 1 < len(argv):
            ceiling = float(argv[i + 1])
            i += 1
        elif not arg.startswith("-"):
            target = Path(arg)
        i += 1
    if claude_mode:
        return claude_hook_main(root, ceiling=ceiling)
    if hook_mode:
        return hook_main(root, ceiling=ceiling)
    verdict = evaluate(root, target or live_transcript_path(), ceiling=ceiling)
    if verdict.decision == "deny":
        print(f"FAIL: drift-gate: {verdict.reason}")
        return 1
    pct = f"{round(100 * verdict.derail)}%" if verdict.derail is not None else "n/a"
    print(f"ok: drift-gate: derail {pct}, turn_stated={verdict.turn_stated}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
