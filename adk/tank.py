"""tank: the percent of the 5-hour tank of each login, on every host. The desktop app measures with get_usage; the other two have no such tool.

  python3 adk/tank.py cli|antigravity     measure it now, keep it, and print the percent
A hook only reads the file; past five minutes it starts this in the background."""
import contextlib
import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

HOME = Path.home() / ".claude/adk/tank"
FULL = 32.21  # shortcut: dollars at list price in the one tank of the command line with a known end (refused 2026-12-02T19:14Z), measure again when its plan or its limits change
OLD, HOLDS = 300, 20  # seconds before it is measured again; minutes an estimate holds. A percent with a reset holds until then


def stamp(minutes=0):
    return (datetime.now(timezone.utc) + timedelta(minutes=minutes)).strftime("%Y-%m-%dT%H:%M:%S")


def host(turn):
    """desktop, cli, antigravity, or '' when the chat does not say."""
    for r in reversed(turn.rows):
        if r.get("type") in ("USER_INPUT", "PLANNER_RESPONSE"):
            return "antigravity"
        if r.get("entrypoint"):
            return "desktop" if r["entrypoint"] == "claude-desktop" else "cli"
    return ""


def keep(name, data):
    """Whole or not at all: another hook may be reading it."""
    HOME.mkdir(parents=True, exist_ok=True)
    fresh = HOME / f"{name}.{os.getpid()}.{time.time_ns()}"
    fresh.write_text(json.dumps(data))
    fresh.replace(HOME / f"{name}.json")


def kept(name):
    with contextlib.suppress(OSError, ValueError):
        return json.loads((HOME / f"{name}.json").read_text())
    return {}


def save(login, percent, reset=""):
    keep(login, {"percent": percent, "until": reset[:19] or stamp(HOLDS)})


def estimate(since, until="9", login="cli"):
    import score
    return min(100, 100 * sum(usd or 0 for usd, _, who, *_ in score.shift(since, until=until) if who == login) / FULL)


def quota(text):
    """(percent, reset) of the fullest 5-hour window in `agy usage --json`, or None."""
    groups = json.loads(text)["command"]["data"]["groups"]
    return max(((round(100 * (1 - b["remaining_fraction"]), 1), b.get("reset_time") or "") for g in groups for b in g["buckets"] if b["window"] == "5h" and not b.get("disabled")), default=None)


def measure(login):
    if login == "cli":
        save(login, round(estimate(stamp(-300)), 1))
    elif found := quota(subprocess.run([shutil.which("agy") or str(Path.home() / ".local/bin/agy"), "usage", "--json"], stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=60).stdout):
        save(login, *found)


def read(login, at):
    """The percent at this moment, or 0 when nobody measured it."""
    if not login:
        return 0
    path = HOME / f"{login}.json"
    if login != "desktop" and (not path.exists() or time.time() - path.stat().st_mtime > OLD):
        with contextlib.suppress(OSError):
            HOME.mkdir(parents=True, exist_ok=True)
            path.touch()  # one hook starts it, not each one that waits
            subprocess.Popen([sys.executable, __file__, login], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    found = kept(login)
    return found["percent"] if found and found["until"] > at[:19] else 0


if __name__ == "__main__":
    if sys.argv[1:] not in (["cli"], ["antigravity"]):
        sys.exit(__doc__)
    measure(sys.argv[1])
    print(kept(sys.argv[1]))
