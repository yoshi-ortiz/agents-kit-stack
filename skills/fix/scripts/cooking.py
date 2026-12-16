"""cooking: a method change is kept only on a better reward, so a change to a shared method needs a cooking record.

`python3 cooking.py --staged` (the pre-commit hook) and `--range A..B` fail when a commit changes a method file and
carries no valid record under `.harness/evals/cooking/`. `--audit` fails when a `provisional` verdict has expired.
A record holds these lines:
  Baseline: <episode>          Change: <episode>
  Waste: <n> -> <n>            lower is better (startup share of input, percent)
  Goliath burn: <n> -> <n>     tokens per newly live ticket, lower is better, `inf` when none went live
  Breach: none | <what>        Verdict: kept | reverted | provisional      Expires: YYYY-MM-DD (provisional only)
  Interval: <low> .. <high> (95% bootstrap, seed <n>)    N: <events>    Minimum effect: <n>    Settings tried: <n>
  Held-out: <campus> agrees | disagrees | none: <why>    Clean findings: <k> of <n> sessions (rule of three: at most <p>%)
  Needs: <sample still missing>    required for `Verdict: inconclusive`, the third outcome next to kept and reverted
Every record carries its interval, N and held-out result. N under 10 events is inconclusive. A kept change needs a
better reward, a baseline that ran, an interval wholly below zero that clears the minimum effect, and a held-out campus
that agrees; a better reward with no breach is never reverted.
A shot of more than one slice also carries its checkpoints, one per CTO QA delivery, and its span:
  Shot: HH:MM-HH:MM
  Checkpoint: HH:MM <sha> <ticket> waste <n> -> <n> burn <n> -> <n> receipt <path> kept|reverted
Each kept checkpoint follows the same rule as the whole record; a reverted one only names its slice. The start, the
checkpoints and the end of a `Shot:` may sit at most `[budget] checkpoint_minutes` apart (default 20), so a long shot
cannot hide a regression until its last minute. `--main <record>` exits 0 only when the verdict and every checkpoint
are kept: that is main-eligible, and the outward push still needs the owner's typed yes.
The verdict must follow the Cooking rule in skills/suite/babysitting/babysitter.md: a breach reverts; less burn keeps; equal
burn keeps only on less waste. Anything else kept is rotten food.
"""
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

METHOD = re.compile(r"^(skills/suite/(babysitting|fat|domain-snob)/[^/]+\.md|skills/(sketch/project|build/implement|ship/ship-and-land|check/observe|"
                    r"fix/facepalms|fix/fix-helper|kit/kit-helper)\.md|skills/[a-z]+/SKILL\.md|AGENTS\.md)$")
RECORDS = ".harness/evals/cooking/"
NUM = r"(inf|[0-9]+(?:\.[0-9]+)?)"


def num(text):
    return float("inf") if text == "inf" else float(text)


def fields(text):
    found = {}
    for key in ("Baseline", "Change", "Breach", "Verdict", "Expires", "Held-out", "Interval", "N", "Minimum effect", "Settings tried", "Clean findings", "Needs"):
        m = re.search(rf"^{key}:\s*(.+)$", text, re.M)
        if m:
            found[key] = m.group(1).strip()
    for key in ("Waste", "Goliath burn"):
        m = re.search(rf"^{key}:\s*{NUM}\s*->\s*{NUM}\s*$", text, re.M)
        if m:
            found[key] = (num(m.group(1)), num(m.group(2)))
    return found


RESULT = ("Interval", "N", "Minimum effect", "Held-out", "Settings tried", "Clean findings")
MIN_N = 10  # events: below this a verdict is a guess, so only inconclusive is allowed


def count(text):
    m = re.match(r"\d+", text)
    return int(m.group()) if m else None


def num_or_none(text):
    m = re.match(r"-?\d+(?:\.\d+)?", text)
    return float(m.group()) if m else None


def interval(text):
    """(low, high) of `-22 .. -8 (...)`, or (None, None) for `none: why`."""
    m = re.match(rf"\s*(-?\d+(?:\.\d+)?)\s*\.\.\s*(-?\d+(?:\.\d+)?)", text)
    return (float(m.group(1)), float(m.group(2))) if m else (None, None)


