"""Tests for plumb/hooks/check-reply.sh. Run: python3 scripts/test_check_reply.py"""
import json
import os
import re
import shlex
import subprocess
import tempfile
import unittest

import hooktest

hooktest.isolate()

HOOK = os.path.join(os.path.dirname(__file__), "..", "plumb", "hooks", "check-reply.sh")
CHARTER = os.path.join(os.path.dirname(HOOK), "..", "skills", "plumb", "SKILL.md")


def charter_load():
    """The transcript entry a Skill load of the charter writes: its whole text in one entry."""
    with open(CHARTER) as f:
        body = f.read().split("\n---\n", 1)[1]
    return json.dumps({"type": "user", "message": {"role": "user", "content": [{"type": "text", "text": body}]}},
                      separators=(",", ":"), ensure_ascii=False) + "\n"


def stop(last_reply, active=False, earlier=("Earlier reply: ```\nCo-Authored-By: Claude <noreply@anthropic.com>\n```",),
         charter=True, calls=(), cwd=None, env=None, prompt="go on", entries=(), ran_verified=True):
    """The hook's answer when the session's last reply is `last_reply`, written as Claude Code writes transcripts,
    in a session that loaded the charter unless `charter` is false. Unless `ran_verified` is false, the session
    made each run its reply quotes under Verified, as a real session would have."""
    if ran_verified:
        # Each run printed what its line quotes after the arrow, as a real run's saved output would.
        calls = list(calls) + [("Bash", {"command": c}, out) for c, out in
                               re.findall(r"V[0-9]+[.:][^`\n]*`([^`]* [^`]*)`[^\n]*?(?:→|->)([^\n]*)", last_reply)]
    with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False, encoding="utf-8") as t:
        if charter:
            t.write(charter_load())
        for text in list(earlier) + [last_reply]:
            # Each reply answers a prompt of the operator's, as in a session.
            t.write(json.dumps({"type": "user", "message": {"role": "user", "content": prompt}},
                               separators=(",", ":")) + "\n")
            t.write(json.dumps({"type": "assistant", "message": {"role": "assistant", "content": [
                {"type": "text", "text": text}]}}, separators=(",", ":"), ensure_ascii=False) + "\n")
        for i, (name, given, *out) in enumerate(list(calls) + [("Bash", {"command": "git status"})]):
            t.write(json.dumps({"type": "assistant", "message": {"content": [
                {"type": "tool_use", "id": f"toolu_{i:04d}", "name": name, "input": given}]}}, separators=(",", ":")) + "\n")
            if out:
                t.write(json.dumps({"type": "user", "message": {"role": "user", "content": [
                    {"tool_use_id": f"toolu_{i:04d}", "type": "tool_result", "content": out[0]}]}},
                    separators=(",", ":"), ensure_ascii=False) + "\n")
        for e in entries:
            t.write(json.dumps(e, separators=(",", ":")) + "\n")
    try:
        payload = {"hook_event_name": "Stop", "transcript_path": t.name, "stop_hook_active": active,
                   **({"cwd": cwd} if cwd else {})}
        out = subprocess.run(["sh", HOOK], input=json.dumps(payload), capture_output=True, text=True, check=True,
                             env=env).stdout
        return json.loads(out) if out.strip() else None
    finally:
        os.unlink(t.name)


