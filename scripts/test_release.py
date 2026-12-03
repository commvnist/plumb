"""Tests for scripts/release.py. Run: python3 scripts/test_release.py"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
from release import bump_for, changelog_for, next_version, pr_problems  # noqa: E402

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
        breaking = CHANGELOG.replace("- A thing.", "- Breaking: a thing.")
        self.assertEqual(pr_problems("feat!: drop it", [], self.SKILL, breaking), [])
        self.assertTrue(pr_problems("feat: add it", [], self.SKILL, breaking))
        self.assertTrue(pr_problems("feat!: drop it", [], self.SKILL, CHANGELOG))
        self.assertEqual(pr_problems("feat!: drop it", ["release:minor"], self.SKILL, CHANGELOG), [])


if __name__ == "__main__":
    unittest.main()
