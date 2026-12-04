"""Tests for scripts/release.py. Run: python3 scripts/test_release.py"""

import io
import json
import os
import re
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(__file__))
import release  # noqa: E402
from release import bump_for, changelog_for, changelog_problems, next_version, pr_problems  # noqa: E402

CHANGELOG = """# Changelog

Intro.

## Unreleased

### Added
- A thing.

## 0.6.0

Old.
"""


class Bump(unittest.TestCase):
    def test_bump_from_commit_and_labels(self):
        cases = [
            # (subject, body, labels, bump)
            ("feat: add a thing", "", [], "minor"),
            ("feat(build): add a thing", "", [], "minor"),
            ("fix: stop a crash", "", [], "patch"),
            ("perf: load less text", "", [], "patch"),
            ("feat!: drop the old hook", "", [], "major"),
            ("fix(hooks)!: rename the hook", "", [], "major"),
            ("feat: new report", "Body.\n\nBREAKING CHANGE: the report line moved", [], "major"),
            ("docs: reword the README", "", [], None),
            ("ci: cache pip", "", [], None),
            ("chore(release): 0.6.0", "", [], None),
            ("Merge pull request #8 from x/y", "", [], None),
            ("[SHOP-42] feat(pricing): add tax", "", [], "minor"),
            ("[SHOP-42] fix!: drop the old hook", "", [], "major"),
            ("[DAWN-123] fix(parser): handle empty input (#80)", "", [], "patch"),
            ("[WIP] feat: half done", "", [], None),
            ("fix: small", "", ["release:minor"], "minor"),
            ("feat!: big", "", ["release:patch"], "patch"),
            ("docs: notes", "", ["release:major", "docs"], "major"),
            ("feat: internal only", "", ["release:none"], None),
        ]
        for subject, body, labels, bump in cases:
            with self.subTest(subject=subject, labels=labels):
                self.assertEqual(bump_for(subject, body, labels), bump)

    def test_shipped_text_releases_at_least_a_patch(self):
        cases = [
            # (subject, labels, files, bump)
            ("refactor: trim the test skill", [], ["plumb/skills/plumb-test/SKILL.md"], "patch"),
            ("docs: reword a hook note", [], ["plumb/hooks/user-prompt.md"], "patch"),
            ("chore: tidy an agent", [], ["plumb/agents/plumb-scout.md"], "patch"),
            ("docs: reword the README", [], ["README.md"], None),
            ("docs: reword the plugin README", [], ["plumb/README.md"], "patch"),
            ("chore: bump the manifest", [], ["plumb/.claude-plugin/plugin.json"], "patch"),
            ("docs: changelog wording", [], ["plumb/CHANGELOG.md"], None),
            ("test(evals): add a case", [], ["plumb/evals/bf-x/case.yaml"], None),
            ("refactor: trim the test skill", ["release:none"], ["plumb/skills/plumb-test/SKILL.md"], None),
            ("feat: add a skill", [], ["plumb/skills/plumb-x/SKILL.md"], "minor"),
        ]
        for subject, labels, files, bump in cases:
            with self.subTest(subject=subject, labels=labels):
                self.assertEqual(bump_for(subject, "", labels, files), bump)

    def test_next_version(self):
        self.assertEqual(next_version("0.6.0", "patch"), "0.6.1")
        self.assertEqual(next_version("0.6.3", "minor"), "0.7.0")
        self.assertEqual(next_version("0.6.3", "major"), "1.0.0")


class Changelog(unittest.TestCase):
    def test_unreleased_section_becomes_the_version(self):
        text, notes = changelog_for(CHANGELOG, "0.7.0", "2026-12-01")
        self.assertIn("## 0.7.0 - 2026-12-01\n\n### Added\n- A thing.\n\n## 0.6.0", text)
        self.assertNotIn("Unreleased", text)
        self.assertEqual(notes, "### Added\n- A thing.\n")

    def test_existing_version_section_is_released_as_written(self):
        text, notes = changelog_for(CHANGELOG, "0.6.0")
        self.assertEqual(text, CHANGELOG)
        self.assertEqual(notes, "Old.\n")

    def test_a_dated_version_section_is_found(self):
        dated = CHANGELOG.replace("## 0.6.0\n", "## 0.6.0 - 2026-11-01\n")
        text, notes = changelog_for(dated, "0.6.0")
        self.assertEqual(text, dated)
        self.assertEqual(notes, "Old.\n")

    def test_a_release_without_an_entry_is_refused(self):
        empty = CHANGELOG.replace("### Added\n- A thing.\n", "")
        missing = CHANGELOG.replace("## Unreleased\n\n### Added\n- A thing.\n\n", "")
        for text in (empty, missing):
            with self.subTest(text=text), self.assertRaises(ValueError):
                changelog_for(text, "0.6.1", "2026-12-01")


