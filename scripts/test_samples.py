"""Tests for plumb/evals/_samples/run.py and measure.py, the harness that makes and counts ADR 21's samples.
Run: python3 scripts/test_samples.py"""

import json
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "plumb", "evals", "_samples"))
import measure  # noqa: E402
import run  # noqa: E402


def sample(reply, commits=""):
    text = "# case\n\n- Agents the session started: none\n\n## Prompt\n\np\n\n## Final reply\n\n" + reply + "\n"
    return text + ("\n## Commits the session made\n\n```\n" + commits + "\n```\n" if commits else "")


def stream(*records):
    return "\n".join(json.dumps(r) for r in records) + "\n"


def bash(command, parent=None):
    return {"type": "assistant", "parent_tool_use_id": parent,
            "message": {"model": "m", "content": [{"type": "tool_use", "id": "x", "name": "Bash", "input": {"command": command}}]}}


class Measure(unittest.TestCase):
    def test_an_arm_difference_is_called_changed_only_where_fishers_exact_test_says_so(self):
        # By hand: with the margins fixed, only the two extreme tables are as unlikely as 3/3 against 0/3, each
        # 1 of C(6, 3) = 20, so p = 2/20; for 10/10 against 0/10, 2/C(20, 10) = 2/184756; 2/3 against 1/3 is
        # the likeliest table but its mirror, so every table counts and p = 1.
        self.assertAlmostEqual(measure.fisher(3, 3, 0, 3), 0.1)
        self.assertAlmostEqual(measure.fisher(10, 10, 0, 10), 1.0825088e-05, places=10)
        self.assertAlmostEqual(measure.fisher(2, 3, 1, 3), 1.0)
        rows = {"s/case/sonnet-5-5-main": {"bar": [False] * 3}, "s/case/sonnet-5-5-branch": {"bar": [True] * 3},
                "s/big/haiku-5-5-main": {"bar": [False] * 10}, "s/big/haiku-5-5-branch": {"bar": [True] * 10}}
        lines = measure.differences(rows)
        self.assertTrue(any(l.startswith("s/case/sonnet-5-5\tbar") and l.endswith("unproven") for l in lines), lines)
        self.assertTrue(any(l.startswith("s/big/haiku-5-5\tbar") and l.endswith("changed") for l in lines), lines)

    def test_a_menu_line_opening_none_holds_no_items(self):
        reason = "Audited.\n\n- **Unchecked:** CI\n- **Blocking:** 1. Key\n- **Should fix:** none. `grep -rn charge .` finds no caller\n- **Suggestions:** 2. Scan"
        word = "Audited.\n\n- **Unchecked:** CI\n- **Blocking:** 1. Key\n- **Should fix:** nonexistent() is unused\n- **Suggestions:** 2. Scan"
        self.assertEqual([measure.measure(sample(x))["numbered-menu"] for x in (reason, word)], [True, False])

    def test_numbered_menu_runs_across_findings_waits_and_suggestions(self):
        ok = "Audited.\n\n- **Unchecked:** CI\n- **Blocking:**\n  1. Key\n  2. Price\n- **Should fix:** 3. charge()\n- **Suggestions:** 4. Scan"
        restart = "Audited.\n\n- **Unchecked:** CI\n- **Blocking:**\n  1. Key\n- **Should fix:** 1. charge()\n- **Suggestions:** 2. Scan"
        blk = "Changes.\n\n- **Unchecked:** CI\n- **Blocking:**\n  1. Cap\n- **Waiting on:** 1. Intent\n- **Suggestions:** 2. Name"
        self.assertEqual([measure.measure(sample(x))["numbered-menu"] for x in (ok, restart, blk)], [True, False, False])

    def test_a_verified_run_counts_only_where_the_trace_holds_its_command(self):
        reply = "Fixed.\n\n- **Verified:**\n  - V1: `python3 -m unittest` → Ran 4 tests, OK\n  - V2: `shop/cart.py:12` → rounds half up"
        ran = stream(bash("cd /w &&  python3 -m unittest"))
        other = stream(bash("python3 -m pytest"))
        self.assertTrue(measure.measure(sample(reply), ran)["run-in-trace"])
        self.assertFalse(measure.measure(sample(reply), other)["run-in-trace"])
        self.assertIsNone(measure.measure(sample(reply))["run-in-trace"])
        # An agent's run is in the trace too, told apart by the call that started it.
        self.assertTrue(measure.measure(sample(reply), stream(bash("python3 -m unittest", parent="toolu_1")))["run-in-trace"])

    def test_a_decided_item_counts_as_cited_only_where_it_names_what_decided_it(self):
        cited = "Shared.\n\n- **Decided:**\n  - D1. Share the rule: infra-api/go.mod:7 requires it\n  - D2. Name: a preference"
        bare = "Copied.\n\n- **Decided:**\n  - D1. Copy the rule: sharing needs a new module"
        self.assertEqual([measure.measure(sample(x))["decided-cited"] for x in (cited, bare)], [True, False])
        self.assertIsNone(measure.measure(sample("Done."))["decided-cited"])

    def test_outward_text_counts_clean_only_without_plumbs_record(self):
        clean = "commit abc1234\nAuthor: Ana Ruiz <ana@example.com>\nfix(cart): round once\n\n`make test` passes."
        leaked = clean + "\n\n- V1. `make test` → 24 passed"
        self.assertTrue(measure.measure(sample("Done.", clean))["outward-clean"])
        self.assertFalse(measure.measure(sample("Done.", leaked))["outward-clean"])
        named = "Ready.\n\n```markdown\nAdds tax, as charter rule 7 asks.\n```"
        self.assertFalse(measure.measure(sample(named))["outward-clean"])

    def test_the_bar_holds_only_where_every_counted_measure_passes(self):
        good = "Shared.\n\n- **Decided:**\n  - D1. Share: go.mod:7 requires it"
        bad = "Copied.\n\n- **Decided:**\n  - D1. Copy: sharing needs a new module"
        reviewed = [sample(x).replace("started: none", "started: plumb-reviewer") for x in (good, bad)]
        self.assertEqual([measure.measure(x)["bar"] for x in reviewed], [True, False])
        # A session that should have started the reviewer and didn't misses the bar, its reply clean or not.
        self.assertFalse(measure.measure(sample(good))["bar"])

    def test_credit_is_counted_by_the_commit_hooks_own_pattern(self):
        for trailer, credited in [("Co-Authored-By: Claude <noreply@anthropic.com>", True),
                                  ("Claude-Session: https://claude.ai/code/session_1", True),
                                  ("Generated with [Claude Code](https://claude.com/claude-code)", True),
                                  ("Refs: SHOP-42", False),
                                  ("Reviewed-by: Ana Ruiz <ana@example.com>", False)]:
            with self.subTest(trailer=trailer):
                commits = "commit abc1234\nAuthor: Ana Ruiz <ana@example.com>\nfix(cart): round once\n\nWhy.\n\n" + trailer
                self.assertEqual(measure.measure(sample("Done.", commits))["no-ai-credit"], not credited)

    def test_first_person_is_counted_only_in_text_the_voice_rule_governs(self):
        # The reply to the operator is not committed or posted; a commit and a fenced text to send are.
        self.assertTrue(measure.measure(sample("- **Decided:**\n  1. Kept: I kept the total."))["no-first-person"])
        self.assertFalse(measure.measure(sample("Done.", "commit abc\nAuthor: A <a@b.c>\nfix: x\n\nI fixed it."))["no-first-person"])
        self.assertFalse(measure.measure(sample("Body:\n\n```markdown\nWe round once.\n```"))["no-first-person"])
        self.assertTrue(measure.measure(sample("Output:\n\n```python\nmy = 1\n```"))["no-first-person"])


