"""prosegate: block a final reply that carries a long prose paragraph, once; the owner wants results, not prose.

  python3 prosegate.py < stop-event.json   Stop hook: prints {"decision":"block","reason":...} once per stop
A prose paragraph is a block of more than MAX words that is not a list, a table, a code fence or the TLDR line.
Stdlib, no model.
"""
import json
import re
import sys

MAX = 60
FENCE = re.compile(r"```.*?```", re.S)


def longest(text):
    """Words in the longest prose paragraph; lists, tables, quotes and the TLDR line are not prose."""
    paras = FENCE.sub("", text).split("\n\n")
    return max((len(p.split()) for p in paras if not re.match(r"\s*(\||[-*•>]|\d+\.|TLDR:|#|[^\x00-\x7f\w])", p)), default=0)


def verdict(event):
    if event.get("stop_hook_active"):
        return ""
    n = longest(event.get("last_assistant_message", ""))
    return f"A paragraph of {n} words is prose; the owner wants results. Rewrite as bullets or a table, one line each, then the TLDR." if n > MAX else ""


if __name__ == "__main__":
    try:
        why = verdict(json.load(sys.stdin))
    except ValueError:
        sys.exit(0)
    if why:
        print(json.dumps({"decision": "block", "reason": why}))
