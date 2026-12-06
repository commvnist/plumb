"""Tests for plumb/hooks/after-push.sh. Run: python3 scripts/test_after_push.py"""

import json
import os
import subprocess
import tempfile
import unittest

import hooktest

hooktest.isolate()

HOOK = os.path.join(os.path.dirname(__file__), "..", "plumb", "hooks", "after-push.sh")
REMINDER = "charter rule 19"


def run(command, transcript_lines=(), output=" * [new branch]      HEAD -> main", copilot=False, transcript=True, stderr=None):
    with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as t:
        for line in transcript_lines:
            t.write(json.dumps(line, separators=(",", ":")) + "\n")
    try:
        payload = {"hook_event_name": "PostToolUse", "tool_name": "Bash", "tool_input": {"command": command}}
        if copilot and output is not None:
            # Copilot CLI's documented input for Claude-format hooks reports the output as tool_result's.
            payload["tool_result"] = {"result_type": "success", "text_result_for_llm": output}
        elif output is not None or stderr is not None:
            payload["tool_response"] = {"stdout": output or "", "stderr": stderr or ""}
        if transcript:
            payload["transcript_path"] = t.name
        env = {k: v for k, v in os.environ.items() if k != "COPILOT_PLUGIN_ROOT"}
        if copilot:
            env["COPILOT_PLUGIN_ROOT"] = "/plugin"
        return subprocess.run(["sh", HOOK], input=json.dumps(payload), capture_output=True,
                              text=True, check=True, env=env).stdout
    finally:
        os.unlink(t.name)


def said(out):
    return json.loads(out)["hookSpecificOutput"]["additionalContext"] if out else ""


class AfterPush(unittest.TestCase):
    def test_a_dry_run_sends_nothing_and_is_not_reminded(self):
        for command in ("git push --dry-run -u origin feat/tax", "git push -n origin feat/tax", "(cd svc && git push -n)"):
            with self.subTest(command=command):
                self.assertEqual(run(command, stderr=" * [new branch]      feat/tax -> feat/tax", output=""), "")
        # A message naming the flag is not the flag.
        self.assertIn(REMINDER, said(run("git commit -m 'note --dry-run' && git push -u origin feat/tax")))

    def test_reminds_after_work_leaves_and_not_otherwise(self):
        cases = [
            ("git push -u origin fix/tax", " * [new branch]      fix/tax -> fix/tax", True),
            ("cd svc && git -C . push", "Everything up-to-date", True),
            # r7 PE 1: a push word followed directly by ) ; & | or >.
            ("(cd svc && git push)", "Everything up-to-date", True),
            ("git push;echo done", "Everything up-to-date", True),
            ("git push|cat", "Everything up-to-date", True),
            ("git push", "fatal: expected 'acknowledgments', received 'packfile'\n"
                         "warning: push negotiation failed; proceeding anyway with push\n"
                         " * [new branch]      HEAD -> main", True),
            ('gh pr create --title "fix: tax" --body "Rounds tax."', "https://github.com/o/r/pull/4", True),
            ("git push origin main", " ! [rejected]        main -> main (fetch first)\n"
                                     "error: failed to push some refs", False),
            ("git push", "fatal: could not read Username", False),
            ("git status", "", False),
            ("git commit -m 'docs: explain git push'", "", False),
            ("gh pr view 4", "", False),
        ]
        for command, output, reminded in cases:
            with self.subTest(command=command):
                self.assertEqual(REMINDER in said(run(command, output=output)), reminded)

    def test_said_once_until_a_compaction(self):
        first = said(run("git push"))
        self.assertIn(REMINDER, first)
        before = [{"message": {"content": [first]}}]
        self.assertEqual(run("git push", before), "")
        boundary = {"type": "system", "subtype": "compact_boundary"}
        self.assertIn(REMINDER, said(run("git push", before + [boundary])))
        quoted = {"type": "user", "message": {"content": [{"type": "tool_result", "content": "The conversation was just " "compacted, so"}]}}
        self.assertEqual(run("git push", before + [quoted]), "")

    def test_says_nothing_without_a_transcript(self):
        # Without one there is no way to say it only once, and a reminder on every push is noise.
        self.assertEqual(run("git push", transcript=False), "")

    def test_a_push_reported_on_stderr_is_reminded(self):
        # Git writes push progress to stderr; a tool may report it in a field of its own.
        out = run("git push", output=None, stderr=" * [new branch]      HEAD -> main")
        self.assertIn(REMINDER, said(out))

    def test_a_tool_that_reports_no_output_is_reminded(self):
        self.assertIn(REMINDER, said(run("git push", output=None)))

    def test_answers_in_the_shape_each_tool_reads(self):
        self.assertIn(REMINDER, json.loads(run("git push", copilot=True))["additionalContext"])

    def test_a_rejected_push_on_copilot_is_not_reminded(self):
        self.assertEqual(run("git push", output=" ! [rejected]        main -> main (fetch first)", copilot=True), "")


if __name__ == "__main__":
    unittest.main()
