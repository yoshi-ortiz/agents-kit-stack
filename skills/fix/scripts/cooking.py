"""cooking: a method change is kept only on a better reward, so a change to a shared method needs a cooking record.

`python3 cooking.py --staged` (the pre-commit hook) and `--range A..B` fail when a commit changes a method file and
carries no valid record under `rail/evals/cooking/`. `--audit` fails when a `provisional` verdict has expired.
A record holds these lines:
  Baseline: <episode>          Change: <episode>
  Waste: <n> -> <n>            lower is better (startup share of input, percent)
  Goliath burn: <n> -> <n>     tokens per newly live ticket, lower is better, `inf` when none went live
  Breach: none | <what>        Verdict: kept | reverted | provisional      Expires: YYYY-MM-DD (provisional only)
The verdict must follow the Cooking rule in skills/suite/babysitter.md: a breach reverts; less burn keeps; equal
burn keeps only on less waste. Anything else kept is rotten food.
"""
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

METHOD = re.compile(r"^(skills/suite/[^/]+\.md|skills/[a-z]+/SKILL\.md|AGENTS\.md)$")
RECORDS = "rail/evals/cooking/"
NUM = r"(inf|[0-9]+(?:\.[0-9]+)?)"


def num(text):
    return float("inf") if text == "inf" else float(text)


def fields(text):
    found = {}
    for key in ("Baseline", "Change", "Breach", "Verdict", "Expires"):
        m = re.search(rf"^{key}:\s*(.+)$", text, re.M)
        if m:
            found[key] = m.group(1).strip()
    for key in ("Waste", "Goliath burn"):
        m = re.search(rf"^{key}:\s*{NUM}\s*->\s*{NUM}\s*$", text, re.M)
        if m:
            found[key] = (num(m.group(1)), num(m.group(2)))
    return found


def judge(text):
    """[problem] a cooking record carries; empty when it is valid and its verdict follows the rule."""
    f = fields(text)
    missing = [k for k in ("Baseline", "Change", "Waste", "Goliath burn", "Breach", "Verdict") if k not in f]
    if missing:
        return [f"record lacks {', '.join(missing)}"]
    if f["Verdict"] not in ("kept", "reverted", "provisional"):
        return [f"verdict `{f['Verdict']}` is not kept, reverted or provisional"]
    burn, waste = f["Goliath burn"], f["Waste"]
    better = f["Breach"].lower() == "none" and (burn[1] < burn[0] or (burn[1] == burn[0] and waste[1] < waste[0]))
    if f["Verdict"] == "kept" and not better:
        return ["rotten food: the change is kept without a better reward or with a breach; the verdict must be reverted"]
    if f["Verdict"] == "provisional" and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", f.get("Expires", "")):
        return ["a provisional verdict needs `Expires: YYYY-MM-DD`"]
    return []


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
        problems += [f"{record}: {p}" for p in judge((Path(root) / record).read_text())]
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
    elif argv[:1] == ["--staged"]:
        problems = check(git("diff", "--cached", "--name-only").split())
    elif argv[:1] == ["--range"] and len(argv) == 2:
        problems = check(git("diff", "--name-only", argv[1]).split())
    else:
        out("usage: cooking.py --staged | --range A..B | --audit")
        return 2
    for problem in problems:
        out(f"FAIL: cooking: {problem}")
    return int(bool(problems))


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
