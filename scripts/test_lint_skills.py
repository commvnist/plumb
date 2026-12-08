"""Tests for scripts/lint_skills.py's checks on texts given in place of the plugin's.

Usage: python3 scripts/test_lint_skills.py
"""
import importlib.util
import os
import unittest

_spec = importlib.util.spec_from_file_location(
    "lint_skills", os.path.join(os.path.dirname(os.path.abspath(__file__)), "lint_skills.py"))
lint = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(lint)


def skill(name, description, body="Body."):
    return f"---\nname: {name}\ndescription: {description}\n---\n\n{body}\n"


class Checks(unittest.TestCase):
    def errors(self, found):
        return lint.check(found)[0]

    def test_a_sentence_over_the_limit_is_found_and_a_split_one_is_not(self):
        long = "Word " + " ".join(["word"] * 70) + "."
        found = lint.long_sentences({"skills/x/SKILL.md": "Intro. " + long + " Next short one."})
        self.assertEqual([v for v in found.values()], [("skills/x/SKILL.md", 71)])
        split = " ".join(["word"] * 40) + "; Then " + " ".join(["word"] * 40) + "."
        self.assertEqual(lint.long_sentences({"skills/x/SKILL.md": split}), {})
        items = "1. **Step** " + " ".join(["word"] * 40) + "\n   - " + " ".join(["word"] * 40) + "."
        self.assertEqual(lint.long_sentences({"skills/x/SKILL.md": items}), {})

    def test_clean_texts_pass(self):
        self.assertEqual(self.errors({"skills/plumb-a/SKILL.md": skill("plumb-a", 'Use for "x". See plumb-b.'),
                                      "skills/plumb-b/SKILL.md": skill("plumb-b", 'Use for "y".')}), [])

    def test_name_that_points_nowhere(self):
        errors = self.errors({"skills/plumb-a/SKILL.md": skill("plumb-a", "A.", "Load plumb-gone first.")})
        self.assertTrue(any("plumb-gone" in e for e in errors), errors)

    def test_a_handoff_needs_a_probe_on_its_boundary(self):
        found = {"skills/plumb-a/SKILL.md": skill("plumb-a", 'Use for "x". A spike is plumb-b\'s.'),
                 "skills/plumb-b/SKILL.md": skill("plumb-b", 'Use for "y". Users hurt now are plumb-a\'s first.')}
        errors = lint.check(found, [])[0]
        self.assertTrue(any("hands work to plumb-b" in e for e in errors), errors)
        self.assertFalse(any("hands work to plumb-a" in e for e in errors), errors)
        self.assertEqual(lint.check(found, [({"b"}, {"a"})])[0], [])
        self.assertTrue(lint.check(found, [({"b"}, set())])[0])

    def test_a_preamble_load_counts_in_the_skill_set(self):
        found = {"skills/plumb/SKILL.md": skill("plumb", "C.", "one two"),
                 "skills/plumb-a/SKILL.md": skill("plumb-a", "A.", "Load `plumb`, the charter, and `plumb-b` first: go.\n\nthree"),
                 "skills/plumb-b/SKILL.md": skill("plumb-b", "B.", "four five six")}
        sizes = lint.check(found, [])[1]
        self.assertEqual(sizes["load plumb-b"], 2 + 3)
        self.assertEqual(sizes["load plumb-a"], 2 + len(lint.words("Load `plumb`, the charter, and `plumb-b` first: go.\n\nthree")) + 3)

    def test_a_reference_file_beside_a_skill_must_be_linked_from_it(self):
        ref = "# A, more\n\nOnly one kind of work reads this. See plumb-a.\n"
        linked = {"skills/plumb-a/SKILL.md": skill("plumb-a", "A.", "Read [more.md](more.md) first."),
                  "skills/plumb-a/more.md": ref}
        self.assertEqual(self.errors(linked), [])
        self.assertEqual(lint.check(linked)[1]["skills/plumb-a/more.md"], len(lint.words(ref)))
        unlinked = {"skills/plumb-a/SKILL.md": skill("plumb-a", "A."), "skills/plumb-a/more.md": ref}
        self.assertTrue(any("no link to it in the opening" in e for e in self.errors(unlinked)), self.errors(unlinked))
        late = {"skills/plumb-a/SKILL.md": skill("plumb-a", "A.", "Intro.\n\n## Steps\n\nRead [more.md](more.md) first."),
                "skills/plumb-a/more.md": ref}
        self.assertTrue(any("no link to it in the opening" in e for e in self.errors(late)), self.errors(late))
        stray = {"skills/plumb-a/SKILL.md": skill("plumb-a", "A.", "Read [more.md](more.md) first."),
                 "skills/plumb-a/more.md": ref.replace("plumb-a", "plumb-gone")}
        self.assertTrue(any("plumb-gone" in e for e in self.errors(stray)), self.errors(stray))

    def test_frontmatter_name_differs_from_folder(self):
        errors = self.errors({"skills/plumb-a/SKILL.md": skill("plumb-b", "A.")})
        self.assertTrue(any("frontmatter name" in e for e in errors), errors)

    def test_description_over_the_limit(self):
        errors = self.errors({"skills/plumb-a/SKILL.md": skill("plumb-a", "x" * 1025)})
        self.assertTrue(any("1025 characters" in e for e in errors), errors)

    def test_a_plain_frontmatter_value_strict_yaml_rejects(self):
        # Copilot CLI 1.0.122 skipped such a skill ("mapping values are not allowed"); a `|` block loads.
        plain = "---\nname: plumb-a\ndescription: Use for x: does y.\n---\n\nBody.\n"
        block = "---\nname: plumb-a\ndescription: |\n  Use for x: does y.\n---\n\nBody.\n"
        self.assertTrue(any("strict YAML" in e for e in self.errors({"skills/plumb-a/SKILL.md": plain})))
        self.assertFalse(any("strict YAML" in e for e in self.errors({"skills/plumb-a/SKILL.md": block})))

    def test_agent_block_description_is_read(self):
        agent = "---\nname: plumb-r\ndescription: |\n  Reviews.\ntools: []\n---\n\nBody.\n"
        self.assertEqual(self.errors({"agents/plumb-r.md": agent}), [])

    def test_skill_missing_from_or_repeated_in_the_map(self):
        found = {"skills/plumb-a/SKILL.md": skill("plumb-a", "A."), "skills/plumb-b/SKILL.md": skill("plumb-b", "B."),
                 "hooks/session-start.md": "Load `plumb`.\n- x: plumb-a;\n- y: plumb-a."}
        errors = self.errors(found)
        self.assertTrue(any("routes to plumb-a 2 times" in e for e in errors), errors)
        self.assertTrue(any("routes to plumb-b 0 times" in e for e in errors), errors)

    def test_the_map_names_each_skill_with_the_skills_its_opening_loads(self):
        a = skill("plumb-a", "A.", "Load `plumb`, the charter, and `plumb-b` before this skill's first step: go.")
        b = skill("plumb-b", "B.")
        for route, wrong in (("- x: plumb-a with plumb-b;\n- y: plumb-b.", False),
                             ("- x: plumb-a;\n- y: plumb-b.", True),
                             ("- x: plumb-a with plumb-b and plumb-c;\n- y: plumb-b.", True)):
            errors = self.errors({"skills/plumb-a/SKILL.md": a, "skills/plumb-b/SKILL.md": b,
                                  "skills/plumb-c/SKILL.md": skill("plumb-c", "C."),
                                  "hooks/session-start.md": "Load `plumb`.\n" + route + "\n- z: plumb-c."})
            self.assertEqual(any("routes to plumb-a with" in e for e in errors), wrong, (route, errors))

    def test_skill_over_the_size_bound(self):
        cap = lint.RE_ATTACH_TOKENS - lint.MARGIN
        under = int(cap * lint.DEFAULT_RATE) - lint.HEADER - 60
        for path in ("skills/plumb-a/SKILL.md", "skills/plumb-a/more.md"):
            body = "x" * under
            texts = {"skills/plumb-a/SKILL.md": skill("plumb-a", "A.", "Read [more.md](more.md).")}
            texts[path] = skill("plumb-a", "A.", "Read [more.md](more.md). " + body) if path.endswith("SKILL.md") \
                else "# A, more\n\n" + body
            self.assertFalse(any(f"over {cap}" in e for e in self.errors(texts)), path)
            texts[path] += "x" * 120
            self.assertTrue(any(path in e and f"over {cap}" in e for e in self.errors(texts)), path)

    def test_repeat_shared_by_two_files(self):
        line = "one two three four five six seven eight nine"
        shared = lint.repeats({"skills/plumb-a/SKILL.md": skill("plumb-a", "A.", line),
                               "skills/plumb-b/SKILL.md": skill("plumb-b", "B.", "and " + line)})
        self.assertEqual(list(shared), [line])


