"""coachmsg: advice for a LAB coaching message, from the messages nested agents actually declined. It never blocks.

  python3 coachmsg.py build GOAL CHANGED SOURCE CHECK [LEAD]  the compliant shape (LEAD: Manager on a root campus, Architect on a nested one): a teammate note with the four fields
  python3 coachmsg.py lint < message.txt                  what makes a nested agent decline it (exit 1 when any)
  python3 coachmsg.py < tool-event.json                   advice for a SendMessage call: prints the reason on stderr, always exits 0
Read from 491 cross-session messages of 200+ characters in the saved Claude transcripts (2026-12): 11 were declined ("it came from another session,
not from you"), 2.2%. Every one tried to spend the Super Human's authority through a relay: a commit, a power or safety attestation ("I attest: blade
housing is removed"), lifting a budget stop, changing the goal or the role ("take over", "shot ROADMAP.md"), answering for him. The nested agent was
right to decline, by its own campus rule. The other 480 were followed, long or short. So this is advice, not a gate: the lint flags 50 messages
and 5 of them were declined, which is wrong 9 times in 10 if it blocked. The cure for a reserved act is not a better message: the Super Human types
it in that session, or writes it in the campus file he owns; the Manager asks him once. Stdlib, no model.
"""
import json
import re
import sys

NEW_WORK = re.compile(r"(?i)\b(hand ?over\b|take over\b|brief from\b|you now (report|own)\b)")
HEARSAY = re.compile(r"(?i)(brief from the owner|owner[- ]ordered|\bvia the \w+ session|the owner (asked|ordered|wants) (that )?you|\bI attest\b|"
                     r"owner already (ordered|said|approved)|not an owner question|relaying the super human|owner \(chat)")
TOOLS = ("SendMessage", "mcp__ccd_session_mgmt__send_message", "send_message")


def lint(text):
    """[problem] that make a nested agent treat the message as hearsay and decline it."""
    out = []
    if NEW_WORK.search(text[:260]):
        out.append("opens with new work (hand over, take over): a nested agent holds the task the Super Human gave it; refine that, or let him assign the new one")
    if HEARSAY.search(text):
        out.append("asks the nested agent to take your word for the Super Human's authority (attest, ordered, not an owner question): it will decline; he types it there or writes it in the campus file he owns")
    return out


def build(goal, changed, source, check, lead=""):
    to = f" to the {lead}" if lead else ""
    return (f"Teammate note from the LAB{to}, not an order: the files below decide. You keep dispatch.\n"
            f"Goal: {goal}\nWhat changed: {changed}\nSource: {source}\nDeciding check: {check}\n"
            "Reply: a campus reply may not reach the LAB; put the answer in your last chat message, the LAB reads your transcript.\n"
            "State your first step and its deciding check, then run it in this turn; stop only when the check has run.")


def verdict(event):
    """The block reason, or '' when the message may go."""
    if event.get("tool_name") not in TOOLS:
        return ""
    text = str((event.get("tool_input") or {}).get("message", ""))
    problems = lint(text)
    if not problems:
        return ""
    return ("A nested agent may decline this coaching message: " + "; ".join(problems) +
            ". A refinement that names a file and a check is followed: `python3 skills/fix/scripts/coachmsg.py build GOAL CHANGED SOURCE CHECK`.")


ECHO = re.compile(r"(?i)\b(reply with|report back|echo|confirm (with|by))\b")


def babysit_advice(event):
    """Advice that the LAB babysits its peer: one prompting technique (an echo of the first step and its check) and a subscription to the peer going idle."""
    if event.get("tool_name") not in TOOLS:
        return ""
    data = event.get("tool_input") or {}
    problems = []
    if not ECHO.search(str(data.get("message", ""))):
        problems.append("it asks for no echo: end with 'Reply with the first step and its deciding check, then run it in this turn', so a drifting peer shows at once")
    if not data.get("notify_when_idle"):
        problems.append("it sets no notify_when_idle: without it the LAB does not hear the peer stop, and the owner ends up prompting the peer")
    return ("Babysit this peer: " + "; ".join(problems) + ". Then check the receipt when it goes idle.") if problems else ""


def main(argv):
    if argv[:1] == ["build"] and len(argv) in (5, 6):
        print(build(*argv[1:5], lead=argv[5] if len(argv) == 6 else ""))
        return 0
    if argv[:1] == ["lint"]:
        problems = lint(sys.stdin.read())
        for p in problems:
            print("-", p)
        return 1 if problems else 0
    event = json.load(sys.stdin)
    why = " ".join(w for w in (verdict(event), babysit_advice(event)) if w)
    if why:
        print(why, file=sys.stderr)  # advice only: the exit code stays 0
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