def judge_campus(text, root, today=None):
    """[problem] a one-campus record carries (spec LOOP-3): kept only when its window passed and the gate's mistake did not come back."""
    f = dict(re.findall(r"^(Campus|Gate|Test|Since|Expires|Breach|Verdict):\s*(.+?)\s*$", text, re.M))
    missing = [k for k in ("Campus", "Gate", "Test", "Since", "Expires", "Breach", "Verdict") if k not in f]
    if missing:
        return [f"record lacks {', '.join(missing)}"]
    if not any(re.search(rf"def {re.escape(f['Test'])}\b", p.read_text(errors="ignore")) for p in Path(root).rglob("*_test.py")):
        return [f"test `{f['Test']}` does not exist: a change starts with a test from the real transcript"]
    rows = [json.loads(l) for p in Path(root, ".harness/facepalms").glob("*.jsonl") for l in p.read_text().splitlines() if l.strip()]
    back = sum(r.get("rule") == f["Gate"] and r.get("ts", "") > f["Since"] for r in rows)
    if f["Verdict"] == "kept":
        if back or f["Breach"].lower() != "none":
            return [f"rotten food: the mistake came back {back} time(s) or the change breached; the verdict must be reverted"]
        if date.fromisoformat(f["Expires"]) > (today or date.today()):
            return [f"the window runs until {f['Expires']}; the verdict stays provisional"]
    elif f["Verdict"] not in ("provisional", "reverted"):
        return [f"verdict `{f['Verdict']}` is not provisional, kept or reverted"]
    return []


def judge(text, limit=20, root=Path(".")):
    """[problem] a cooking record carries; empty when it is valid and its verdict follows the rule."""
    if re.search(r"^Gate:", text, re.M):
        return judge_campus(text, root)
    f = fields(text)
    missing = [k for k in ("Baseline", "Change", "Waste", "Goliath burn", "Breach", "Verdict", *RESULT) if k not in f]
    if missing:
        return [f"record lacks {', '.join(missing)}"]
    if f["Verdict"] not in ("kept", "reverted", "provisional", "inconclusive"):
        return [f"verdict `{f['Verdict']}` is not kept, reverted, provisional or inconclusive"]
    n, low, high, floor = count(f["N"]), *interval(f["Interval"]), num_or_none(f["Minimum effect"])
    if f["Verdict"] in ("kept", "reverted") and f["Breach"].lower() == "none" and (n is None or n < MIN_N):  # a breach is decisive at any N
        return [f"inconclusive: N={f['N']} is below {MIN_N} events; the verdict must be inconclusive with a `Needs:` line"]
    if f["Verdict"] == "inconclusive" and "Needs" not in f:
        return ["an inconclusive verdict needs a `Needs:` line naming the sample still missing"]
    if f["Verdict"] == "kept":
        if high is None or high >= 0:
            return [f"interval {f['Interval']} spans zero or is missing; a kept change needs an interval wholly below zero"]
        if floor is None or high > -floor:
            return [f"interval {f['Interval']} does not beat the minimum effect {f['Minimum effect']}; the sample cannot tell the change from noise"]
    burn, waste = f["Goliath burn"], f["Waste"]
    slices = judge_checkpoints(text, limit)
    better = f["Breach"].lower() == "none" and (burn[1] < burn[0] or (burn[1] == burn[0] and waste[1] < waste[0]))
    if f["Verdict"] in ("inconclusive", "provisional") and (f["Breach"].lower() != "none" or burn[1] > burn[0] or waste[1] > waste[0]):
        return ["rotten food: a worse measured change is not excused by its verdict; revert it"] + slices
    if f["Verdict"] == "kept" and not better:
        return ["rotten food: the change is kept without a better reward or with a breach; the verdict must be reverted"] + slices
    if f["Verdict"] == "reverted" and better:
        return ["better reward reverted: no breach and less burn (or equal burn and less waste) keeps the change; name the breach or keep it"] + slices
    if f["Verdict"] == "kept" and f["Baseline"].lower().startswith("none"):
        return ["kept without a baseline: no episode was run, so the reward is unmeasured; the verdict must be provisional"] + slices
    if f["Verdict"] == "kept" and not re.match(r"^\S.*\bagrees\b", f["Held-out"]):
        return ["kept without a held-out campus that agrees: `Held-out: <name> agrees`; a disagreement or `none` keeps the record inconclusive"] + slices
    if f["Verdict"] == "provisional" and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", f.get("Expires", "")):
        return ["a provisional verdict needs `Expires: YYYY-MM-DD`"] + slices
    return slices