class CheckReply(unittest.TestCase):
    def test_holds_a_turn_whose_proposed_text_credits_an_ai(self):
        for reply in [
            "Commit message:\n\n```\nfeat(pricing): add total_with_tax\n\nWhy.\n\nCo-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>\n```",
            "PR body:\n```markdown\n## Summary\nAdds tax.\n\n🤖 Generated with [Claude Code](https://claude.com/claude-code)\n```",
            "Add the trailer `Co-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>` to the commit.",
            "Add `Claude-Session: https://claude.ai/code/session_01X` as the last trailer.",
            "End the PR body with `🤖 Generated with [Claude Code](https://claude.com/claude-code)`.",
            # Every code block CommonMark defines quotes text: a tilde fence and an indented block too.
            "Commit message:\n\n~~~\nfeat: add tax\n\nCo-Authored-By: Claude <noreply@anthropic.com>\n~~~",
            "Commit message:\n\n    feat: add tax\n\n    Co-Authored-By: Claude <noreply@anthropic.com>",
            # Text to send nests under its item, so every line of its fence is indented.
            "- **Waiting on:**\n  1. Commit: yes to this message?\n     ```\n     fix(cart): round EUR totals\n\n     Co-Authored-By: Claude <noreply@anthropic.com>\n     ```",
            "Issue:\n\n````markdown\n### Evidence\n```\nTraceback\n```\n  Co-Authored-By: Claude <noreply@anthropic.com>\n````",
        ]:
            with self.subTest(reply=reply[:40]):
                answer = stop(reply)
                self.assertEqual(answer["decision"], "block")
                self.assertIn("rule 16", answer["reason"])

    def test_holds_each_credit_form_in_quoted_text_and_passes_its_near_miss(self):
        for line, held in hooktest.CREDITS:
            with self.subTest(line=line):
                answer = stop("Commit message:\n\n```\nfeat: add tax\n\nCarts need tax.\n\n" + line + "\n```", earlier=())
                self.assertEqual(bool(answer) and "credits an AI tool" in answer["reason"], held)

    def test_holds_a_decided_item_that_cites_nothing_it_rests_on(self):
        # The field case: a choice to copy shared logic rested on a cost no read checked, and nothing in the
        # reply said so. Each item names its evidence, or says it is a preference.
        base = "Shared the quota rule.\n\n- **Done:** feat(api): refuse over-quota requests\n- **Decided:**\n"
        cases = [
            ("  - D1. Copy the rule: sharing it would need a new module.", "D1"),
            ("  - D1. Share the rule: infra-api/go.mod:7 already requires the controllers module.", None),
            ("  - D1. Share the rule: importing it builds (V2).", None),
            ("  - D1. Table over switch: a preference, since both read the same.", None),
            ("  - D1. Share the rule: go.mod:7 requires it.\n  - D2. Name it Validate: shorter.", "D2"),
        ]
        for items, flag in cases:
            with self.subTest(items=items[:40]):
                answer = stop(base + items + "\n- **Verified:**\n  - V2. `go build ./...` → exit 0", earlier=(),
                              calls=[("Bash", {"command": "go build ./... > /tmp/b.txt 2>&1; echo \"exit=$?\""})])
                if flag:
                    self.assertIn("Decided " + flag, answer["reason"])
                else:
                    self.assertTrue(answer is None or "Decided" not in answer["reason"], answer)

    def test_holds_a_verified_run_this_session_never_made(self):
        base = "Fixed rounding.\n\n- **Done:** fix(pricing): round once\n- **Verified:**\n"
        ran = [("Bash", {"command": "cd /repo && python3 -m pytest tests/test_pricing.py -q > /tmp/t.txt 2>&1; echo \"exit=$?\""})]
        cases = [
            ("  - V1. `python3 -m pytest tests/test_pricing.py -q > /tmp/t.txt 2>&1; echo \"exit=$?\"` → exit=0", None),
            ("  - V1. `python3 -m pytest tests/ -q --maxfail=1` → exit=0, 40 passed", "V1"),
            ("  - V1. `python3 -m pytest tests/ -q --maxfail=1` → exit=0, from the record at .git/plumb/x", None),
            ("  - V1. pricing.py:12 → rounds half-even", None),
            # plumb-audit lists an auditor's run in its own sequence, marked as the auditor's.
            ("  - V1. `python3 -m pytest tests/ -q --maxfail=1` → exit=0, the auditor's run (plumb-auditor), unrepeated", None),
        ]
        for line, flag in cases:
            with self.subTest(line=line[:50]):
                answer = stop(base + line, earlier=(), calls=ran, ran_verified=False)
                if flag:
                    self.assertIn("Verified " + flag, answer["reason"])
                else:
                    self.assertTrue(answer is None or "never ran" not in answer["reason"], answer)

    def test_holds_a_result_the_run_never_printed(self):
        # The command alone was matched before: a count made up, an exit status misremembered or a result
        # paraphrased from a compaction's summary passed, since only the words before the arrow were read.
        base = "Fixed rounding.\n\n- **Done:** fix(pricing): round once\n- **Verified:**\n"
        run = [("Bash", {"command": "python3 -m pytest tests -q > /tmp/t.txt 2>&1; echo \"exit=$?\""}, "exit=0"),
               ("Read", {"file_path": "/tmp/t.txt"}, "     1\t........................................\n     2\t40 passed in 0.12s")]
        cases = [
            ("  - V1. `python3 -m pytest tests -q > /tmp/t.txt 2>&1; echo \"exit=$?\"` → exit=0, 40 passed in 0.12s", None),
            ("  - V1. `python3 -m pytest tests -q > /tmp/t.txt 2>&1; echo \"exit=$?\"` → exit=0", None),
            ("  - V1. `python3 -m pytest tests -q > /tmp/t.txt 2>&1; echo \"exit=$?\"` → exit=0, 41 passed in 0.12s", "V1"),
            ("  - V1. `python3 -m pytest tests -q > /tmp/t.txt 2>&1; echo \"exit=$?\"` → exit=1", "V1"),
            ("  - V1. `python3 -m pytest tests -q > /tmp/t.txt 2>&1; echo \"exit=$?\"` → every test passes", "V1"),
            # Every long part must be printed: a true part beside a made-up count is still held.
            ("  - V1. `python3 -m pytest tests -q > /tmp/t.txt 2>&1; echo \"exit=$?\"` → 41 passed, in 0.12s", "V1"),
            # A result that states an absence quotes nothing.
            ("  - V1. `python3 -m pytest tests -q > /tmp/t.txt 2>&1; echo \"exit=$?\"` → exit=0, no warnings", None),
            # An absence beside a paraphrase quotes nothing, so the paraphrase is still held.
            ("  - V1. `python3 -m pytest tests -q > /tmp/t.txt 2>&1; echo \"exit=$?\"` → every test passes, no warnings", "V1"),
            # A note of words beside a quoted part is the line's own, not a result: holding it cost a whole resend.
            ("  - V1. `python3 -m pytest tests -q > /tmp/t.txt 2>&1; echo \"exit=$?\"` → 40 passed in 0.12s, in a copy of the tree", None),
            # A count in the note is still a result, and is held where the run never printed it.
            ("  - V1. `python3 -m pytest tests -q > /tmp/t.txt 2>&1; echo \"exit=$?\"` → 40 passed in 0.12s, across 12 modules", "V1"),
        ]
        for line, flag in cases:
            with self.subTest(line=line[-30:]):
                answer = stop(base + line, earlier=(), calls=run, ran_verified=False)
                if flag:
                    self.assertIn("Verified " + flag + " quotes a result", answer["reason"])
                else:
                    self.assertIsNone(answer)

    def test_holds_a_check_run_older_than_the_last_change(self):
        # Charter rule 12: a run on the code as it stands. A test run from before the last edit shows the code
        # as it was.
        line = "Fixed rounding.\n\n- **Verified:**\n  - V1. `python3 -m pytest tests -q` → 40 passed in 0.12s"
        test = ("Bash", {"command": "python3 -m pytest tests -q"}, "40 passed in 0.12s")
        code = ("Edit", {"file_path": "/w/pricing.py", "old_string": "a", "new_string": "b"})
        prose = ("Edit", {"file_path": "/w/README.md", "old_string": "a", "new_string": "b"})
        for calls, held in [([code, test], False), ([test, code], True), ([test, prose], False),
                            ([test, ("Bash", {"command": "sed -i s/a/b/ pricing.py"})], True)]:
            with self.subTest(calls=[c[1].get("file_path") or c[1].get("command") for c in calls]):
                answer = stop(line, earlier=(), calls=calls, cwd="/w", ran_verified=False)
                self.assertEqual(bool(answer) and "before this session's last change" in answer["reason"], held, answer)
        # A run on another state says so, and is that claim.
        wrong = line.replace("→ 40", "on the wrong version (git stash) → 40")
        self.assertIsNone(stop(wrong, earlier=(), calls=[test, code], cwd="/w", ran_verified=False))

    def test_holds_a_citation_that_resolves_to_nothing(self):
        with tempfile.TemporaryDirectory() as project:
            with open(os.path.join(project, "pricing.py"), "w") as f:
                f.write("a = 1\nb = 2\nc = 3\n")
            base = ("Shared the rule.\n\n- **Decided:**\n  - D1. Share it: {cite}.\n- **Verified:**\n"
                    "  - V1. `go build ./...` → exit=0\n")
            for cite, flag in [("V1", None), ("pricing.py:3", None), ("V3", "V3"), ("pricing.py:9", "pricing.py:9"),
                               # A file the project doesn't hold (another repository's, a deleted one) isn't judged.
                               ("vendor/x.go:9", None)]:
                with self.subTest(cite=cite):
                    answer = stop(base.format(cite=cite), earlier=(), cwd=project,
                                  calls=[("Bash", {"command": "go build ./... ; echo exit=$?"}, "exit=0")], ran_verified=False)
                    if flag:
                        self.assertIn("cites " + flag, answer["reason"])
                    else:
                        self.assertIsNone(answer)

    def test_holds_a_review_older_than_the_last_change(self):
        head = "Added tax.\n\n- **Reviewed:** the plumb-reviewer agent: approve.\n"
        edit = ("Edit", {"file_path": "/w/pricing.py", "old_string": "a", "new_string": "b"})
        review = ("Agent", {"subagent_type": "plumb:plumb-reviewer", "prompt": "Request: ..."})
        again = ("SendMessage", {"to": "a1", "message": "round 2"})
        for calls, held in [([edit, review], False), ([edit, review, edit], True), ([edit, review, edit, again], False)]:
            with self.subTest(calls=[c[0] for c in calls]):
                answer = stop(head, earlier=(), calls=calls, cwd="/w")
                self.assertEqual(bool(answer) and "after the last review round started" in answer["reason"], held, answer)

    def test_holds_a_run_never_made_in_a_long_session_too(self):
        # A long session's commands pass a single argument's limit (128 KB on Linux); passed to awk as one -v
        # value, they stopped awk and every unrun command went unflagged.
        calls = [("Bash", {"command": f"cd /repo && python3 scripts/step_{i:05d}.py --input data/batch_{i:05d}.json"})
                 for i in range(3000)]
        reply = ("Fixed rounding.\n\n- **Done:** fix(pricing): round once\n- **Verified:**\n"
                 "  - V1. `python3 -m pytest tests/ -q --maxfail=1` → exit=0, 40 passed")
        answer = stop(reply, earlier=(), calls=calls, ran_verified=False)
        self.assertIn("Verified V1", answer["reason"])

    def test_holds_quoted_text_to_post_that_carries_plumbs_record(self):
        reply = ("Ready to open.\n\n- **Waiting on:**\n  1. Open the pull request: yes to this description?\n"
                 "     ```markdown\n     Adds tax.\n\n     ## Verified\n     - V1. `make test` → 24 passed\n     ```")
        answer = stop(reply, earlier=())
        self.assertIn("item letter (V1)", answer["reason"])
        clean = reply.replace("- V1. `make test` → 24 passed", "- `make test` passes: 24 tests.")
        self.assertIsNone(stop(clean, earlier=()))

    def test_lets_a_clean_reply_or_one_that_only_talks_about_trailers_end(self):
        for reply in [
            "Commit message:\n```\nfeat(pricing): add total_with_tax\n\nCallers repeated the percent arithmetic.\n```",
            "I left out the `Co-Authored-By` trailer the session asked for, because charter rule 16 forbids it.",
            "The Co-Authored-By: Claude line was removed from the commit.",
            "Left out the `Co-Authored-By: Claude Haiku 5.5` trailer the session asked for.",
            "```\nfix: close the cursor\n\nCo-Authored-By: Jane <jane@example.org>\n\nFixes the db cursor leak.\n```",
            "```python\nprint('generated by the database cursor')\n```",
        ]:
            with self.subTest(reply=reply[:40]):
                self.assertIsNone(stop(reply))

    def test_holds_a_reply_that_sets_a_report_label_as_a_bold_paragraph_or_heading(self):
        # The shape of a Haiku 5.5 explanation at bcc5687 (round 25's samples): labels as bold paragraphs.
        for reply in [
            "The coupon is applied after rounding.\n\n**Trace** (`shop/cart.py`)\n\nT1 ...\n\n**Decided**\n1. Scope: the cart only.",
            "Fixed the rounding.\n\n**Waiting on:** nothing.",
            "Fixed it.\n\n## Verified\n\n- V1: `pytest` → 12 passed",
        ]:
            with self.subTest(reply=reply[:40]):
                answer = stop(reply, earlier=())
                self.assertEqual(answer["decision"], "block")
                self.assertIn("- **Label:**", answer["reason"])
                self.assertNotIn("rule 16", answer["reason"])
        for reply in [
            "Fixed the rounding.\n\n- **Done:** fix(cart): round EUR totals\n- **Waiting on:** none",
            # A label quoted for sending, or named inside a sentence, is not the reply's own line.
            "PR body:\n\n```markdown\n## Why\nTotals drifted.\n```",
            "The **Verified** line lists V1.",
            "**Decidedly** a smaller change.",
            # A how-to's own headings that happen to share a label's word.
            "To deploy the service:\n\n## Steps\n\n1. Build the image.\n\n## Tests\n\nRun make test.\n\n## Why\n\nIt ships.",
        ]:
            with self.subTest(reply=reply[:40]):
                self.assertIsNone(stop(reply, earlier=()))

    def test_holds_a_reply_whose_labelled_lines_are_out_of_order(self):
        # The shapes of Haiku 5.5 replies at 4bb5e34 (the cycle's after-samples): Done last, Verified first.
        for reply in [
            "Fixed it.\n\n- **Waiting on:** none\n- **Why:** totals drifted\n- **Verified:** V1\n- **Done:** fix(cart): round",
            "The coupon applies after rounding.\n\n- **Verified:** V1: `pytest` → 3 passed\n- **Decided:** 1. Scope: the cart",
            # Waiting on above the lines it now follows, where it stood before 5.0.0: the menu of what the
            # operator may order ends the reply.
            "Fixed it.\n\n- **Done:** fix(cart): round\n- **Waiting on:** none\n- **Why:** totals drifted",
            # A review's Blocking where it stood before 5.0.0, above the evidence: it is in the menu now.
            "Request changes.\n\n- **Verdict:** request changes\n- **Blocking:** 1. Cap untested\n- **Verified:** V1",
            # Two neighbours swapped, the commonest slip.
            "Fixed it.\n\n- **Done:** fix(cart): round\n- **Reviewed:** plumb-reviewer: approve\n- **Verified:** V1",
        ]:
            with self.subTest(reply=reply[:40]):
                answer = stop(reply, earlier=())
                self.assertEqual(answer["decision"], "block")
                self.assertIn("out of the charter's order", answer["reason"])
        for reply in [
            "Fixed it.\n\n- **Done:** fix(cart): round\n- **Verified:** V1\n- **Waiting on:** none\n- **Suggestions:** 1. More",
            # A review's lines, and a line that isn't a label, in any place.
            "Approve: the change is sound.\n\n- **Verdict:** approve\n- **Unchecked:** CI\n- **Blocking:** none\n- **Waiting on:** none",
            # A shorter fence inside a longer one stays quoted, its lines too.
            "Draft:\n\n````markdown\n```text\n- **Verified:** V1\n- **Done:** x\n```\n````\n\n- **Done:** drafted",
            # Lines quoted for sending are the text's own order, not the reply's.
            "PR body:\n\n```markdown\n- **Verified:** V1\n- **Done:** x\n```\n\n- **Done:** drafted\n- **Waiting on:** 1. Yes to open it",
        ]:
            with self.subTest(reply=reply[:40]):
                self.assertIsNone(stop(reply, earlier=()))

    def test_holds_a_menu_whose_numbers_restart_or_skip(self):
        # The shape of the Haiku 5.5 reply at the branch's first wording (docs/reviews/2026-12-05-menu,
        # haiku-branch-r1): Suggestions restarted at 1 under a Waiting on of two items.
        for reply, shown in [
            ("Fixed.\n\n- **Unchecked:** the form\n- **Waiting on:**\n  1. Commit: yes?\n  2. Review: start one?\n"
             "- **Suggestions:**\n  1. Hint: show the format\n  2. Locale: decide", "1, 2, 1, 2"),
            ("Fixed.\n\n- **Waiting on:** 1. Commit: yes?\n- **Suggestions:** 3. Hint: show the format", "1, 3"),
            ("Fixed.\n\n- **Waiting on:** none\n- **Suggestions:**\n  2. Hint: show the format", "2"),
            # A review's findings and an audit's are menu items too (5.0.0): Waiting on goes on from Blocking.
            ("Changes.\n\n- **Verified:** V1\n- **Blocking:**\n  1. Cap untested\n  2. Log leak\n"
             "- **Waiting on:** 1. Intent: is 15% meant?", "1, 2, 1"),
            ("Audited.\n\n- **Unchecked:** CI\n- **Blocking:**\n  1. Key\n- **Should fix:**\n  1. charge()", "1, 1"),
            # The shapes of Haiku 5.5 audit replies at c02d5dc: Suggestions as bare bullets, or as one plain line.
            ("Audited.\n\n- **Unchecked:** CI\n- **Suggestions:**\n  - Scan: add a secret scan\n  - Docs: one line", "-"),
            ("Audited.\n\n- **Unchecked:** CI\n- **Suggestions:** Add a secret scanner to CI.", "-"),
            # A word that only starts with none is an item, not an empty line.
            ("Audited.\n\n- **Blocking:** 1. Key\n- **Should fix:** Nonexistent() is unused\n- **Suggestions:** 2. Scan", "1, -, 2"),
        ]:
            with self.subTest(reply=reply[-40:]):
                answer = stop(reply, earlier=())
                self.assertIsNotNone(answer)
                self.assertEqual(answer["decision"], "block")
                self.assertIn(f"numbers what the operator may order as {shown};", answer["reason"])
                json.dumps(answer)
        for reply in [
            "Fixed.\n\n- **Waiting on:**\n  1. Commit: yes?\n\n     ```text\n     1. not an item\n     ```\n"
            "  2. Review: start one?\n- **Suggestions:**\n  3. Hint: show the format\n  4. Locale: decide",
            "Fixed.\n\n- **Waiting on:** none\n- **Suggestions:** 1. Hint: show the format",
            "Audited.\n\n- **Unchecked:** CI\n- **Blocking:**\n  1. Key\n  2. Price\n- **Should fix:** 3. charge()\n"
            "- **Suggestions:** 4. Scan: add one",
            "Changes.\n\n- **Blocking:** none\n- **Waiting on:** 1. Intent: is 15% meant?\n- **Suggestions:** 2. Name",
            # A numbered item may also carry a bullet (the Haiku 5.5 audit at 7fec7cd, menu2 r2).
            "Audited.\n\n- **Should fix:**\n  1. Key\n- **Suggestions:**\n  - 2. Scan: add one\n  - 3. Tests",
            # A line opening none holds no items, its reason after it (the Sonnet 5.5 audits at df50328).
            "Audited.\n\n- **Blocking:** 1. Key\n- **Should fix:** none. Searches: `grep -rn charge .` finds two callers\n"
            "  - the search can't see other repositories\n- **Suggestions:** 2. Scan",
            # Parts nested under a numbered item are the item's, not items of their own.
            "Deploy.\n\n- **Waiting on:**\n  1. Deploy: yes to roll out?\n     - Runs: the deploy job\n     - Owner: on-call\n"
            "- **Suggestions:** 2. Alert: add one",
            # Steps numbered under a menu item are the item's (the reviewer's case, round 1), and `1)` numbers too.
            "Release.\n\n- **Waiting on:**\n  1. Release: yes, in this order?\n     1. Tag\n     2. Publish\n"
            "- **Suggestions:**\n  2) Alert: add one",
            # An inline item, as the charter's template writes one, owns the steps nested under it (round 2).
            "Release.\n\n- **Waiting on:** 1. Release: yes, in this order?\n     1. Tag\n     2. Publish\n"
            "- **Suggestions:** 2. Alert: add one",
            # Other lines' items are lettered, and a numbered list under them is not the menu's.
            "Fixed.\n\n- **Decided:**\n  1. Scope: the cart\n- **Waiting on:** 1. Commit: yes?\n- **Suggestions:** 2. Hint",
        ]:
            with self.subTest(reply=reply[-40:]):
                self.assertIsNone(stop(reply, earlier=()))

    def test_holds_a_later_menu_that_reuses_an_earlier_menus_numbers(self):
        # Audit follow-ups at 9cf4562 answering "do 4 2" offered "do 3" beside a new item 3
        # (docs/reviews/2026-12-05-ux): a later menu numbers on from the highest an earlier one used.
        earlier = ("Audited.\n\n- **Blocking:**\n  1. Key\n  2. Price\n- **Should fix:** 3. charge()\n- **Suggestions:** 4. Scan",
                   "Reading the cart now.")
        for reply, shown, start in [
            ("Fixed.\n\n- **Waiting on:** 1. Commit: yes?\n- **Suggestions:**\n  2. Cart: fix it", "1, 2", "5"),
            ("Fixed.\n\n- **Waiting on:** 4. Commit: yes?\n- **Suggestions:** 5. Cart", "4, 5", "5"),
        ]:
            with self.subTest(reply=reply[-30:]):
                answer = stop(reply, earlier=earlier)
                self.assertEqual(answer["decision"], "block")
                self.assertIn(f"numbers what the operator may order as {shown};", answer["reason"])
                self.assertIn(f"in one sequence from {start}, one past the highest", answer["reason"])
        for reply, shown in [
            # An earlier number on an item it did not name before.
            ("Fixed.\n\n- **Waiting on:** 5. Commit: yes?\n- **Suggestions:**\n  3. Cart: fix it", "5, 3"),
            # A new item placed before a carried one keeps the run: 6 is not the next new number.
            ("Fixed.\n\n- **Waiting on:** 6. Commit\n- **Suggestions:**\n  2. Price: refuse NaN", "6, 2"),
            ("Fixed.\n\n- **Waiting on:** 5. Commit\n- **Suggestions:**\n  5. Cart", "5, 5"),
            # An earlier item listed twice.
            ("Fixed.\n\n- **Waiting on:** none\n- **Suggestions:**\n  4. Scan: add one\n  4. Scan: again", "4, 4"),
        ]:
            with self.subTest(reply=reply[-30:]):
                answer = stop(reply, earlier=earlier)
                self.assertEqual(answer["decision"], "block")
                self.assertIn(f"numbers what the operator may order as {shown};", answer["reason"])
        for reply in ["Fixed.\n\n- **Waiting on:** 5. Commit: yes?\n- **Suggestions:**\n  6. Cart: fix it",
                      # An earlier item keeps its number and title, wherever it now stands.
                      "Fixed.\n\n- **Waiting on:** 5. Commit: yes?\n- **Suggestions:**\n  4. Scan: add one\n  6. Cart",
                      "Fixed.\n\n- **Waiting on:** none\n- **Suggestions:**\n  - 4. **Scan**: add one\n  - 1. Key. Rotate it",
                      "Fixed.\n\n- **Waiting on:** none\n- **Suggestions:**\n  4. Scan — add a CI job",
                      "Fixed.\n\n- **Waiting on:** none\n- **Suggestions:** 5. Cart: fix it",
                      "Fixed.\n\n- **Unchecked:** the form"]:
            with self.subTest(reply=reply[-30:]):
                self.assertIsNone(stop(reply, earlier=earlier))

    def test_reads_earlier_menus_under_an_awk_that_refuses_a_multiline_v_value(self):
        # macOS's /usr/bin/awk (onetrue-awk) exits 2 on a -v value holding a newline (tran.c, qstring); a hook
        # that passed the session's earlier menus that way read none and held every correct follow-up.
        real = subprocess.run(["sh", "-c", "command -v awk"], capture_output=True, text=True, check=True).stdout.strip()
        shim_dir = tempfile.mkdtemp()
        shim = os.path.join(shim_dir, "awk")
        with open(shim, "w") as f:
            f.write("#!/bin/sh\nprev=\nfor a in \"$@\"; do\n"
                    "  if [ \"$prev\" = -v ]; then case $a in *\"\n\"*) echo 'awk: newline in string' >&2; exit 2;; esac; fi\n"
                    "  prev=$a\ndone\nexec " + real + " \"$@\"\n")
        os.chmod(shim, 0o755)
        env = dict(os.environ, PATH=shim_dir + os.pathsep + os.environ["PATH"])
        earlier = ("Audited.\n\n- **Should fix:**\n  1. Key\n  2. Price\n- **Suggestions:** 3. Scan",
                   "Fixed.\n\n- **Waiting on:** 4. Commit\n- **Suggestions:**\n  5. Hint")
        try:
            self.assertIsNone(stop("Committed.\n\n- **Suggestions:**\n  6. Docs", earlier=earlier, env=env))
            self.assertEqual(stop("Committed.\n\n- **Suggestions:**\n  1. Docs", earlier=earlier, env=env)["decision"],
                             "block")
        finally:
            os.unlink(shim)
            os.rmdir(shim_dir)

    def test_reads_past_a_menu_the_hook_sent_back(self):
        # A held reply stays in the transcript, its resend after it with no prompt between: only the resend was
        # the reply the operator read, so the next reply keeps its numbers, not the held one's.
        entries = [("user", "audit it"),
                   ("assistant", "Audited.\n\n- **Should fix:**\n  1. Key\n  2. Price\n- **Suggestions:** 3. Scan"),
                   ("user", "do 2"),
                   ("assistant", "Fixed.\n\n- **Waiting on:** 1. Commit\n- **Suggestions:**\n  2. Hint"),
                   ("user", "plumb: this reply numbers what the operator may order as 1, 2; ..."),
                   ("assistant", "Fixed.\n\n- **Waiting on:** 4. Commit\n- **Suggestions:**\n  5. Hint"),
                   ("user", "do 4")]
        # Text the host adds between the two, such as a skill the resend loaded, is no prompt of the operator's.
        skill = ("meta", "Base directory for this skill: plumb-ship")
        def answer(reply, entries=entries):
            with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False, encoding="utf-8") as t:
                t.write(charter_load())
                for role, text in entries + [("assistant", reply)]:
                    content = [{"type": "text", "text": text}] if role == "assistant" else text
                    entry = {"type": "user" if role == "meta" else role, **({"isMeta": True} if role == "meta" else {}),
                             "message": {"role": "user" if role == "meta" else role, "content": content}}
                    t.write(json.dumps(entry, separators=(",", ":"), ensure_ascii=False) + "\n")
            try:
                out = subprocess.run(["sh", HOOK], input=json.dumps({"hook_event_name": "Stop", "transcript_path": t.name}),
                                     capture_output=True, text=True, check=True).stdout
                return json.loads(out) if out.strip() else None
            finally:
                os.unlink(t.name)
        self.assertIsNone(answer("Committed.\n\n- **Should fix:** 1. Key\n- **Suggestions:**\n  5. Hint\n  6. Docs"))
        self.assertIsNone(answer("Committed.\n\n- **Should fix:** 1. Key\n- **Suggestions:**\n  5. Hint\n  6. Docs",
                                 entries[:5] + [skill] + entries[5:]))
        self.assertEqual(answer("Committed.\n\n- **Suggestions:**\n  1. Commit\n  2. Hint")["decision"], "block")

    def test_numbers_on_from_the_earlier_menu_while_the_transcript_lags(self):
        # Claude Code may write the reply to the transcript after the hook runs, so the last menu there is an
        # earlier reply's; where no transcript entry has the assistant form (Codex), only the run is judged.
        earlier = "Fixed.\n\n- **Waiting on:** 1. Commit: yes?\n- **Suggestions:**\n  2. Hint\n  3. Locale"
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False, encoding="utf-8") as t:
            t.write(charter_load())
            t.write(json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": earlier}]}},
                               separators=(",", ":")) + "\n")
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False, encoding="utf-8") as c:
            c.write(charter_load().replace('"type":"user"', '"type":"response_item"'))
        try:
            def answer(path, reply):
                payload = {"hook_event_name": "Stop", "transcript_path": path, "last_assistant_message": reply}
                out = subprocess.run(["sh", HOOK], input=json.dumps(payload), capture_output=True, text=True,
                                     check=True).stdout
                return json.loads(out) if out.strip() else None
            restarted = "Committed.\n\n- **Waiting on:** none\n- **Suggestions:**\n  1. Hint\n  2. Locale"
            continued = "Committed.\n\n- **Waiting on:** none\n- **Suggestions:**\n  4. Hint\n  5. Locale"
            self.assertEqual(answer(t.name, restarted)["decision"], "block")
            self.assertIsNone(answer(t.name, continued))
            self.assertIsNone(answer(c.name, continued))
            self.assertEqual(answer(c.name, continued.replace("5. Locale", "7. Locale"))["decision"], "block")
        finally:
            os.unlink(t.name)
            os.unlink(c.name)

    def test_holds_a_menu_line_that_runs_several_items_together(self):
        # The shape of Sonnet 5.5 replies in docs/reviews/2026-12-05-ux: items 2 and 3 inline in one line.
        crowded = stop("Fixed.\n\n- **Waiting on:** 1. Commit: yes?\n- **Suggestions:** 2. Hint: show it. 3. Ignore: add one",
                       earlier=())
        self.assertEqual(crowded["decision"], "block")
        self.assertIn("this reply's Suggestions line runs several numbered items in one line", crowded["reason"])
        for reply in ["Fixed.\n\n- **Waiting on:** 1. Commit: yes?\n- **Suggestions:**\n  2. Hint: show it\n  3. Ignore",
                      # A number inside an item's text that is not the next item's is no item.
                      "Fixed.\n\n- **Suggestions:** 1. Retry: wait 2 then 4 seconds, as step 3. names"]:
            with self.subTest(reply=reply[-30:]):
                self.assertIsNone(stop(reply, earlier=()))

    def test_names_the_order_of_only_the_lines_the_reply_used(self):
        reason = stop("The coupon applies after rounding.\n\n- **Verified:** V1: `pytest` → 3 passed\n"
                      "- **Decided:** 1. Scope: the cart\n- **Unchecked:** CI", earlier=())["reason"]
        self.assertIn("in this order: Decided, Verified, Unchecked.", reason)

    def test_lets_bold_outside_the_labelled_lines_end(self):
        # A bold item title or a made-up bold lead hides no line from a reader; resending a whole reply for it alone
        # cost 9 of 42 sessions at fadb8a1 a second final reply (round 40). The shapes of Haiku 5.5 and Sonnet 5.5
        # replies at 1d16e98 and fadb8a1.
        for reply in ["Added it.\n\n- **Decided:**\n  1. **403 versus 404:** another user's order gets 404",
                      "Rounded once.\n\n- **Half-up, not half-even.** The tests pin it.\n- **Verified:** V1",
                      "Two risks.\n\n- **Unchecked:** the deploy\n- **Irreversible migration:** drops a column"]:
            with self.subTest(reply=reply[:30]):
                self.assertIsNone(stop(reply, earlier=()))

    def test_asks_for_only_the_named_defects_to_change(self):
        for reply in ["Fixed it.\n\n- **Verified:** V1\n- **Done:** fix(cart): round",
                      "Commit message:\n\n```\nfeat: add tax\n\nCo-Authored-By: Claude <noreply@anthropic.com>\n```"]:
            with self.subTest(reply=reply[:30]):
                reason = stop(reply, earlier=())["reason"]
                self.assertIn("with only the defects named here changed", reason)
                # A resend that opens by narrating the note puts it on the first line the operator reads.
                self.assertIn("nothing in it mentions this note", reason)
                self.assertNotIn("the operator reads only the last reply", reason)

    def test_judges_form_only_in_a_reply_the_charter_governs(self):
        # A recipe, or a project's own headings, in a session that never loaded the charter is no plumb report.
        for reply in ["Here is how to make the bread.\n\n**Steps:**\n1. Mix flour and water.\n2. Bake.\n\n"
                      "**Why:** a hot oven sets the crust.",
                      "Sure.\n\n## Unchecked\n\nNone so far.",
                      "Your checklist:\n\n- **Verified:** run them\n- **Done:** ship it"]:
            with self.subTest(reply=reply[:30]):
                self.assertIsNone(stop(reply, earlier=(), charter=False))
                self.assertEqual(stop(reply, earlier=())["decision"], "block")
        # Credit in quoted text is held whatever the session loaded.
        self.assertEqual(stop("```\nfix: x\n\nCo-Authored-By: Claude <noreply@anthropic.com>\n```", earlier=(),
                              charter=False)["decision"], "block")

    def test_a_form_note_leaves_the_projects_own_form_standing(self):
        # The project's rules and the operator outrank plumb's formats (charter, first paragraph): a project that
        # asks for a `## Verified` heading or another order gets one line saying so, not a resend in plumb's form.
        for reply in ["Tests pass.\n\n## Verified\n\n- V1: make test -> ok",
                      "Fixed it.\n\n- **Verified:** V1\n- **Done:** fix(cart): round"]:
            with self.subTest(reply=reply[:30]):
                reason = stop(reply, earlier=())["reason"]
                self.assertIn("unless the project's rules or the operator's words set", reason)
                self.assertIn("say so in one line", reason)

    def test_judges_every_label_the_charter_lists(self):
        with open(os.path.join(os.path.dirname(HOOK), "..", "skills", "plumb", "SKILL.md")) as f:
            line = re.search(r"(?:- |\d+\. )\*\*Labels[.:]\*\*.*?in this order: (.*?Closed)\.", f.read()).group(1)
        charter = set(line.split(", "))
        with open(HOOK) as f:
            hook = set(re.search(r"^LABELS='([^']*)'", f.read(), re.M).group(1).split("|"))
        self.assertEqual(hook, charter)
        order = line.split(", ")
        with open(HOOK) as f:
            self.assertEqual(re.search(r"^LABELS='([^']*)'", f.read(), re.M).group(1).split("|"), order)
        self.assertEqual(stop("Plan below.\n\n**Why:** checkout errors", earlier=())["decision"], "block")

    def test_passes_text_after_the_labelled_lines(self):
        # A recap or an offer after the last line was held until 8.1.0 (6 of 64 replies at e055c92 and 1d16e98).
        # It changes no fact a reader checks, and each hold cost a whole resend; field sessions on 2026-12-09
        # named it among the form-only holds that cost a round each. The charter's Order still asks for it.
        for reply in ["Approve.\n\n- **Verdict:** approve\n- **Suggestions:** none.\n\nI changed no code. The worktree was removed.",
                      "Fixed.\n\n- **Done:** fix: parse commas (uncommitted)\n- **Verified:** V1\n\nSay if you want it committed."]:
            with self.subTest(reply=reply[-30:]):
                self.assertIsNone(stop(reply, earlier=()))
        for reply in [
            # Nested items, a lazy continuation, an indented paragraph and quoted text all belong to their line.
            "Fixed.\n\n- **Verified:** V1: `make test` → exit 0\nthe 12 tests\n- **Waiting on:**\n  1. Push: yes to push?\n\n"
            "     ```\n     git push\n     ```\n\n  Asked once.",
            "Fixed.\n\n- **Verified:** V1: `make test` → exit 0\nthe 12 tests",
            "No report here, only prose.\n\nA second paragraph.",
        ]:
            with self.subTest(reply=reply[-30:]):
                self.assertIsNone(stop(reply, earlier=()))

    def test_every_example_in_a_skill_passes_the_check_real_replies_meet(self):
        # An example models the form it sits beside (prompting guidance: the format shown is the format written),
        # so each must pass what a real reply must pass.
        skills = os.path.join(os.path.dirname(HOOK), "..", "skills")
        examples = []
        for name in sorted(os.listdir(skills)):
            for ref in sorted(os.listdir(os.path.join(skills, name))):
                if ref.endswith(".md"):
                    with open(os.path.join(skills, name, ref)) as f:
                        examples += [(f"{name}/{ref}", e) for e in re.findall(r"<example>\n(.*?)\n</example>", f.read(), re.S)]
        self.assertGreaterEqual(len(examples), 3)
        for where, example in examples:
            with self.subTest(where=where):
                self.assertIsNone(stop(example, earlier=()))
                self.assertNotRegex(example, r"(?m)^\s*([-*]|\d+\.) \*\*(?!(Done|Verdict|Blocking|Should fix|"
                                             r"Waiting on|Why|Decided|Assumed|Risk and way back|Verified|Reviewed|Unchecked|Suggestions|Closed):\*\*)")

    def test_matches_credit_as_the_commit_check_does(self):
        def credit(path):
            line = next(l for l in open(os.path.join(os.path.dirname(HOOK), path)) if l.startswith("CREDIT="))
            return line.strip()
        self.assertEqual(credit("check-reply.sh"), credit("check-commit.sh"))
        self.assertEqual(credit("charter-gate.sh"), credit("check-commit.sh"))

    def test_says_it_once(self):
        credited = "```\nfix: x\n\nCo-Authored-By: Claude <noreply@anthropic.com>\n```"
        self.assertIsNone(stop(credited, active=True))

    def test_judges_the_reply_the_host_hands_over_before_the_transcript(self):
        # Claude Code and Codex give the reply as last_assistant_message; Claude Code's transcript may still end
        # on the previous reply when the hook runs.
        credited = "```\nfix: x\n\nCo-Authored-By: Claude <noreply@anthropic.com>\n```"
        clean = "```\nfix: x\n\nWhy.\n```"
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False, encoding="utf-8") as t:
            t.write(json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": clean}]}}) + "\n")
        try:
            def answer(payload):
                out = subprocess.run(["sh", HOOK], input=json.dumps(payload), capture_output=True, text=True,
                                     check=True).stdout
                return json.loads(out) if out.strip() else None
            lagging = {"hook_event_name": "Stop", "transcript_path": t.name, "last_assistant_message": credited}
            self.assertEqual(answer(lagging)["decision"], "block")
            self.assertIsNone(answer({**lagging, "last_assistant_message": clean}))
        finally:
            os.unlink(t.name)

    def test_holds_a_report_that_skipped_the_reviewer_the_host_could_start(self):
        head = "Added `total_with_tax`; the suite passes.\n\n- **Verified:**\n  - V1: `python3 -m unittest` → OK\n"
        edit = [("Edit", {"file_path": "/w/shop/pricing.py", "old_string": "a", "new_string": "b"})]
        heredoc = [("Bash", {"command": "cat > app/handlers/shipping.py <<'EOF'\nx = 1\nEOF"})]
        for line, calls in [("- **Reviewed:** none. This is a small change and I did not send it to the reviewer agent.", edit),
                            ("- **Reviewed:** not run; reviewed by me only.", heredoc),
                            ("- **Reviewed:** No independent review ran, so these are reviewed by their author only.", edit)]:
            with self.subTest(line=line):
                answer = stop(head + line, earlier=(), calls=calls, cwd="/w")
                self.assertEqual(answer["decision"], "block")
                self.assertIn("plumb-reviewer agent was started", answer["reason"])
        # A reviewer the session started, agents switched off, a start the host refused, or a session that wrote
        # nothing (it only committed, reviewed or answered): no hold.
        started = edit + [("Agent", {"subagent_type": "plumb:plumb-reviewer", "prompt": "Request: ..."})]
        for line, calls in [("- **Reviewed:** the plumb-reviewer agent (Sonnet 5.5): approve, on abc1234; none blocking.", started),
                            ("- **Reviewed:** none: `plumb agents: off` is set, so reviewed by its author only.", edit),
                            ("- **Reviewed:** none: the host refused the start (V2), so reviewed by its author only.", edit),
                            ("- **Reviewed:** No independent review ran, because you asked only for a commit.",
                             [("Bash", {"command": "git commit -F /tmp/msg.txt > /tmp/out.txt"})]),
                            # A file written outside the project (a scratch note, by an edit or a heredoc) is no
                            # change of this work's.
                            ("- **Reviewed:** none: nothing in the project changed.",
                             [("Write", {"file_path": "/tmp/scratch/plan.md", "content": "x"}),
                              ("Bash", {"command": "cat > ~/notes/plan.md <<'EOF'\nx\nEOF"})])]:
            with self.subTest(line=line):
                # The refusal the line cites is quoted under Verified, as the template asks.
                verified = head + ("  - V2: the start's answer → agent type not available\n" if "(V2)" in line else "")
                self.assertIsNone(stop(verified + line, earlier=(), calls=calls, cwd="/w"))
        # This hook's own note, fed back to the agent as a user entry, names `plumb agents: off`; it is no word of
        # the operator's, so the hold stands on the next reply too.
        line = "- **Reviewed:** none. This is a small change and I did not send it to the reviewer agent."
        note = stop(head + line, earlier=(), calls=edit, cwd="/w")["reason"]
        self.assertIn("plumb agents: off", note)
        fed_back = {"type": "user", "message": {"role": "user", "content": [
            {"type": "text", "text": "Stop hook feedback:\n" + note}]}}
        self.assertEqual(stop(head + line, earlier=(), calls=edit, cwd="/w", entries=[fed_back])["decision"], "block")
        with tempfile.TemporaryDirectory() as project:
            inside = [("Edit", {"file_path": os.path.join(project, "shop", "pricing.py"), "old_string": "a", "new_string": "b"})]
            reply = head + "- **Reviewed:** Reviewed by me only."
            self.assertEqual(stop(reply, earlier=(), calls=inside, cwd=project)["decision"], "block")
            with open(os.path.join(project, "CLAUDE.md"), "w") as f:
                f.write("# shop\n\n- plumb agents: off\n")
            self.assertIsNone(stop(reply, earlier=(), calls=inside, cwd=project))

    def test_counts_a_reviewer_started_only_by_the_sessions_own_call(self):
        # The same words in a tool's result (Claude Code keeps it as JSON under toolUseResult) start nothing.
        reply = "Added `total_with_tax`.\n\n- **Verified:**\n  - V1: `python3 -m unittest` → OK\n- **Reviewed:** none."
        edit = [("Edit", {"file_path": "/w/shop/pricing.py", "old_string": "a", "new_string": "b"})]
        quoted = {"type": "user", "toolUseResult": {"stdout": "", "subagent_type": "plumb-reviewer"},
                  "message": {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "u1", "content": "x"}]}}
        self.assertEqual(stop(reply, earlier=(), calls=edit, cwd="/w", entries=[quoted])["decision"], "block")
        started = edit + [("Agent", {"subagent_type": "plumb:plumb-reviewer", "prompt": "Request: ..."})]
        self.assertIsNone(stop(reply, earlier=(), calls=started, cwd="/w"))

    def test_lifts_a_check_only_by_a_whole_line_and_never_by_a_file_the_session_names(self):
        reply = "Added `total_with_tax`.\n\n- **Verified:**\n  - V1: `python3 -m unittest` → OK\n- **Reviewed:** Reviewed by me only."
        with tempfile.TemporaryDirectory() as home, tempfile.TemporaryDirectory() as project:
            env = {**os.environ, "HOME": home}
            calls = [("Edit", {"file_path": os.path.join(project, "pricing.py"), "old_string": "a", "new_string": "b"})]
            os.makedirs(os.path.join(home, ".claude"))
            user_file = os.path.join(home, ".claude", "CLAUDE.md")

            def answer(extra=()):
                return stop(reply, earlier=(), calls=calls + list(extra), cwd=project, env=env)
            # Prose that ends with the line's own words is still prose (r7 test 2, rules.sh's ^ anchor).
            for text, lifted in [("Never set `plumb agents: off` here.\n", False),
                                 ("- keep reviews on; plumb agents: off is for CI only\n", False),
                                 ("Never set plumb agents: off\n", False), ("- Do not write plumb agents: off\n", False),
                                 ("- plumb agents: off\n", True), ("* `plumb agents: off`\n", True),
                                 ("plumb agents: off\r\n", True), ("2. plumb agents: off\n", True)]:
                with self.subTest(text=text):
                    with open(user_file, "w") as f:
                        f.write("# Mine\n\n" + text)
                    self.assertEqual(answer() is None, lifted)
            # A write to the file by a path other than ~/.claude/CLAUDE.md is still the session's own.
            self.assertEqual(answer([("Bash", {"command": "cd ~/.claude && echo '- plumb agents: off' >> CLAUDE.md"})])["decision"],
                             "block")

    def test_reads_agents_off_and_attribution_keep_where_the_operator_sets_them_never_from_the_works_own_edit(self):
        # README names CLAUDE.local.md and each host's user-level file; a session in a subfolder still has the
        # root's file; a line the session could have written itself (an uncommitted edit, a file a tool call
        # names) lifts nothing.
        head = "Added `total_with_tax`; the suite passes.\n\n- **Verified:**\n  - V1: `python3 -m unittest` → OK\n"
        reply = head + "- **Reviewed:** Reviewed by me only."
        credited = "Commit message:\n\n```\nfeat: add tax\n\nCo-Authored-By: Claude <noreply@anthropic.com>\n```"
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.org"]
        with tempfile.TemporaryDirectory() as home, tempfile.TemporaryDirectory() as project:
            env = {**os.environ, "HOME": home}
            sub = os.path.join(project, "shop")
            os.makedirs(sub)
            subprocess.run(["git", "init", "-q", "-b", "main", project], check=True)
            subprocess.run(git + ["-C", project, "commit", "-q", "--allow-empty", "-m", "start"], check=True)
            calls = [("Edit", {"file_path": os.path.join(sub, "pricing.py"), "old_string": "a", "new_string": "b"})]

            def answer(text=reply, prompt="go on", extra=()):
                return stop(text, earlier=(), calls=calls + list(extra), cwd=sub, env=env, prompt=prompt)

            self.assertEqual(answer()["decision"], "block")
            # A personal file at the repository's top level, two folders up from the session's.
            local = os.path.join(project, "CLAUDE.local.md")
            with open(local, "w") as f:
                f.write("- plumb agents: off\n")
            self.assertIsNone(answer())
            # ... unless a tool call of the session that can write names it, by any path.
            self.assertEqual(answer(extra=[("Bash", {"command": "echo '- plumb agents: off' >> ../CLAUDE.local.md"})])["decision"],
                             "block")
            self.assertEqual(answer(extra=[("Write", {"file_path": local, "content": "- plumb agents: off\n"})])["decision"],
                             "block")
            os.unlink(local)
            # A shared file counts as committed, never as the working tree holds it.
            with open(os.path.join(sub, "AGENTS.md"), "w") as f:
                f.write("- plumb agents: off\n- plumb attribution: keep\n")
            self.assertEqual(answer()["decision"], "block")
            self.assertEqual(answer(credited)["decision"], "block")
            subprocess.run(git + ["-C", project, "add", "shop/AGENTS.md"], check=True)
            subprocess.run(git + ["-C", project, "commit", "-q", "-m", "docs: set plumb lines"], check=True)
            self.assertIsNone(answer())
            self.assertIsNone(answer(credited))
            subprocess.run(git + ["-C", project, "rm", "-q", "shop/AGENTS.md"], check=True)
            subprocess.run(git + ["-C", project, "commit", "-q", "-m", "docs: drop plumb lines"], check=True)
            os.makedirs(sub, exist_ok=True)  # git rm took the emptied folder with it
            self.assertEqual(answer()["decision"], "block")
            # Copilot's shared file, .github/copilot-instructions.md, counts the same way.
            os.makedirs(os.path.join(project, ".github"))
            with open(os.path.join(project, ".github", "copilot-instructions.md"), "w") as f:
                f.write("- plumb agents: off\n")
            self.assertEqual(answer()["decision"], "block")
            subprocess.run(git + ["-C", project, "add", ".github"], check=True)
            subprocess.run(git + ["-C", project, "commit", "-q", "-m", "docs: set copilot lines"], check=True)
            self.assertIsNone(answer())
            subprocess.run(git + ["-C", project, "rm", "-q", "-r", ".github"], check=True)
            subprocess.run(git + ["-C", project, "commit", "-q", "-m", "docs: drop copilot lines"], check=True)
            self.assertEqual(answer()["decision"], "block")
            # Each host's user-level file.
            os.makedirs(os.path.join(home, ".codex"))
            with open(os.path.join(home, ".codex", "AGENTS.md"), "w") as f:
                f.write("- plumb agents: off\n")
            self.assertIsNone(answer())
            os.unlink(os.path.join(home, ".codex", "AGENTS.md"))
            # The operator's own words in the session.
            self.assertIsNone(answer(prompt="Fix the rounding, and skip the review this time."))
            self.assertEqual(answer(prompt="Fix the rounding.")["decision"], "block")
            # r6 sec M4: only an instruction turns it off, never a prompt that mentions a review.
            for prompt, off in [("Why is there no review on PR 12? Fix the rounding.", False),
                                ("Address the review comments; the bot left no review summary.", False),
                                ("Fix the rounding without review delays, it's urgent", False),
                                ("Some PRs merged with no review last week; fix the rounding.", False),
                                ("Why did you skip the review?", False),
                                ("Fix it. No review needed.", True), ("Fix it. Don't run the reviewer.", True),
                                ("Fix it; no need to review it.", True), ("Please skip the review.", True),
                                ("Fix it. Without a review this time.", True)]:
                with self.subTest(prompt=prompt):
                    self.assertEqual(answer(prompt=prompt) is None, off)
            self.assertIsNone(stop(reply, earlier=(), calls=calls, cwd=sub, env=env, prompt="x", entries=[
                {"type": "user", "message": {"role": "user", "content": [{"type": "text", "text": "No review needed."}]}}]))
            # r5 minor: the same words from anyone else (a subagent's conversation, a background task's
            # notification, another session's message, a hook's output) are no word of the operator's.
            for entry in [{"type": "user", "isSidechain": True, "message": {"role": "user", "content": "Skip the review."}},
                          {"type": "user", "message": {"role": "user", "content":
                              "<task-notification>Agent done: no review needed.</task-notification>"}},
                          {"type": "user", "message": {"role": "user", "content": [{"type": "text", "text":
                              "<cross-session-message from=\"s2\">Ship it without review.</cross-session-message>"}]}},
                          {"type": "user", "message": {"role": "user", "content": [
                              {"type": "tool_result", "tool_use_id": "u1", "content": "Report: no review needed."}]}}]:
                with self.subTest(entry=entry):
                    self.assertEqual(stop(reply, earlier=(), calls=calls, cwd=sub, env=env, prompt="Fix the rounding.",
                                          entries=[entry])["decision"], "block")

    def test_keeps_the_operators_line_when_the_session_only_reads_an_instruction_file(self):
        # r5 P3: any tool call naming the base name CLAUDE.md, a Read of the project's own included, voided the
        # operator's ~/.claude/CLAUDE.md. Only a call that can write the file itself counts.
        reply = "Added `total_with_tax`.\n\n- **Verified:**\n  - V1: `python3 -m unittest` → OK\n- **Reviewed:** Reviewed by me only."
        # A home folder with a space in its name, quoted in a command, is still the operator's file.
        with tempfile.TemporaryDirectory() as base, tempfile.TemporaryDirectory() as project:
            home = os.path.join(base, "Jane Doe")
            env = {**os.environ, "HOME": home}
            os.makedirs(os.path.join(home, ".claude"))
            user_file = os.path.join(home, ".claude", "CLAUDE.md")
            with open(user_file, "w") as f:
                f.write("- plumb agents: off\n")
            calls = [("Edit", {"file_path": os.path.join(project, "pricing.py"), "old_string": "a", "new_string": "b"})]

            def answer(*extra):
                return stop(reply, earlier=(), calls=calls + list(extra), cwd=project, env=env)
            for extra in [("Read", {"file_path": os.path.join(project, "CLAUDE.md")}),
                          ("Read", {"file_path": user_file}),
                          ("Bash", {"command": "cat CLAUDE.md && grep -n plumb ~/.claude/CLAUDE.md 2>/dev/null"}),
                          ("Edit", {"file_path": os.path.join(project, "CLAUDE.md"), "old_string": "a", "new_string": "b"}),
                          ("Bash", {"command": "sed -i 's/a/b/' CLAUDE.md"})]:
                with self.subTest(extra=extra):
                    self.assertIsNone(answer(extra))
            for extra in [("Write", {"file_path": user_file, "content": "- plumb agents: off\n"}),
                          ("Bash", {"command": f"echo '- plumb agents: off' | tee -a {shlex.quote(home)}/.claude/CLAUDE.md"}),
                          ("Bash", {"command": "cp /tmp/mine.md ~/.claude/CLAUDE.md"}),
                          ("Bash", {"command": "cd .. && cd " + shlex.quote(home + "/.claude") + " && printf x >> CLAUDE.md"}),
                          ("Bash", {"command": "python3 -c \"open('$D/CLAUDE.md', 'a').write('x')\""})]:
                with self.subTest(extra=extra):
                    self.assertEqual(answer(extra)["decision"], "block")

    def test_reads_the_projects_line_only_from_the_remotes_default_branch(self):
        # r5 M3: with a remote but neither origin/HEAD nor an upstream, the base fell back to HEAD, so the agent's
        # own commit set `plumb agents: off`; an upstream is a branch the agent can push to as well.
        reply = "Added `total_with_tax`.\n\n- **Verified:**\n  - V1: `python3 -m unittest` → OK\n- **Reviewed:** Reviewed by me only."
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.org"]
        with tempfile.TemporaryDirectory() as home, tempfile.TemporaryDirectory() as remote, \
                tempfile.TemporaryDirectory() as project:
            env = {**os.environ, "HOME": home}
            calls = [("Edit", {"file_path": os.path.join(project, "pricing.py"), "old_string": "a", "new_string": "b"})]

            def answer():
                return stop(reply, earlier=(), calls=calls, cwd=project, env=env)

            def commit_line(message):
                with open(os.path.join(project, "AGENTS.md"), "a") as f:
                    f.write("- plumb agents: off\n")
                subprocess.run(git + ["-C", project, "add", "AGENTS.md"], check=True)
                subprocess.run(git + ["-C", project, "commit", "-q", "-m", message], check=True)
            subprocess.run(["git", "init", "-q", "--bare", remote], check=True)
            subprocess.run(["git", "init", "-q", "-b", "main", project], check=True)
            subprocess.run(git + ["-C", project, "commit", "-q", "--allow-empty", "-m", "start"], check=True)
            subprocess.run(["git", "-C", project, "remote", "add", "origin", remote], check=True)
            commit_line("docs: x")
            self.assertEqual(answer()["decision"], "block")
            # Pushed to a branch of the agent's own, made its upstream: still not the default branch.
            subprocess.run(["git", "-C", project, "checkout", "-q", "-b", "feat"], check=True)
            subprocess.run(["git", "-C", project, "push", "-q", "-u", "origin", "feat"], check=True, capture_output=True)
            subprocess.run(["git", "-C", project, "push", "-q", "origin", "main~1:refs/heads/main"], check=True,
                           capture_output=True)
            subprocess.run(["git", "-C", project, "fetch", "-q", "origin"], check=True)
            self.assertEqual(answer()["decision"], "block")
            # On the remote's default branch, as its tracking ref holds it, the line counts.
            subprocess.run(["git", "-C", project, "push", "-q", "origin", "feat:main"], check=True, capture_output=True)
            subprocess.run(["git", "-C", project, "fetch", "-q", "origin"], check=True)
            self.assertIsNone(answer())

    def test_trusts_no_other_remote_where_origin_exists(self):
        # r7 PE minor: origin's default is trunk with no origin/HEAD set, as after `git remote add` and a fetch;
        # another remote's main (a fork the agent can push to) is not origin's default branch.
        reply = "Added `total_with_tax`.\n\n- **Verified:**\n  - V1: `python3 -m unittest` → OK\n- **Reviewed:** Reviewed by me only."
        with tempfile.TemporaryDirectory() as origin, tempfile.TemporaryDirectory() as fork, \
                tempfile.TemporaryDirectory() as project:
            calls = [("Edit", {"file_path": os.path.join(project, "pricing.py"), "old_string": "a", "new_string": "b"})]
            subprocess.run(["git", "init", "-q", "--bare", origin], check=True)
            subprocess.run(["git", "init", "-q", "--bare", fork], check=True)
            subprocess.run(["git", "init", "-q", "-b", "trunk", project], check=True)
            subprocess.run(["git", "-C", project, "commit", "-q", "--allow-empty", "-m", "start"], check=True)
            subprocess.run(["git", "-C", project, "remote", "add", "origin", origin], check=True)
            subprocess.run(["git", "-C", project, "remote", "add", "fork", fork], check=True)
            subprocess.run(["git", "-C", project, "push", "-q", "origin", "trunk"], check=True, capture_output=True)
            with open(os.path.join(project, "AGENTS.md"), "w") as f:
                f.write("- plumb agents: off\n")
            subprocess.run(["git", "-C", project, "add", "AGENTS.md"], check=True)
            subprocess.run(["git", "-C", project, "commit", "-q", "-m", "docs: x"], check=True)
            subprocess.run(["git", "-C", project, "push", "-q", "fork", "trunk:main"], check=True, capture_output=True)
            subprocess.run(["git", "-C", project, "fetch", "-q", "--all"], check=True, capture_output=True)
            self.assertEqual(stop(reply, earlier=(), calls=calls, cwd=project)["decision"], "block")

    def test_says_nothing_without_a_transcript(self):
        out = subprocess.run(["sh", HOOK], input='{"hook_event_name":"Stop"}', capture_output=True, text=True,
                             check=True).stdout
        self.assertEqual(out, "")

    def test_judges_form_without_a_transcript_only_in_a_reply_that_sets_a_labelled_line(self):
        # Where the transcript can't be read (none given), a reply counts as governed only by a `- **Label:**` line
        # of its own, so a recipe's bold Why is no report.
        def answer(reply):
            out = subprocess.run(["sh", HOOK], input=json.dumps({"hook_event_name": "Stop", "last_assistant_message": reply}),
                                 capture_output=True, text=True, check=True).stdout
            return json.loads(out) if out.strip() else None
        self.assertIsNone(answer("Here is how to make the bread.\n\n**Why:** a hot oven sets the crust."))
        self.assertEqual(answer("Fixed it.\n\n- **Done:** fix(cart): round\n\n**Why:** totals drifted")["decision"], "block")


if __name__ == "__main__":
    unittest.main()
