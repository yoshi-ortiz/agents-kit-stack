"""draft_review: a `.draft.` file becomes real only after a blind performance review by a Specialist with no context.

    python3 draft_review.py brief <draft> --test "<cmd>"
    python3 draft_review.py promote <draft> --reviewer <id> --test "<cmd>" --verdict pass|fail

`brief` prints the file and the test command, nothing about the author. `promote` runs the test, needs a pass
verdict and a reviewer who is not the last committer of the file, then renames the file without `.draft` and logs the
review in .harness/evals/drafts.tsv. A failed review keeps the draft, so the slop gate keeps blocking "delivered".
Stdlib only.
"""
from __future__ import annotations

import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


def brief(root: Path, draft: str, *, test: str) -> str:
    return f"Blind review. Judge only this file and the test, not who wrote it.\n\nFile: {draft}\nTest: {test}\n\n{(Path(root) / draft).read_text(encoding='utf-8')}"


def promote(root: Path, draft: str, *, reviewer: str, test: str, verdict: str) -> int:
    root = Path(root)
    name = Path(draft).name
    if ".draft" not in name or not (root / draft).is_file():
        print(f"refused: {draft} is not a draft file")
        return 2
    author = subprocess.run(["git", "-C", str(root), "log", "-1", "--format=%an", "--", draft], capture_output=True, text=True).stdout.strip()
    if author and author == reviewer:
        print("refused: the author cannot review their own draft")
        return 1
    ran = subprocess.run(test, shell=True, cwd=root, capture_output=True, text=True)
    passed = verdict == "pass" and ran.returncode == 0
    log = root / ".harness" / "evals" / "drafts.tsv"
    log.parent.mkdir(parents=True, exist_ok=True)
    row = [datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), draft, reviewer, test, f"verdict={verdict}", f"test_exit={ran.returncode}", "promoted" if passed else "kept"]
    with log.open("a", encoding="utf-8") as fh:
        fh.write("\t".join(row) + "\n")
    if not passed:
        print(f"kept: {draft} (verdict {verdict}, test exit {ran.returncode})")
        return 1
    target = (root / draft).with_name(name.replace(".draft", "", 1))
    (root / draft).rename(target)
    print(f"promoted: {draft} -> {target.name}")
    return 0


def _opt(argv: list[str], flag: str) -> str:
    return argv[argv.index(flag) + 1] if flag in argv else ""


def main(argv: list[str]) -> int:
    if len(argv) >= 2 and argv[0] == "brief":
        print(brief(Path("."), argv[1], test=_opt(argv, "--test")))
        return 0
    if len(argv) >= 2 and argv[0] == "promote":
        return promote(Path("."), argv[1], reviewer=_opt(argv, "--reviewer"), test=_opt(argv, "--test"), verdict=_opt(argv, "--verdict"))
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