CHECKPOINT = re.compile(rf"^Checkpoint:\s*(\d{{1,2}}):(\d{{2}})\s+(\S+)\s+(\S+)\s+waste\s+{NUM}\s*->\s*{NUM}\s+burn\s+{NUM}\s*->\s*{NUM}\s+receipt\s+(\S+)\s+(kept|reverted)\s*$", re.M)
SHOT = re.compile(r"^Shot:\s*(\d{1,2}):(\d{2})\s*-\s*(\d{1,2}):(\d{2})\s*$", re.M)


def checkpoints(text):
    """[(minute of day, sha, ticket, waste, burn, receipt, verdict)] in file order."""
    return [(int(m[1]) * 60 + int(m[2]), m[3], m[4], (num(m[5]), num(m[6])), (num(m[7]), num(m[8])), m[9], m[10])
            for m in CHECKPOINT.finditer(text)]


def slice_limit(root=Path(".")):
    try:
        import tomllib
        return int(tomllib.loads((Path(root) / "guardrail.toml").read_text()).get("budget", {}).get("checkpoint_minutes", 20))
    except (OSError, ValueError):
        return 20


def judge_checkpoints(text, limit=20):
    """[problem] a record's checkpoints carry; empty with none declared and no `Shot:` line."""
    shot, points, problems = SHOT.search(text), checkpoints(text), []
    if shot and not points:
        return ["a shot with a `Shot:` span has no `Checkpoint:` line"]
    for minute, sha, ticket, waste, burn, receipt, verdict in points:
        if verdict == "kept" and not (burn[1] < burn[0] or (burn[1] == burn[0] and waste[1] < waste[0])):
            problems.append(f"checkpoint {sha} {ticket} is kept without a better reward: mark it reverted")
    if shot:
        start, end = int(shot[1]) * 60 + int(shot[2]), int(shot[3]) * 60 + int(shot[4])
        marks = [start] + sorted(p[0] for p in points) + [end]
        for before, after in zip(marks, marks[1:]):
            if after - before > limit:
                problems.append(f"{after - before} min pass between {before // 60:02d}:{before % 60:02d} and "
                                f"{after // 60:02d}:{after % 60:02d} with no checkpoint (limit {limit})")
    return problems


def main_eligible(text):
    return judge(text) == [] and fields(text).get("Verdict") == "kept" and all(p[6] == "kept" for p in checkpoints(text))


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def check(changed, root=Path(".")):
    """[problem] for the files one commit changes."""
    methods = [c for c in changed if METHOD.match(c)]
    records = [c for c in changed if c.startswith(RECORDS) and c.endswith(".md")]
    if not methods:
        return []
    if not records:
        return [f"method change ({', '.join(methods[:3])}) carries no cooking record under {RECORDS}"]
    problems = []
    for record in records:
        problems += [f"{record}: {p}" for p in judge((Path(root) / record).read_text(), slice_limit(root), root)]
    return problems


def audit(root=Path("."), today=None):
    today = today or date.today()
    problems = []
    for path in sorted((Path(root) / RECORDS).glob("*.md")):
        f = fields(path.read_text())
        if f.get("Verdict") == "provisional" and f.get("Expires") and date.fromisoformat(f["Expires"]) < today:
            problems.append(f"{path.name}: provisional verdict expired {f['Expires']}; rerun the episode or revert")
    return problems


def main(argv, out=print):
    if argv[:1] == ["--audit"]:
        problems = audit()
    elif argv[:1] == ["--main"] and len(argv) == 2:
        text = Path(argv[1]).read_text()
        problems = [] if main_eligible(text) else ["record is not main-eligible: needs verdict kept and every checkpoint kept"]
    elif argv[:1] == ["--staged"]:
        problems = check(git("diff", "--cached", "--name-only").split())
    elif argv[:1] == ["--range"] and len(argv) == 2:
        problems = check(git("diff", "--name-only", argv[1]).split())
    else:
        out("usage: cooking.py --staged | --range A..B | --audit | --main <record>")
        return 2
    for problem in problems:
        out(f"FAIL: cooking: {problem}")
    return int(bool(problems))


if __name__ == "__main__":
    import firing
    code = main(sys.argv[1:])
    if sys.argv[1:2] in (["--staged"],):
        firing.log("cooking", code, None, base=".harness/gates")
    raise SystemExit(code)
