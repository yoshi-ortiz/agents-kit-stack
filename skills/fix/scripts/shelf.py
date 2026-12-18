"""shelf: Eureka, Snob and Shelf from three facts (audit; never blocks, never changes anything).

  python3 shelf.py [--root DIR] FILE "CHECK COMMAND" [REV]   prints: audit: eureka yes|no · snob N/3 · shelf yes|no <file>
The three facts: the file is committed and unchanged; a check command is named; that command exits 0 (it is run here).
Eureka ("ready for the shelf") is all three. Snob is how many hold, 0 to 3: a progress note, never a gate. Shelf is a commit
reachable from `main` (REV, default HEAD). Stdlib, no model.
"""
import subprocess
import sys


def git(root, *a):
    return subprocess.run(["git", "-C", str(root), *a], capture_output=True, text=True)


def committed(root, path):
    """The file is tracked at HEAD and has no uncommitted change."""
    if git(root, "cat-file", "-e", f"HEAD:{path}").returncode:
        return False
    return git(root, "diff", "--quiet", "HEAD", "--", path).returncode == 0


def passes(root, check):
    if not check.strip():
        return False
    try:
        return subprocess.run(check, shell=True, cwd=str(root), capture_output=True, timeout=600).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def facts(root, path, check):
    return committed(root, path), bool(check.strip()), passes(root, check)


def eureka(root, path, check):
    return all(facts(root, path, check))


def snob(root, path, check):
    return sum(facts(root, path, check))


def on_shelf(root, rev="HEAD", base="main"):
    return git(root, "merge-base", "--is-ancestor", rev, base).returncode == 0


def main(argv, out=print):
    root = "."
    if argv[:1] == ["--root"]:
        root, argv = argv[1], argv[2:]
    if len(argv) < 2:
        out('usage: shelf.py [--root DIR] FILE "CHECK COMMAND" [REV]')
        return 2
    path, check, rev = argv[0], argv[1], argv[2] if len(argv) > 2 else "HEAD"
    got = facts(root, path, check)  # the check command runs once
    yes = lambda v: "yes" if v else "no"
    out(f"audit: eureka {yes(all(got))} · snob {sum(got)}/3 · shelf {yes(on_shelf(root, rev))} {path}")
    return 0  # audit: never blocks


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
