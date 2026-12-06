"""Tests for plumb/skills/plumb-build/review-state.sh. Run: python3 scripts/test_review_state.py"""

import os
import re
import subprocess
import tempfile
import unittest

import hooktest

hooktest.isolate()

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "plumb", "skills", "plumb-build",
                      "review-state.sh")
ENV = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.com", GIT_COMMITTER_NAME="t",
           GIT_COMMITTER_EMAIL="t@example.com")


def git(repo, *args):
    return subprocess.run(["git", *args], cwd=repo, env=ENV, capture_output=True, text=True, check=True).stdout


def fields(out):
    return dict(line.split(": ", 1) for line in out.strip().splitlines())


def patch_on(judge):
    # "patch <file> on <commit>": the file's path may hold a space, as TMPDIR may.
    return re.fullmatch(r"patch (.+) on ([0-9a-f]+)", judge).groups()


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

    def write_shared_file(self):
        # A file holding both the operator's edit (line 1) and the change's (line 9), and a patch of the change's
        # hunk alone, as review.md asks the author to write.
        lines = [f"line {n}\n" for n in range(1, 10)]
        with open(os.path.join(self.repo, "shared.py"), "w") as f:
            f.writelines(lines)
        git(self.repo, "add", "shared.py")
        git(self.repo, "commit", "-qm", "shared", "--", "shared.py")
        with open(os.path.join(self.repo, "shared.py"), "w") as f:
            f.writelines(["line 1 operator's edit\n", *lines[1:8], "line 9 the change\n"])
        hunk = os.path.join(self.tmp.name + "-hunks.patch")
        self.addCleanup(lambda: os.path.exists(hunk) and os.remove(hunk))
        with open(hunk, "w") as f:
            f.write("--- a/shared.py\n+++ b/shared.py\n@@ -7,3 +7,3 @@\n line 7\n line 8\n-line 9\n+line 9 the change\n")
        return hunk

    def test_hunks_add_only_the_changes_lines_of_a_file_the_operator_also_edited(self):
        hunk = self.write_shared_file()
        before = open(os.path.join(self.repo, "shared.py")).read()
        commit = fields(self.run_script("--hunks", hunk, "change.py"))["Judge"]
        shared = git(self.repo, "show", f"{commit}:shared.py")
        self.assertIn("line 9 the change", shared)
        self.assertNotIn("operator's edit", shared)
        self.assertEqual(git(self.repo, "show", f"{commit}:change.py"), "change.py v2\n")
        self.assertEqual(open(os.path.join(self.repo, "shared.py")).read(), before)

    def test_hunks_apply_from_a_subfolder_too(self):
        # r6 PE 1: git apply skips every path outside the folder it runs in, so from sub/ the judged commit was
        # HEAD's tree, with no error. The patch is named by its full path, and relative to sub/.
        hunk = self.write_shared_file()
        sub = os.path.join(self.repo, "sub")
        os.makedirs(sub)
        for name in (hunk, os.path.relpath(hunk, sub)):
            with self.subTest(patch=name):
                out = subprocess.run(["sh", SCRIPT, "--hunks", name], cwd=sub, env=ENV, capture_output=True,
                                     text=True, check=True).stdout
                self.assertIn("line 9 the change", git(self.repo, "show", f"{fields(out)['Judge']}:shared.py"))

    def test_refuses_hunks_that_dont_apply_to_head(self):
        hunk = self.write_shared_file()
        with open(hunk, "w") as f:
            f.write("--- a/shared.py\n+++ b/shared.py\n@@ -1,1 +1,1 @@\n-no such line\n+x\n")
        run = subprocess.run(["sh", SCRIPT, "--hunks", hunk], cwd=self.repo, env=ENV, capture_output=True, text=True)
        self.assertEqual(run.returncode, 1)
        self.assertIn("does not apply to HEAD", run.stderr)
        self.assertNotIn("Judge", run.stdout)

    def sandboxed(self, run):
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
            return run(sandbox)
        finally:
            for d in dirs:
                os.chmod(d, 0o755)

    def test_gives_the_changes_patch_on_head_where_git_cant_write(self):
        hunk = self.write_shared_file()
        judge = self.sandboxed(lambda env: fields(self.run_script("--hunks", hunk, "change.py", "new.py", env=env))["Judge"])
        patch, base = patch_on(judge)
        self.assertEqual(base, git(self.repo, "rev-parse", "HEAD").strip())
        with open(patch) as f:
            text = f.read()
        self.assertIn("+change.py v2", text)
        self.assertIn("+new.py v1", text)
        self.assertIn("+line 9 the change", text)
        self.assertNotIn("operator's edit", text)


    def test_patch_puts_a_new_file_where_it_is_when_run_from_a_subfolder(self):
        # r5 P1: git diff --no-index names a path as given, so from sub/ a new file landed at the top level once
        # the reviewer applied the patch to HEAD's tree.
        os.makedirs(os.path.join(self.repo, "sub"))
        with open(os.path.join(self.repo, "sub", "new.txt"), "w") as f:
            f.write("sub/new.txt v1\n")
        sub = os.path.join(self.repo, "sub")

        def run(env):
            return subprocess.run(["sh", SCRIPT, "new.txt", "../change.py"], cwd=sub, env=env, capture_output=True,
                                  text=True, check=True).stdout
        patch, base = patch_on(fields(self.sandboxed(run))["Judge"])
        with tempfile.TemporaryDirectory() as tree:
            archive = subprocess.run(["git", "archive", base], cwd=self.repo, capture_output=True, check=True).stdout
            subprocess.run(["tar", "-x", "-C", tree], input=archive, check=True)
            subprocess.run(["git", "apply", patch], cwd=tree, check=True, capture_output=True)
            self.assertFalse(os.path.exists(os.path.join(tree, "new.txt")))
            with open(os.path.join(tree, "sub", "new.txt")) as f:
                self.assertEqual(f.read(), "sub/new.txt v1\n")
            with open(os.path.join(tree, "change.py")) as f:
                self.assertEqual(f.read(), "change.py v2\n")

if __name__ == "__main__":
    unittest.main()