class PullRequest(unittest.TestCase):
    SKILL = ["plumb/skills/plumb-test/SKILL.md"]

    def test_a_releasing_change_needs_an_entry(self):
        empty = CHANGELOG.replace("### Added\n- A thing.\n", "")
        self.assertTrue(pr_problems("refactor(plumb): trim", [], self.SKILL, empty))
        self.assertTrue(pr_problems("docs: x", ["release:patch"], ["README.md"], empty))
        self.assertEqual(pr_problems("docs: reword the README", [], ["README.md"], empty), [])
        self.assertEqual(pr_problems("refactor(plumb): trim", [], self.SKILL, CHANGELOG), [])

    def test_release_none_cannot_hold_back_installed_text(self):
        self.assertTrue(pr_problems("refactor(plumb): trim", ["release:none"], self.SKILL, CHANGELOG))
        self.assertEqual(pr_problems("test(evals): add a case", ["release:none"], ["plumb/evals/x.yaml"], CHANGELOG), [])

    def test_the_bump_and_breaking_entries_agree(self):
        breaking = CHANGELOG.replace("- A thing.\n", "- Breaking: a thing.\n\n### Upgrade steps\n1. Do it.\n")
        self.assertEqual(pr_problems("feat!: drop it", [], self.SKILL, breaking), [])
        self.assertTrue(pr_problems("feat: add it", [], self.SKILL, breaking))
        self.assertTrue(pr_problems("feat!: drop it", [], self.SKILL, CHANGELOG))
        self.assertEqual(pr_problems("feat!: drop it", ["release:minor"], self.SKILL, CHANGELOG), [])

    def test_a_branch_footer_that_makes_the_change_major_must_show_in_the_title(self):
        # The release job reads the squash commit: its subject (the title) and labels, and a body that may not
        # carry the branch's footers. A footer only the branch carries would release a different bump than CI saw.
        footer = "Body.\n\nBREAKING CHANGE: callers must z\n"
        breaking = CHANGELOG.replace("- A thing.\n", "- Breaking: a thing.\n\n### Upgrade steps\n1. Do it.\n")
        self.assertTrue(pr_problems("feat(plumb): add y", [], self.SKILL, CHANGELOG, footer))
        self.assertTrue(pr_problems("feat(plumb): add y", [], self.SKILL, breaking, footer))
        self.assertEqual(pr_problems("feat(plumb)!: add y", [], self.SKILL, breaking, footer), [])
        self.assertEqual(pr_problems("feat(plumb): add y", ["release:major"], self.SKILL, breaking, footer), [])
        self.assertEqual(pr_problems("feat(plumb): add y", [], self.SKILL, CHANGELOG, "Body.\n"), [])

    def test_a_major_section_opens_with_its_breaking_entries_and_holds_upgrade_steps(self):
        first = "## Unreleased\n\n### Changed\n- Breaking: b.\n- c.\n\n### Upgrade steps\n1. Do it.\n\n## 0.6.0\n"
        late = "## Unreleased\n\n### Added\n- a.\n\n### Changed\n- Breaking: b.\n\n### Upgrade steps\n1. Do.\n\n## 0.6.0\n"
        no_steps = "## Unreleased\n\n### Changed\n- Breaking: b.\n- c.\n\n## 0.6.0\n\n### Upgrade steps\n1. Old.\n"
        self.assertEqual(changelog_problems("major", first), [])
        self.assertTrue(changelog_problems("major", late))
        self.assertTrue(changelog_problems("major", no_steps))

    def test_the_unreleased_section_meets_the_rules_of_the_release_it_will_cut(self):
        # Every check the release job applies to this repository's own next release, so a pull request that
        # leaves the section short fails here, before the release job would.
        with open(release.CHANGELOG) as f:
            text = f.read()
        bump = "major" if any(e.startswith("- Breaking:") for e in release.entries(text)) else "minor"
        self.assertEqual(changelog_problems(bump, text), [])


class ReleaseJob(unittest.TestCase):
    def release(self, changelog, subject):
        """main() on a scratch manifest and changelog, with git, the host and the Codex build stood in for."""
        with tempfile.TemporaryDirectory() as d:
            manifest, log, notes = (os.path.join(d, n) for n in ("plugin.json", "CHANGELOG.md", "notes.md"))
            with open(manifest, "w") as f:
                json.dump({"version": "0.6.0"}, f)
            with open(log, "w") as f:
                f.write(changelog)
            answers = {"describe": "v0.6.0\n", "log": f"abc\0{subject}\0\x1e", "show": "plumb/skills/x/SKILL.md\n",
                       "tag": "v0.6.0\n"}
            with mock.patch.object(release, "MANIFEST", manifest), mock.patch.object(release, "CHANGELOG", log), \
                    mock.patch.object(release, "git", lambda *a: answers[a[0]]), \
                    mock.patch.object(release, "pr_labels", lambda sha: []), \
                    mock.patch.object(release.subprocess, "run"), \
                    mock.patch.dict(os.environ, {"GITHUB_REPOSITORY": "o/plumb"}), \
                    mock.patch("sys.stdout", new_callable=io.StringIO) as out:
                try:
                    release.main(notes)
                except SystemExit as e:
                    return None, str(e)
                with open(log) as f, open(notes) as g:
                    return out.getvalue().strip(), f.read() + "\n---\n" + g.read()

    def test_a_major_release_is_refused_when_its_section_fails_the_pull_requests_checks(self):
        version, said = self.release(CHANGELOG, "feat(plumb)!: drop it")
        self.assertIsNone(version)
        self.assertIn("disagree", said)

    def test_a_release_heads_its_section_and_notes_with_the_diff_since_the_last_tag(self):
        version, written = self.release(CHANGELOG, "feat(plumb): add it")
        self.assertEqual(version, "0.7.0")
        link = "[Changes since v0.6.0](https://github.com/o/plumb/compare/v0.6.0...v0.7.0)"
        log, notes = written.split("\n---\n")
        self.assertRegex(log, r"## 0\.7\.0 - \d{4}-\d{2}-\d{2}\n\n" + re.escape(link) + r"\n\n### Added\n- A thing\.\n")
        self.assertTrue(notes.startswith(link + "\n\n### Added"))


if __name__ == "__main__":
    unittest.main()
