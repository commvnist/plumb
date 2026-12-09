"""Tests for plumb/hooks/user-prompt.sh. Run: python3 scripts/test_user_prompt.py"""

import json
import os
import subprocess
import tempfile
import re
import unittest

import hooktest

hooktest.isolate()

HOOKS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "plumb", "hooks")
CHARTER = os.path.join(HOOKS, "..", "skills", "plumb", "SKILL.md")


def prompt(entries, transcript=True):
    """What the hook gives on a prompt, in a session whose transcript holds these texts as entries."""
    with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as t:
        for text in entries:
            t.write(json.dumps({"type": "user", "message": {"content": [{"type": "text", "text": text}]}},
                               separators=(",", ":")) + "\n")
    try:
        payload = {"hook_event_name": "UserPromptSubmit", "prompt": "go on"}
        if transcript:
            payload["transcript_path"] = t.name
        return subprocess.run(["sh", os.path.join(HOOKS, "user-prompt.sh")], input=json.dumps(payload),
                              capture_output=True, text=True, check=True).stdout
    finally:
        os.unlink(t.name)


class UserPrompt(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(HOOKS, "user-prompt.md")) as f:
            self.line = f.read()
        with open(CHARTER) as f:
            self.charter = f.read().split("\n---\n", 1)[1]

    def test_reminds_only_while_the_charter_isnt_in_context(self):
        self.assertEqual(prompt(["fix the bug"]), self.line)
        self.assertEqual(prompt(["fix the bug", self.charter, "a background agent reports back"]), "")

    def test_reminds_again_after_a_compaction(self):
        boundary = {"type": "system", "subtype": "compact_boundary"}
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as t:
            t.write(json.dumps({"type": "user", "message": {"content": [{"type": "text", "text": self.charter}]}},
                               separators=(",", ":")) + "\n" + json.dumps(boundary, separators=(",", ":")) + "\n")
        try:
            out = subprocess.run(["sh", os.path.join(HOOKS, "user-prompt.sh")],
                                 input=json.dumps({"transcript_path": t.name}), capture_output=True, text=True,
                                 check=True).stdout
        finally:
            os.unlink(t.name)
        self.assertEqual(out, self.line)

    def test_reminds_every_time_without_a_transcript(self):
        self.assertEqual(prompt([self.charter], transcript=False), self.line)

    def test_gives_the_menu_numbers_the_operator_read_and_the_next_new_one(self):
        # After a compaction the agent no longer holds the reply that gave "do 3" its meaning, and Sonnet 5.5
        # restarted its later menus at 1 in 10 of 12 follow-ups (docs/reviews/2026-12-05-ux).
        entries = [("user", self.charter), ("user", "audit it"),
                   ("assistant", "Audited.\n\n- **Should fix:**\n  1. Key: rotate it\n  2. Price. Refuse NaN\n"
                                 "- **Suggestions:** 3. Scan"),
                   ("user", "do 2"),
                   # Sent back by the end-of-turn check, then resent: only the resend was read.
                   ("assistant", "Fixed.\n\n- **Waiting on:** 1. Commit\n- **Suggestions:**\n  2. Hint"),
                   ("user", "plumb: this reply numbers what the operator may order as 1, 2; ..."),
                   ("assistant", "Fixed.\n\n- **Waiting on:** 4. Commit: yes?\n- **Suggestions:**\n  5. Hint"),
                   ("user", "do 4")]
        out = session(entries)
        self.assertEqual(out, "plumb: this session's open menu items: 1 Key; 2 Price; 3 Scan; 4 Commit; 5 Hint. "
                              "A number the operator sends names that item; a closed item stays closed unless the "
                              "operator reopens it. In the next reply's menu an item listed keeps its number and "
                              "title, and the first new item is 6, not 1.\n")
        # The end-of-turn check reads the same menus: a reply numbered as the line says passes it, one restarted at
        # 1 is sent back.
        nxt = int(re.search(r"first new item is (\d+),", out).group(1))
        self.assertIsNone(stop(entries, f"Committed.\n\n- **Suggestions:**\n  5. Hint\n  {nxt}. Docs"))
        self.assertEqual(stop(entries, "Committed.\n\n- **Suggestions:**\n  1. Docs")["decision"], "block")

    def test_names_a_number_by_the_title_the_operator_read_last(self):
        # A clash that got past the end-of-turn check (a host that ran none) leaves a number with two titles; the
        # operator's "do 1" answers the menu read last, and the end-of-turn check judges against that title too.
        entries = [("user", self.charter), ("assistant", "Fixed.\n\n- **Waiting on:** 1. Commit"),
                   ("user", "do 1"), ("assistant", "Committed.\n\n- **Waiting on:** 1. Push"), ("user", "hm")]
        self.assertIn("items: 1 Push. ", session(entries))
        self.assertIsNone(stop(entries, "Still waiting.\n\n- **Waiting on:** 1. Push: yes?"))

    def test_gives_each_title_whole_as_the_end_of_turn_check_compares_it(self):
        # A title the line shows is one a later reply can relist as shown and pass the end-of-turn check: after a
        # compaction the line is the agent's only copy of it.
        entries = [("user", self.charter),
                   ("assistant", "Audited.\n\n- **Should fix:**\n  1. `parse_price` accepts _any_ text. Refuse it\n"
                                 "  2. No test covers the input checks, so the suite passes. Add them\n"
                                 '  3. Refuse "NaN" in C:\\prices: do it'),
                   ("user", "do 1")]
        out = session(entries)
        shown = ("1 parse_price accepts any text", "2 No test covers the input checks, so the suite passes",
                 '3 Refuse "NaN" in C:\\prices')
        self.assertIn("items: " + "; ".join(shown) + ". ", out)
        relisted = "".join(f"\n  {t.split(' ', 1)[0]}. {t.split(' ', 1)[1]}: still open" for t in shown)
        self.assertIsNone(stop(entries, "Fixed.\n\n- **Suggestions:**" + relisted + "\n  4. Docs"))

    def test_names_at_most_the_twenty_highest_numbers(self):
        # Each prompt pays for the line, so a long session's line stops growing: the highest number and the next
        # new one are still given, with how many lower items are left out.
        menu = "".join(f"\n  {k}. Item {k}" for k in range(1, 26))
        out = session([("user", self.charter), ("assistant", "Audited.\n\n- **Suggestions:**" + menu)])
        self.assertIn("items: 5 lower ones not listed; 6 Item 6; ", out)
        self.assertIn("; 25 Item 25. ", out)
        self.assertIn("the first new item is 26, not 1.", out)

    def test_counts_only_the_lower_items_it_leaves_out(self):
        menu = "".join(f"\n  {k}. Item {k}" for k in list(range(1, 4)) + list(range(8, 30)))
        out = session([("user", self.charter), ("assistant", "Audited.\n\n- **Suggestions:**" + menu)])
        self.assertIn("items: 5 lower ones not listed; 10 Item 10; ", out)

    def test_numbers_new_items_past_the_highest_when_an_earlier_item_is_listed_last(self):
        entries = [("user", self.charter),
                   ("assistant", "Audited.\n\n- **Should fix:**\n  1. Key: rotate it\n  2. Price: refuse NaN\n  3. Scan"),
                   ("user", "do 1"),
                   ("assistant", "Rotated.\n\n- **Waiting on:** 4. Push: yes?\n- **Suggestions:**\n  2. Price: refuse NaN"),
                   ("user", "yes")]
        self.assertIn("the first new item is 5, not 1.", session(entries))

    def test_leaves_out_each_item_a_reply_closed_and_keeps_its_number_used(self):
        # Field sessions reached item 35 with most items long done and no way to retire one (2026-12-09): an item
        # listed under Closed leaves the line, and its number is never given again.
        entries = [("user", self.charter),
                   ("assistant", "Audited.\n\n- **Should fix:**\n  1. Key: rotate it\n  2. Price: refuse NaN\n  3. Scan"),
                   ("user", "do 1, drop 3"),
                   ("assistant", "Rotated.\n\n- **Waiting on:** 4. Push: yes?\n- **Closed:**\n  1. Key: rotated, V1\n"
                                 "  3. Scan: dropped by the operator"),
                   ("user", "yes")]
        out = session(entries)
        self.assertIn("items: 2 Price; 4 Push (2 closed). ", out)
        self.assertIn("the first new item is 5, not 1.", out)
        # A reply that closes an item under a changed title is sent back, as one that relists it so is.
        self.assertEqual(stop(entries, "Pushed.\n\n- **Closed:**\n  4. Pushed it")["decision"], "block")
        self.assertIsNone(stop(entries, "Pushed.\n\n- **Closed:**\n  4. Push: done, pushed"))

    def test_gives_the_menu_line_after_the_reminder_once_a_compaction_drops_the_charter(self):
        entries = [("user", self.charter), ("assistant", "Fixed.\n\n- **Waiting on:** 1. Commit"),
                   ("system", None), ("user", "do 1")]
        out = session(entries)
        self.assertTrue(out.startswith(self.line))
        self.assertIn("items: 1 Commit. ", out[len(self.line):])

    def test_says_nothing_of_menus_where_none_was_given_or_the_layout_is_not_claude_codes(self):
        self.assertEqual(session([("user", self.charter), ("assistant", "The parser splits on commas.")]), "")
        # Codex writes its own layout, with no "type":"assistant" entry.
        self.assertEqual(session([("user", self.charter), ("codex", "- **Waiting on:** 1. Commit")]), "")


