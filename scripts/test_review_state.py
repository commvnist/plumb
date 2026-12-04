"""Tests for plumb/skills/plumb-build/review-state.sh. Run: python3 scripts/test_review_state.py"""

import os
import subprocess
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "plumb", "skills", "plumb-build",
                      "review-state.sh")
ENV = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.com", GIT_COMMITTER_NAME="t",
           GIT_COMMITTER_EMAIL="t@example.com")


def git(repo, *args):
    return subprocess.run(["git", *args], cwd=repo, env=ENV, capture_output=True, text=True, check=True).stdout


def fields(out):
    return dict(line.split(": ", 1) for line in out.strip().splitlines())


class ReviewState(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = self.tmp.name
        git(self.repo, "init", "-q")
        for name in ("change.py", "staged.py", "gone.py"):
            with open(os.path.join(self.repo, name), "w") as f:
                f.write(f"{name} v1\n")
        git(self.repo, "add", ".")
        git(self.repo, "commit", "-qm", "base")
        # The change: one file edited, one added, one removed. The operator's own work: another file, staged.
        with open(os.path.join(self.repo, "change.py"), "w") as f:
            f.write("change.py v2\n")
        with open(os.path.join(self.repo, "new.py"), "w") as f:
            f.write("new.py v1\n")
        os.remove(os.path.join(self.repo, "gone.py"))
        with open(os.path.join(self.repo, "staged.py"), "w") as f:
            f.write("staged.py operator's edit\n")
        git(self.repo, "add", "staged.py")

    def tearDown(self):
        self.tmp.cleanup()

    def run_script(self, *paths, env=ENV):
        return subprocess.run(["sh", SCRIPT, *paths], cwd=self.repo, env=env, capture_output=True, text=True,
                              check=True).stdout

    def test_judges_a_commit_of_head_plus_the_changes_paths_alone_and_moves_nothing(self):
        head, index = git(self.repo, "rev-parse", "HEAD"), git(self.repo, "diff", "--cached", "--name-status")
        out = fields(self.run_script("change.py", "new.py", "gone.py"))
        commit = out["Judge"]
        self.assertEqual(git(self.repo, "rev-parse", f"{commit}^").strip(), head.strip())
        self.assertEqual(git(self.repo, "show", f"{commit}:change.py"), "change.py v2\n")
        self.assertEqual(git(self.repo, "show", f"{commit}:new.py"), "new.py v1\n")
        self.assertEqual(git(self.repo, "show", f"{commit}:staged.py"), "staged.py v1\n")
        self.assertNotIn("gone.py", git(self.repo, "ls-tree", "--name-only", commit))
        # No branch, index or file moved: the operator's staged edit is still staged, and only it.
        self.assertEqual(git(self.repo, "rev-parse", "HEAD"), head)
        self.assertEqual(git(self.repo, "diff", "--cached", "--name-status"), index)
        claims = out["Drafted lines"]
        # The agent creates the claims file by its own write: a host's write tool refuses to overwrite a file it
        # hasn't read (6 of 22 sessions at fadb8a1), so the script names a path in a directory it made.
        self.assertFalse(os.path.exists(claims))
        self.assertTrue(os.path.isdir(os.path.dirname(claims)))
        self.assertFalse(os.path.realpath(claims).startswith(os.path.realpath(self.repo)))

    def test_judges_head_when_given_no_paths(self):
        self.assertEqual(fields(self.run_script())["Judge"], git(self.repo, "rev-parse", "HEAD").strip())

    def test_gives_the_changes_patch_on_head_where_git_cant_write(self):
        # Objects are read from the repository and written nowhere, as in a sandbox that keeps .git read-only:
        # a read-only object store, or, for root, which ignores that, one in a directory no one can write.
        objects = os.path.join(self.repo, ".git", "objects")
        if os.geteuid() != 0:
            sandbox, dirs = ENV, [d for d, _, _ in os.walk(objects)]
            for d in dirs:
                os.chmod(d, 0o555)
        elif os.path.isdir("/proc/self/fdinfo"):
            sandbox, dirs = dict(ENV, GIT_OBJECT_DIRECTORY="/proc/self/fdinfo",
                                 GIT_ALTERNATE_OBJECT_DIRECTORIES=objects), []
        else:
            self.skipTest("root, with no directory it can't write")
        try:
            judge = fields(self.run_script("change.py", "new.py", env=sandbox))["Judge"]
        finally:
            for d in dirs:
                os.chmod(d, 0o755)
        _, patch, _, base = judge.split(" ")
        self.assertEqual(base, git(self.repo, "rev-parse", "HEAD").strip())
        with open(patch) as f:
            text = f.read()
        self.assertIn("+change.py v2", text)
        self.assertIn("+new.py v1", text)
        self.assertNotIn("operator's edit", text)


if __name__ == "__main__":
    unittest.main()
