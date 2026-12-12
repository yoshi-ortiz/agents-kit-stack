"""peerqa: a code change counts only after someone other than its author ran the check that decides it.

  python3 peerqa.py record REPO SHA AUTHOR REVIEWER RESULT "COMMAND"   RESULT is pass or fail; kept as a git note (ref `qa`)
  python3 peerqa.py check REPO BASE                                    code commits after BASE with no passing peer review (exit 1 when any)
A note never rewrites history. The names are what the reviewer declares: this lists missing reviews, it cannot prove who ran what. Stdlib.
"""
import subprocess
import sys

CODE = (".py", ".ts", ".tsx", ".js", ".mjs", ".sh", ".toml")


def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=True).stdout


def record(repo, sha, author, by, ran, result):
    if author.strip().lower() == by.strip().lower():
        raise ValueError("the author cannot review their own change")
    if not ran.strip() or result not in ("pass", "fail"):
        raise ValueError("name the command that was run, and its result: pass or fail")
    git(repo, "notes", "--ref=qa", "add", "-f", "-m", f"author: {author}\nby: {by}\nran: {ran}\nresult: {result}", sha)


def passed(repo, sha):
    try:
        return "result: pass" in git(repo, "notes", "--ref=qa", "show", sha).splitlines()
    except subprocess.CalledProcessError:
        return False


def unreviewed(repo, base):
    """[(sha, subject)] of commits in BASE..HEAD that touch code and carry no passing review."""
    out = []
    for line in git(repo, "log", "--no-merges", "--format=%H %s", f"{base}..HEAD").splitlines():
        sha, _, subject = line.partition(" ")
        files = git(repo, "show", "--name-only", "--format=", sha).split("\n")
        if any(f.endswith(CODE) for f in files) and not passed(repo, sha):
            out.append((sha, subject))
    return out


def main(argv):
    if argv[:1] == ["record"] and len(argv) == 7:
        repo, sha, author, by, result, ran = argv[1:]
        record(repo, sha, author, by, ran, result)
        return 0
    if argv[:1] == ["check"] and len(argv) == 3:
        found = unreviewed(argv[1], argv[2])
        for sha, subject in found:
            print(f"unreviewed: {sha[:7]} {subject}")
        print(f"{len(found)} code commit(s) with no passing peer review")
        return 1 if found else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
