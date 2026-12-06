"""Tests for plumb/evals/_fast/run.py's static tier: it runs what CI runs. Run: python3 scripts/test_static_run.py"""
import contextlib
import importlib.util
import io
import os
import re
import unittest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
_spec = importlib.util.spec_from_file_location("fast_run", os.path.join(ROOT, "plumb", "evals", "_fast", "run.py"))
fast_run = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(fast_run)


class PullRequestCheck(unittest.TestCase):
    def setUp(self):
        self.calls = []
        self.sh, fast_run.sh = fast_run.sh, lambda cmd, **kw: self.calls.append((cmd, kw.get("env") or {})) or \
            type("Done", (), {"returncode": 1, "stdout": "a breaking change needs a feat!: title", "stderr": ""})()

    def tearDown(self):
        fast_run.sh = self.sh

    def test_runs_the_changelog_job_ci_runs_on_a_pull_request_given_its_title(self):
        # r9 operator M2: --static-only said it ran every check CI runs, and left this job out.
        with open(os.path.join(ROOT, ".github", "workflows", "check-refs.yml")) as f:
            job = re.search(r"TITLE: .*?run: (.*)", f.read(), re.S).group(1).strip()
        self.assertEqual(job, 'python3 scripts/release.py --check-pr "$BASE"')
        failed = fast_run.pr_check("fix(plumb): x", "release", "origin/main")
        cmd, env = self.calls[0]
        self.assertEqual(cmd, ["python3", "scripts/release.py", "--check-pr", "origin/main"])
        self.assertEqual((env.get("TITLE"), env.get("LABELS")), ("fix(plumb): x", "release"))
        self.assertEqual(failed, "python3 scripts/release.py --check-pr origin/main")

    def test_says_it_did_not_run_without_a_title(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertIsNone(fast_run.pr_check(None, "", "origin/main"))
        self.assertEqual(self.calls, [])
        self.assertIn("not run: python3 scripts/release.py --check-pr origin/main", out.getvalue())
        self.assertIn("--pr-title", out.getvalue())


if __name__ == "__main__":
    unittest.main()
