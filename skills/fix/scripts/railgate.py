"""railgate: enforce a rail at the tool boundary, not in the model's discretion, from the contract list's checks.

  brief   for a PreToolUse hook on `mcp__ccd_turn__wrap_up`: refuses an owner brief whose ask is a decided step
          (contracts.DECIDED) or whose recap is not in the owner's language when the campus notes declare it
          (contracts.spanish_share).
Each rule is a function over the pending call, so a new rail is one entry here and one contract, never new prose.
The hook is not installed by default: adding it to settings.json is the owner's call.
"""
import json
import re
import sys
import tomllib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import contracts  # noqa: E402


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


def brief(payload, err=sys.stderr):
    call = payload.get("tool_input") or {}
    problems = [p for p in (decided_ask(call), wrong_language(call, owner_language(payload.get("cwd") or "."))) if p]
    for problem in problems:
        print(f"rail gate: {problem}", file=err)
    return 2 if problems else 0


def main(argv, stdin=sys.stdin):
    try:
        payload = json.load(stdin)
    except ValueError:
        return 0
    return brief(payload) if argv[:1] == ["brief"] else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