def session(entries, event="UserPromptSubmit"):
    """The hook's output on a prompt, in a session whose transcript holds these (role, text) entries as Claude
    Code writes them; role "system" is a compaction's boundary and "codex" an entry in another layout."""
    with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False, encoding="utf-8") as t:
        for role, text in entries:
            if role == "system":
                entry = {"type": "system", "subtype": "compact_boundary"}
            elif role == "codex":
                entry = {"type": "response_item", "payload": {"role": "assistant", "content": text}}
            elif role == "assistant":
                entry = {"type": "assistant", "message": {"role": "assistant", "content": [{"type": "text", "text": text}]}}
            else:
                entry = {"type": "user", "message": {"role": "user", "content": [{"type": "text", "text": text}]}}
            t.write(json.dumps(entry, separators=(",", ":"), ensure_ascii=False) + "\n")
    try:
        hook = "user-prompt.sh" if event == "UserPromptSubmit" else "check-reply.sh"
        return subprocess.run(["sh", os.path.join(HOOKS, hook)],
                              input=json.dumps({"hook_event_name": event, "transcript_path": t.name}),
                              capture_output=True, text=True, check=True).stdout
    finally:
        os.unlink(t.name)


def stop(entries, reply):
    """The end-of-turn check's answer to `reply`, ending the session these entries hold."""
    out = session(entries + [("assistant", reply)], event="Stop")
    return json.loads(out) if out.strip() else None


if __name__ == "__main__":
    unittest.main()
