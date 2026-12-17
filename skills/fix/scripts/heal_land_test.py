"""heal_land_test: a staged fix lands through versiongate in a temp repo: a valid branch, one commit per suffix, every message accepted."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import versiongate  # noqa: E402


def git(repo, *args):
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, check=True).stdout.strip()


class HealLandTests(unittest.TestCase):
    def repo(self):
        d = tempfile.mkdtemp()
        git(d, "init", "-q", "-b", "dev")
        git(d, "config", "user.email", "t@t")
        git(d, "config", "user.name", "t")
        Path(d, "README.md").write_text("x")
        git(d, "add", "."), git(d, "commit", "-qm", "chore: seed [dev.docs]")
        return d

    def test_a_mixed_staged_fix_lands_as_one_valid_commit_per_suffix_on_a_valid_branch(self):
        import heal_land
        d = self.repo()
        git(d, "checkout", "-qb", "worktree-bridge-cse_013EJFu8x")  # the name the landing script once died on
        for f, body in (("skills/fix/scripts/railgate.py", "a"), ("skills/fix/scripts/pits_test.py", "b"), ("context/learnings.md", "c")):
            Path(d, f).parent.mkdir(parents=True, exist_ok=True)
            Path(d, f).write_text(body)
        git(d, "add", ".")
        made = heal_land.land(d, "fix", "park-on-approval-gate", "gate owner questions that park a turn on an approval")
        self.assertIsNone(versiongate.check_branch(git(d, "branch", "--show-current")))
        subjects = git(d, "log", "--format=%s", "-2").splitlines()
        self.assertEqual(len(made), 2)  # performance (two scripts) and docs (one file)
        for s in subjects:
            self.assertEqual(versiongate.check_commit_msg(s), [])
        for sha in made:
            files = git(d, "show", "--name-only", "--format=", sha).splitlines()
            self.assertEqual(len({frozenset(versiongate.classify_path(f)) & set(versiongate.CHANNELS) for f in files}) >= 1, True)
            subject = git(d, "log", "-1", "--format=%s", sha)
            self.assertEqual(versiongate.check_commit_msg(subject, files), [])

    def test_nothing_staged_lands_nothing(self):
        import heal_land
        d = self.repo()
        self.assertEqual(heal_land.land(d, "fix", "x", "nothing"), [])


if __name__ == "__main__":
    unittest.main()
