"""Tests for the relative-link check in scripts/check_refs.py."""
import importlib.util
import os
import subprocess
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("check_refs", os.path.join(HERE, "check_refs.py"))
check_refs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_refs)


def repo(files):
    root = tempfile.mkdtemp()
    for path, body in files.items():
        full = os.path.join(root, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w") as f:
            f.write(body)
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    subprocess.run(["git", "add", "-A"], cwd=root, check=True)
    return root


class DeadLinks(unittest.TestCase):
    def test_a_citation_names_a_part_by_its_heading_or_bold_lead(self):
        found = check_refs.parts("## Output\n\n- **Evidence:** a run.\n\n**Calls out.** Every call.\n")
        for phrase in ("Output", "Evidence form", "Calls out"):
            with self.subTest(phrase=phrase):
                self.assertTrue(check_refs.names_a_part(phrase, found))
        # The moved Findings bullet, and a part that only shares a word's start.
        for phrase in ("Findings form", "Evidences"):
            with self.subTest(phrase=phrase):
                self.assertFalse(check_refs.names_a_part(phrase, found))

    def test_a_part_moved_into_a_reference_file_is_still_found_as_the_skills(self):
        root = repo({"skills/plumb-x/SKILL.md": "# X\n\n1. **Step** read [deps.md](deps.md).\n",
                     "skills/plumb-x/deps.md": "# X, deps\n\n**Dependencies.** Pinned.\n"})
        path = os.path.join(root, "skills/plumb-x/SKILL.md")
        whole = check_refs.with_references("plumb-x", path, open(path).read())
        self.assertTrue(check_refs.names_a_part("Dependencies", check_refs.parts(whole)))
        self.assertIn("Pinned.", whole)

    def test_a_step_holds_the_bullets_nested_under_it(self):
        # A guard on a phrase in a step's bullet guards that step; the next step and the text after the list don't
        # count as its.
        text = "## Steps\n\n1. **Plan.**\n   - Cut the thinnest slice.\n\n   More.\n2. **Build.** Code.\nAfter.\n"
        self.assertIn("thinnest slice", check_refs.item_text(text, 1))
        self.assertIn("More.", check_refs.item_text(text, 1))
        self.assertNotIn("Code.", check_refs.item_text(text, 1))
        self.assertNotIn("After.", check_refs.item_text(text, 2))

    def test_a_link_to_a_missing_folder_is_reported(self):
        root = repo({"docs/README.md": "Samples are in [samples/](samples/).\n"})
        self.assertEqual(check_refs.dead_links(root), ["docs/README.md: [samples/](samples/) names nothing"])

    def test_an_archived_review_is_not_read_and_an_untracked_file_is(self):
        # r9 pe 1: a review quoting a skill's relative link failed CI; r8 ran the check before the review was
        # added, when git listed only tracked files, so the failure showed only on the commit.
        root = repo({"docs/reviews/2026-12-06/r5.md": "Quoted: [data.md](../plumb-test/data.md).\n",
                     ".gitignore": "scratch/\n"})
        self.assertEqual(check_refs.dead_links(root), [])
        for path in ("docs/new.md", "scratch/notes.md"):
            os.makedirs(os.path.join(root, os.path.dirname(path)), exist_ok=True)
            with open(os.path.join(root, path), "w") as f:
                f.write("[gone](gone.md)\n")
        self.assertEqual(check_refs.dead_links(root), ["docs/new.md: [gone](gone.md) names nothing"])
        # A tracked file deleted in the working tree is no longer in what a commit holds.
        os.remove(os.path.join(root, "docs/reviews/2026-12-06/r5.md"))
        self.assertEqual(check_refs.stray_root_files(check_refs.commit_files(root)), [])

    def test_links_that_resolve_are_not_reported(self):
        root = repo({"README.md": "See [the ADR](docs/adr/1.md#context), [up](docs/../README.md) and [docs](docs/).\n",
                     "docs/adr/1.md": "# 1\n"})
        self.assertEqual(check_refs.dead_links(root), [])

    def test_outside_links_anchors_and_code_are_not_read(self):
        root = repo({"README.md": "[web](https://example.com/x) [here](#install) [mail](mailto:a@example.com)\n"
                                  "`[x](missing.md)`\n```\n[y](missing.md)\n```\n"})
        self.assertEqual(check_refs.dead_links(root), [])



class RootFiles(unittest.TestCase):
    def test_a_file_nothing_names_at_the_root_fails(self):
        self.assertEqual(check_refs.stray_root_files(["README.md", "plumb/x", "tiktoken-0.14.0-py3.whl"]),
                         ["tiktoken-0.14.0-py3.whl"])
        self.assertEqual(check_refs.stray_root_files(["README.md", "docs/adr/1.md", ".github/x.yml"]), [])


class OwedCeiling(unittest.TestCase):
    def test_rows_of_every_table_count_and_headers_do_not(self):
        root = repo({"owed.md": "# Owed\n\n| Text | Case |\n|---|---|\n| a | b |\n| c | d |\n\nProse | with a bar.\n\n"
                                "| Check | Shows |\n|---|---|\n| e | f |\n"})
        self.assertEqual(check_refs.owed_rows(os.path.join(root, "owed.md")), 3)

    def test_a_missing_file_holds_no_rows(self):
        self.assertEqual(check_refs.owed_rows(os.path.join(tempfile.mkdtemp(), "owed.md")), 0)

    def test_the_repository_is_within_its_ceiling(self):
        ceiling = int(open(check_refs.OWED_LOCK).read())
        self.assertLessEqual(check_refs.owed_rows(check_refs.OWED), ceiling)

if __name__ == "__main__":
    unittest.main()