def words(n):
    return " ".join(["word"] * n)


README_LINE = ("- plumb: before any software engineering work, read the record under `plumb/` in git's common directory "
               "or under `${XDG_STATE_HOME:-$HOME/.local/state}/plumb/records/<repository folder>/`.")
HOOK = ('common=$(git rev-parse --git-common-dir)\nstatedir=${XDG_STATE_HOME:-$HOME/.local/state}\n'
        'records="$statedir/plumb/records/$name"\n')


class DocSentences(unittest.TestCase):
    def lengths(self, text):
        return [n for n, s in lint.doc_sentences(text)]

    def test_a_sentence_over_the_limit_fails_and_two_short_ones_pass(self):
        errors = lint.long_doc_sentences({"d.md": "A " + words(40) + "."})
        self.assertEqual(len(errors), 1)
        self.assertTrue(errors[0].startswith("d.md: a sentence of 41 words, over 40"), errors)
        self.assertEqual(lint.long_doc_sentences({"d.md": "A " + words(20) + ". B " + words(20) + "."}), [])

    def test_a_semicolon_or_an_abbreviation_ends_no_sentence(self):
        self.assertEqual(self.lengths("A " + words(20) + "; B " + words(20) + "."), [42])
        self.assertEqual(self.lengths(words(30) + " e.g. `x` " + words(15) + "."), [47])
        self.assertEqual(self.lengths(words(30) + " (i.e. " + words(15) + ")."), [46])
        self.assertEqual(self.lengths("A " + words(5) + "? B " + words(5) + "."), [6, 6])

    def test_a_code_span_is_one_word_and_its_bar_splits_no_cell(self):
        self.assertEqual(self.lengths("| `a | b` and " + words(3) + " | " + words(2) + " |"), [5, 2])
        self.assertEqual(lint.doc_sentences("Run `a. B c` now."), [(3, "Run `a. B c` now.")])

    def test_fenced_and_indented_code_is_no_sentence(self):
        for fence in ("```", "~~~"):
            self.assertEqual(self.lengths(f"Intro.\n\n{fence}\n{words(50)}\n{fence}\n\nEnd."), [1, 1], fence)
        self.assertEqual(self.lengths(f"Intro.\n\n    {words(50)}\n\nEnd."), [1, 1])
        # Indented under a list item, a paragraph is the item's own text, not code.
        self.assertEqual(self.lengths(f"- Item.\n\n    {words(50)}"), [2, 50])


class RecordRoots(unittest.TestCase):
    def test_the_fallback_line_names_both_roots_the_hook_reads(self):
        self.assertEqual(lint.record_roots(README_LINE, HOOK), [])

    def test_a_root_missing_from_the_line_fails(self):
        line = README_LINE.replace(" or under `${XDG_STATE_HOME:-$HOME/.local/state}/plumb/records/<repository folder>/`", "")
        self.assertEqual(lint.record_roots(line, HOOK), [
            "README.md: the fallback line doesn't name '${XDG_STATE_HOME:-$HOME/.local/state}/plumb/records/', "
            "where session-start.sh looks for records"])

    def test_a_root_the_hook_names_only_in_a_comment_fails(self):
        hook = HOOK.replace('records="$statedir/plumb/records/$name"', '# records="$statedir/plumb/records/$name"')
        self.assertEqual(lint.record_roots(README_LINE, hook), [
            "hooks/session-start.sh no longer reads records via '/plumb/records/': update README.md's fallback line"])

    def test_the_repository_passes(self):
        self.assertEqual(lint.record_roots(), [])
        self.assertEqual(lint.long_doc_sentences(), [])


if __name__ == "__main__":
    unittest.main()