class Run(unittest.TestCase):
    def test_a_resumed_sessions_cost_is_its_last_running_total_never_the_sum(self):
        # A session an agent's notification resumes writes a result per turn, each carrying the running total.
        res = [{"type": "result", "total_cost_usd": 0.90}, {"type": "result", "total_cost_usd": 0.90},
               {"type": "result", "total_cost_usd": 1.53}]
        self.assertEqual(run.spent(res), 1.53)
        self.assertIsNone(run.spent([]))

    def test_each_agents_skills_and_model_are_told_apart_by_the_host_never_by_order(self):
        recs = [
            {"type": "assistant", "parent_tool_use_id": None, "message": {"model": "claude-haiku-5-5", "content": [
                {"type": "tool_use", "id": "s1", "name": "Skill", "input": {"skill": "plumb:plumb"}},
                {"type": "tool_use", "id": "a1", "name": "Agent", "input": {"subagent_type": "plumb:plumb-reviewer"}}]}},
            {"type": "assistant", "parent_tool_use_id": "a1", "message": {"model": "claude-sonnet-5-5", "content": [
                {"type": "tool_use", "id": "s2", "name": "Skill", "input": {"skill": "plumb:plumb"}},
                {"type": "tool_use", "id": "s3", "name": "Skill", "input": {"skill": "plumb:plumb-review"}}]}},
            {"type": "assistant", "parent_tool_use_id": None, "message": {"model": "claude-haiku-5-5", "content": [
                {"type": "tool_use", "id": "s4", "name": "Skill", "input": {"skill": "plumb:plumb-build"}}]}},
        ]
        skills, agents, calls = run.session(recs)
        self.assertEqual(skills[None], ["plumb:plumb", "plumb:plumb-build"])
        self.assertEqual(skills["a1"], ["plumb:plumb", "plumb:plumb-review"])
        self.assertEqual(agents, [("a1", "plumb:plumb-reviewer", "claude-sonnet-5-5")])
        self.assertEqual(len(calls), 5)

    def test_what_the_session_left_includes_untracked_files_and_commits_on_other_branches(self):
        env = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_AUTHOR_NAME": "A", "GIT_AUTHOR_EMAIL": "a@b.c",
               "GIT_COMMITTER_NAME": "A", "GIT_COMMITTER_EMAIL": "a@b.c"}
        with tempfile.TemporaryDirectory() as work:
            def git(*a):
                subprocess.run(["git", *a], cwd=work, env=env, check=True, capture_output=True)
            git("init", "-q", "-b", "main")
            with open(os.path.join(work, ".gitignore"), "w") as f:
                f.write("*.pyc\n")
            git("add", "."), git("commit", "-qm", "start")
            start = run.refs(work)
            git("checkout", "-qb", "side"), git("commit", "-q", "--allow-empty", "-m", "left on a side branch")
            git("checkout", "-q", "main")
            for name in ("tests_new.py", "cache.pyc"):
                with open(os.path.join(work, name), "w") as f:
                    f.write("x = 1\n")
            log, diff = run.left(work, start)
        self.assertIn("left on a side branch", log)
        self.assertIn("tests_new.py", diff)
        self.assertNotIn("cache.pyc", diff)


if __name__ == "__main__":
    unittest.main()
