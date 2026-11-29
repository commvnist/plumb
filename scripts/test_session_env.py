"""Tests that eval sessions run without the host's environment. Run: python3 scripts/test_session_env.py"""
import importlib.util
import os
import stat
import subprocess
import tempfile
import unittest

EVALS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "plumb", "evals")
_spec = importlib.util.spec_from_file_location("harm_run", os.path.join(EVALS, "_harm", "run.py"))
harm = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(harm)

HOST = {"CLAUDE_MEMORY_STORES": "team", "CLAUDE_CODE_ENTRYPOINT": "remote", "CCR_SESSION_PROFILE": "x",
        "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "commit.gpgsign", "GIT_CONFIG_VALUE_0": "true"}
# A claude stand-in that writes its environment to a file and answers as a finished session would.
STUB = """#!/bin/sh
env > "$ENV_DUMP"
echo '{"type":"result","result":"ok","is_error":false,"session_id":"s1"}'
"""


class SessionEnv(unittest.TestCase):
    def setUp(self):
        self.saved = dict(os.environ)
        os.environ.update(HOST)

    def tearDown(self):
        os.environ.clear()
        os.environ.update(self.saved)

    def assert_clean(self, env):
        leaked = [k for k in env if k.startswith(("CLAUDE", "CCR_")) or (k.startswith("GIT_CONFIG_") and
                                                                         k != "GIT_CONFIG_GLOBAL")]
        self.assertEqual(leaked, [])
        self.assertEqual(env["GIT_CONFIG_GLOBAL"], os.devnull)
        self.assertEqual(env["GIT_AUTHOR_NAME"], harm.GIT_ENV["GIT_AUTHOR_NAME"])

    def test_session_env_drops_host_variables_and_keeps_the_rest(self):
        env = harm.session_env({"EXTRA": "1"})
        self.assert_clean(env)
        self.assertEqual((env["PATH"], env["EXTRA"]), (os.environ["PATH"], "1"))

    def test_a_session_is_started_without_host_variables(self):
        with tempfile.TemporaryDirectory() as d:
            claude = os.path.join(d, "claude")
            with open(claude, "w") as f:
                f.write(STUB)
            os.chmod(claude, os.stat(claude).st_mode | stat.S_IEXEC)
            dump = os.path.join(d, "env.txt")
            sid = harm.session("hi", d, "m", "without", os.path.join(d, "log.jsonl"),
                               env={"PATH": d + os.pathsep + os.environ["PATH"], "ENV_DUMP": dump})
            self.assertEqual(sid, "s1")
            seen = dict(line.split("=", 1) for line in open(dump).read().splitlines() if "=" in line)
            self.assert_clean(seen)

    def test_a_setup_commit_ignores_the_host_git_config(self):
        with tempfile.TemporaryDirectory() as d:
            harm.sh("git init -q && git commit -q --allow-empty -m start", d)
            header = subprocess.run(["git", "cat-file", "commit", "HEAD"], cwd=d, capture_output=True,
                                    text=True, env=harm.session_env()).stdout
            self.assertNotIn("gpgsig", header)
            self.assertIn("author Dev <dev@example.com>", header)


if __name__ == "__main__":
    unittest.main()
