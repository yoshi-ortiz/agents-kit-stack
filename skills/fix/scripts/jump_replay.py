"""jump_replay: replay raw listings through jump.py's decision and say whether the method may be kept (REF-29 cooking).

`python3 jump_replay.py SCENARIOS.json` prints one line per scenario and `kept` when every printed line's first word and
every `--verify` verdict matches what the scenario expects, `reverted` otherwise. Exit 0 only on `kept`.
"""
import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jump  # noqa: E402


def replay(data):
    """(verdict, lines)."""
    lines, bad = [], 0
    for s in data["scenarios"]:
        printed, _ = jump.report(s["sessions"], s["cwd"], s["open"], s["tank"], jump.when(s["now"]), s["jumps"],
                                 ordered=s.get("ordered", False), lab_id=s.get("lab"))
        got = [l.split(":")[0].split(" ")[0] for l in printed]
        ok = got == s["expect"]
        bad += not ok
        lines.append(f"{'ok  ' if ok else 'FAIL'} {s['name']}: {' '.join(got)}" + ("" if ok else f" (expected {' '.join(s['expect'])})"))
    for v in data.get("verify", []):
        got, why = jump.verify(v["cwd"], v["jumps"], jump.when(v["now"]), v["commits"])
        ok = got == v["expect"]
        bad += not ok
        lines.append(f"{'ok  ' if ok else 'FAIL'} verify {v['name']}: {got}" + ("" if ok else f" (expected {v['expect']})"))
    verdict = "reverted" if bad else "kept"
    return verdict, lines + [f"{verdict}: {len(data['scenarios'])} scenario(s), {len(data.get('verify', []))} verify"]


def main(argv, out=print):
    if not argv:
        out("usage: jump_replay.py SCENARIOS.json")
        return 2
    verdict, lines = replay(json.loads(Path(argv[0]).read_text()))
    for line in lines:
        out(line)
    return 0 if verdict == "kept" else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
