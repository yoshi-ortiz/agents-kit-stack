"""behavior: the behavior model's gates that a machine can decide, in one Stop verdict.

  python3 behavior.py audit REPO [FILE.jsonl...]   what each gate would refuse now (forged approvals) and in saved turns (empty promises)
Three refusals, each from a mistake that happened on 2026-12-10, each with a test:
  forged approval  code or a data file this branch adds writes the owner's approval for him
  empty promise    a reply says done or fixed after a change in the turn, with nothing run after it
  ghost evidence   a reply cites a file that does not exist (evidencegate)
The approval gate reads key names: free wording ("grant": "owner said yes") still passes it, and the peer review is the guard. It cannot judge whether a result is good; the peer review and the owner do. Run by grantgate's Stop hook in a campus. Stdlib, no model.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import evidencegate  # noqa: E402
import preachgate  # noqa: E402

# the key that names his approval, in any quoting or bracket form, being given any value; a comparison, a read or a type hint is not a write
APPROVAL = re.compile(r"""\b(?:owner_?(?:accepted|approved|ok)|(?:approved|accepted)_?by(?:_?owner)?)["']?\]?\s*(?::(?!\s*(?:bool|str|None)\b)|=(?!=))|setattr\([^,]+,\s*["'](?:owner_?(?:accepted|approved|ok)|(?:approved|accepted)_?by)""", re.I)
DATA = (".py", ".ts", ".js", ".json", ".toml", ".sh")


def _git(root, *args):
    got = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
    return got.stdout if got.returncode == 0 else ""


def _added(root):
    """{path: added lines} for what this checkout holds that its base does not: branch commits, edits and new files."""
    base = _git(root, "merge-base", "HEAD", "main").strip() or "HEAD"
    out, path = {}, None
    for line in _git(root, "diff", "-U0", base, "--").splitlines():
        if line.startswith("+++ "):
            path = line[6:] if line.startswith("+++ b/") else None
        elif path and line.startswith("+"):
            out.setdefault(path, []).append(line[1:])
    for path in _git(root, "ls-files", "--others", "--exclude-standard").splitlines():
        if path.endswith(DATA):
            out[path] = (Path(root) / path).read_text(errors="ignore").splitlines()
    return out


def forged_approvals(root):
    return sorted(p for p, lines in _added(root).items()
                  if p.endswith(DATA) and not re.search(r"(^|/)(test_|tests/)|_test\.", p) and any(APPROVAL.search(x) for x in lines))


def empty_promise(transcript):
    """The claim, when the turn changed something and nothing ran afterwards."""
    try:
        turn = preachgate.turns(transcript)[-1]
    except (OSError, IndexError):
        return ""
    names = [n for n, _ in turn["tools"]]
    changed = max((i for i, n in enumerate(names) if n in ("Edit", "Write", "NotebookEdit")), default=None)
    if changed is None or any(n == "Bash" or "browser" in n.lower() for n in names[changed + 1:]):
        return ""
    for sentence in re.split(r"(?<=[.!?])\s+|\n+", preachgate.SKIP.sub(" ", turn["text"])):
        if preachgate.DONE_WORDS.search(sentence) and not preachgate.NOT_A_CLAIM.search(sentence.strip()):
            return sentence.strip()
    return ""


def verdict(event):
    """The first refusal, or ''. Once per stop: a hook that already blocked lets the reply through."""
    if event.get("stop_hook_active"):
        return ""
    root = event.get("cwd") or "."
    forged = forged_approvals(root)
    if forged:
        return ("This branch writes the owner approval for him in " + ", ".join(forged[:3]) +
                ". Remove it: an approval is his own words, in a file only he writes. Show him projected against result and ask once.")
    claim = empty_promise(event.get("transcript_path", ""))
    if claim:
        return f'Empty promise: "{claim[:120]}" follows a change with nothing run after it. Run the check that decides it, or say it is untested.'
    return evidencegate.verdict(event)


def main(argv):
    if argv[:1] == ["audit"] and len(argv) > 1:
        print("forged approvals:", forged_approvals(argv[1]) or "none")
        for f in argv[2:]:
            turns = preachgate.turns(f)
            print(f"{Path(f).stem[:8]}: {len(turns)} turns")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
