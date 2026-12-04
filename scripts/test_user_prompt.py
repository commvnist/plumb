"""Tests for plumb/hooks/user-prompt.sh. Run: python3 scripts/test_user_prompt.py"""

import json
import os
import subprocess
import tempfile
import unittest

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


if __name__ == "__main__":
    unittest.main()
