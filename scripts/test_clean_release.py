"""Tests for scripts/clean_release.py. Run: python3 scripts/test_clean_release.py"""

import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from clean_release import redact  # noqa: E402

README = """Install: /plugin marketplace add Owner1/plumb
Check: gh attestation verify plumb.zip --repo owner1/plumb
Source: https://github.com/owner1/plumb/blob/main/README.md
Asked for by owner1 on 2026-12-01.
"""


class Redact(unittest.TestCase):
    def test_locations_point_at_no_account(self):
        out = redact(README, "owner1")
        self.assertIn("/plugin marketplace add <owner>/plumb", out)
        self.assertIn("--repo <owner>/plumb", out)
        self.assertIn("https://github.com/<owner>/plumb/", out)
        self.assertIn("Asked for by maintainer on", out)
        self.assertNotIn("maintainer/", out)
        self.assertNotIn("owner1", out.lower())

    def test_run_on_a_tree_passes_and_rewrites(self):
        with tempfile.TemporaryDirectory() as root:
            path = os.path.join(root, "README.md")
            with open(path, "w") as f:
                f.write(README)
            done = subprocess.run([sys.executable, os.path.join(HERE, "clean_release.py"), root, "owner1"],
                                  capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, done.stderr)
            with open(path) as f:
                self.assertIn("add <owner>/plumb", f.read())

    def test_a_maintainer_location_fails_the_run(self):
        with tempfile.TemporaryDirectory() as root:
            with open(os.path.join(root, "x.md"), "w") as f:
                f.write("/plugin marketplace add maintainer/plumb\n")
            done = subprocess.run([sys.executable, os.path.join(HERE, "clean_release.py"), root, "owner1"],
                                  capture_output=True, text=True)
            self.assertEqual(done.returncode, 1)
            self.assertIn("maintainer", done.stderr)


if __name__ == "__main__":
    unittest.main()
