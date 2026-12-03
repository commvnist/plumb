"""Tests for scripts/clean_release.py. Run: python3 scripts/test_clean_release.py"""

import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from clean_release import problems, redact  # noqa: E402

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

    def test_a_location_the_redaction_makes_point_at_a_stand_in_fails(self):
        self.assertEqual(problems("add owner1/plumb\n", "add " + "maintainer" + "/plumb\n", "owner1"),
                         ["the redaction made a location point at a 'maintainer' account"])
        # A line that already named one is the repository's own text (a record quoting this check).
        self.assertEqual(problems("quoted: maintainer" + "/plumb\n", "quoted: maintainer" + "/plumb\n", "owner1"), [])

    def test_the_repository_itself_passes_the_release_run(self):
        # The release job runs this on every tracked file with the owner's handle; v2.0.0's job failed on
        # the release tooling's own text.
        root = os.path.dirname(HERE)
        files = subprocess.run(["git", "-C", root, "ls-files", "-z"], capture_output=True, check=True).stdout
        with tempfile.TemporaryDirectory() as out:
            for name in filter(None, files.decode().split("\0")):
                target = os.path.join(out, name)
                os.makedirs(os.path.dirname(target), exist_ok=True)
                with open(os.path.join(root, name), "rb") as src, open(target, "wb") as dst:
                    dst.write(src.read())
            done = subprocess.run([sys.executable, os.path.join(HERE, "clean_release.py"), out, "commvnist"],
                                  capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, done.stderr)

if __name__ == "__main__":
    unittest.main()
