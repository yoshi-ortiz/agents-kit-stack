"""delivery: a hop-up is delivered only once its receiver has woken on it.

`python3 delivery.py [--grace MINUTES] [--now ISO] < list_sessions.json` reads the app's session listing and prints one
line per stale hop: a session that started a turn's worth of work, finished, and whose starter (goldfish to CTO,
CTO to CEO) has not run since and is not running now. Exit 1 when any hop is stale, so a keeper pass wakes each
receiver with the printed message. The message carries a pointer, never an instruction: waking is not dispatching.
A hop is stale after `--grace` minutes (default 5). While a hop is younger than that the script prints `recheck: N s`,
so the keeper schedules its next pass for then instead of its usual 20 minutes. The CEO to owner hop has no starter
session and is out of scope.
"""
import json
import sys
from datetime import datetime, timezone

GRACE = 5
ACTIVE = {"working", "running"}


def when(text):
    return datetime.fromisoformat(text.replace("Z", "+00:00"))


def active(session):
    return bool(session.get("isRunning")) or session.get("state") in ACTIVE


def open_hops(sessions, now):
    """[(child, receiver, minutes)] for each finished session whose starter has not run since, however young."""
    live = {s["sessionId"]: s for s in sessions if not s.get("isArchived")}
    found = []
    for child in live.values():
        receiver = live.get(child.get("startedBy") or child.get("nestedUnder"))
        if not receiver or active(child) or active(receiver):
            continue
        done, seen = when(child["lastActivityAt"]), when(receiver["lastActivityAt"])
        if seen < done:
            found.append((child, receiver, (now - done).total_seconds() / 60))
    return found


def stale_hops(sessions, now, grace=GRACE):
    """[{child, receiver, since, minutes, wake}] for each hop open for `grace` minutes or more, oldest first."""
    found = []
    for child, receiver, minutes in open_hops(sessions, now):
        if minutes >= grace:
            name, done = child.get("name") or child["sessionId"], when(child["lastActivityAt"])
            found.append({
                "child": child["sessionId"], "receiver": receiver["sessionId"], "since": child["lastActivityAt"],
                "minutes": round(minutes, 1),
                "wake": f"delivery: {name} ({child['sessionId']}) ended its turn at {done:%H:%M} UTC with its report to "
                        "you and you have not run since; read it, QA it, pass it up."})
    return sorted(found, key=lambda hop: hop["since"])


def recheck_in(sessions, now, grace=GRACE):
    """Seconds until the oldest young hop turns stale (at least 60, the shortest wakeup), or None with none young."""
    young = [minutes for _, _, minutes in open_hops(sessions, now) if minutes < grace]
    return max(60, int((grace - max(young)) * 60) + 1) if young else None


def main(argv, stdin=sys.stdin, out=print):
    grace, now, rest = GRACE, datetime.now(timezone.utc), list(argv)
    while rest:
        flag = rest.pop(0)
        if flag == "--grace" and rest:
            grace = float(rest.pop(0))
        elif flag == "--now" and rest:
            now = when(rest.pop(0))
        else:
            out("usage: delivery.py [--grace MINUTES] [--now ISO] < list_sessions.json")
            return 2
    sessions = json.load(stdin)
    hops, wait = stale_hops(sessions, now, grace), recheck_in(sessions, now, grace)
    if wait:
        out(f"recheck: {wait} s")
    for hop in hops:
        out(f"FAIL: delivery: {hop['child']} -> {hop['receiver']} undelivered {hop['minutes']} min; "
            f"SendMessage {hop['receiver']}: {hop['wake']}")
    return int(bool(hops))


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
