"""Tests for plumb/hooks/charter-gate.sh. Run: python3 scripts/test_charter_gate.py"""

import json
import os
import shlex
import subprocess
import tempfile
import time
import unittest

import hooktest

hooktest.isolate()

ROOT = os.path.join(os.path.dirname(__file__), "..", "plumb")
HOOK = os.path.join(ROOT, "hooks", "charter-gate.sh")
HELD = "plumb held this call"


def charter_mark():
    # The charter's last line: session-start.sh also gives the opening, and a read that stops part way
    # holds its first rules, so neither is the charter loaded.
    with open(os.path.join(ROOT, "skills", "plumb", "SKILL.md")) as f:
        return [line for line in f.read().splitlines() if line.strip()][-1]


def charter_first_rule():
    with open(os.path.join(ROOT, "skills", "plumb", "SKILL.md")) as f:
        lines = f.read().split("## Rules\n", 1)[1].splitlines()
    return next(line for line in lines if line.strip())


def charter_opening():
    with open(os.path.join(ROOT, "skills", "plumb", "SKILL.md")) as f:
        lines = f.read().split("# Plumb\n", 1)[1].splitlines()
    return next(line for line in lines if line.strip())


def skill_loaded(name):
    with open(os.path.join(ROOT, "skills", name, "SKILL.md")) as f:
        return "Base directory for this skill: /p/skills/" + name + "\n\n" + f.read()


LOADED = "Base directory for this skill: /p/skills/plumb\n\n# Plumb\n\n" + charter_opening() + "\n\n## Rules\n\n" + charter_mark()


def entry(line):
    # A transcript line is a message, unless the test gives the whole entry (a compaction boundary).
    return line if isinstance(line, dict) and "type" in line else {"message": {"content": [line]}}


def run(tool, tool_input, transcript_lines, prefix=None, extra=None, ascii=True):
    with tempfile.NamedTemporaryFile("w", prefix=prefix, suffix=".jsonl", delete=False) as t:
        for line in transcript_lines:
            t.write(json.dumps(entry(line), separators=(",", ":")) + "\n")
    try:
        payload = {"hook_event_name": "PreToolUse", "transcript_path": t.name,
                   "tool_name": tool, "tool_input": tool_input, **(extra or {})}
        # Claude Code writes text outside ASCII as itself, not as a \\u escape.
        out = subprocess.run(["sh", HOOK], input=json.dumps(payload, ensure_ascii=ascii), capture_output=True,
                             text=True, check=True).stdout
    finally:
        os.unlink(t.name)
    return json.loads(out)["hookSpecificOutput"] if out else None


def held(tool, tool_input, transcript_lines):
    decision = run(tool, tool_input, transcript_lines)
    return bool(decision) and decision["permissionDecision"] == "deny" and HELD in decision["permissionDecisionReason"]


class CharterGate(unittest.TestCase):
    def test_holds_the_first_edit_or_commit_until_the_charter_is_loaded(self):
        loaded = [LOADED]
        opening_only = ["The charter opens:\n" + charter_opening()]
        cut_short = ["# Plumb\n\n" + charter_opening() + "\n\n## Rules\n\n" + charter_first_rule()]
        cases = [
            # (tool, input, transcript, held)
            ("Edit", {"file_path": "a.py"}, ["fix the bug"], True),
            ("Write", {"file_path": "a.py"}, loaded, False),
            ("Write", {"file_path": "a.py"}, opening_only, True),
            ("Write", {"file_path": "a.py"}, cut_short, True),
            ("Bash", {"command": "git commit -m 'fix: x'"}, ["commit it"], True),
            ("Bash", {"command": "git -C repo push -u origin main"}, ["push it"], True),
            ("Bash", {"command": "cd repo\ngit commit -m 'fix: x'"}, ["commit it"], True),
            ("Bash", {"command": "git status && npm test"}, ["run tests"], False),
            # r6 PE minor: MultiEdit is an edit too, and hooks.json now sends it here.
            ("MultiEdit", {"file_path": "a.py", "edits": []}, ["fix the bug"], True),
            # r6 sec M1: a git command that only names a push is neither a push nor a commit.
            ("Bash", {"command": "git grep -n push"}, ["find it"], False),
            ("Read", {"file_path": "a.py"}, ["read it"], False),
            ("Bash", {"command": "echo 'git commit'"}, ["say it"], False),
        ]
        for tool, tool_input, transcript, expected in cases:
            with self.subTest(tool=tool, tool_input=tool_input):
                self.assertEqual(held(tool, tool_input, transcript), expected)

    def test_holds_a_commit_whose_message_credits_an_ai_before_it_is_made(self):
        # 7 of 8 commit replies at fadb8a1 wrote the host's trailer, amended it out after the commit and narrated
        # both; held before the commit, there is no amend, no changed hash and nothing to narrate.
        trailer = "Co-Authored-By: Claude <noreply@anthropic.com>"
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "msg.txt"), "w") as f:
                f.write("feat(pricing): add tax\n\nWithout this, callers round tax their own way.\n\n" + trailer + "\n")
            with open(os.path.join(d, "my msg.txt"), "w") as f:
                f.write("feat(pricing): add tax\n\nWithout this, callers round tax their own way.\n\n" + trailer + "\n")
            with open(os.path.join(d, "clean.txt"), "w") as f:
                f.write("feat(pricing): add tax\n\nWithout this, callers round tax their own way.\n")
            cases = [
                ({"command": "git commit -q -F - <<'EOF'\nfeat: add tax\n\nWhy.\n\n" + trailer + "\nEOF"}, True),
                ({"command": f"git commit -m 'feat: add tax' -m '{trailer}'"}, True),
                ({"command": "git add x && git commit -q -F " + shlex.quote(os.path.join(d, "msg.txt"))}, True),
                ({"command": "git commit -q -F msg.txt"}, True),
                ({"command": "git commit -q -F 'my msg.txt'"}, True),
                ({"command": 'git commit -q --file="my msg.txt"'}, True),
                ({"command": "git commit -q -F clean.txt"}, False),
                ({"command": "git commit -m 'feat: add tax' -m 'Why it is needed.'"}, False),
                ({"command": "git commit-tree abc -p HEAD -m review"}, False),
            ]
            for tool_input, expected in cases:
                with self.subTest(command=tool_input["command"][:40]):
                    decision = run("Bash", tool_input, [LOADED], extra={"cwd": d})
                    self.assertEqual(bool(decision) and "credits an AI tool" in decision["permissionDecisionReason"],
                                     expected)
            # Once the hold is read in an earlier turn, the same call goes through: the operator or the project
            # may ask for the line, and the hold names that.
            first = run("Bash", cases[0][0], [LOADED], extra={"cwd": d})["permissionDecisionReason"]
            after = [LOADED,
                     {"type": "assistant", "message": {"id": "t1", "content": [
                         {"type": "tool_use", "id": "u1", "name": "Bash", "input": cases[0][0]}]}},
                     {"type": "user", "message": {"content": [
                         {"type": "tool_result", "tool_use_id": "u1", "content": first}]}},
                     {"type": "assistant", "message": {"id": "t2", "content": [{"type": "text", "text": "Asked for."}]}}]
            self.assertIsNone(run("Bash", cases[0][0], after, extra={"cwd": d}))
            # A read hold lets through only the call it held: commit A held, read and made again clean, then a
            # different commit B carrying the trailer is held.
            clean = {"command": "git commit -m 'feat: add tax'"}
            later = after[:-1] + [
                {"type": "assistant", "message": {"id": "t2", "content": [
                    {"type": "tool_use", "id": "u2", "name": "Bash", "input": clean}]}},
                {"type": "user", "message": {"content": [
                    {"type": "tool_result", "tool_use_id": "u2", "content": "[main abc123] feat: add tax"}]}},
                {"type": "assistant", "message": {"id": "t3", "content": [{"type": "text", "text": "Next diff."}]}}]
            other = run("Bash", {"command": f"git commit -m 'fix: round once' -m '{trailer}'"}, later, extra={"cwd": d})
            self.assertTrue(other and "credits an AI tool" in other["permissionDecisionReason"])

    def test_holds_the_first_edit_until_each_skill_a_loaded_preamble_names_is_loaded(self):
        # plumb-build's preamble loads plumb-test, and plumb-debug's plumb-build before the first edit: a load
        # asked only in prose is often skipped, and the proof plumb-test carries goes with it.
        build, test, debug = (skill_loaded(n) for n in ("plumb-build", "plumb-test", "plumb-debug"))
        decision = run("Edit", {"file_path": "a.py"}, [LOADED, build])
        self.assertTrue(decision and HELD in decision["permissionDecisionReason"])
        self.assertIn("plumb-test isn't loaded", decision["permissionDecisionReason"])
        self.assertFalse(held("Edit", {"file_path": "a.py"}, [LOADED, build, test]))
        decision = run("Edit", {"file_path": "a.py"}, [LOADED, debug, test])
        self.assertIn("plumb-build isn't loaded", decision["permissionDecisionReason"])
        decision = run("Edit", {"file_path": "a.py"}, [debug])
        self.assertIn("the plumb charter, plumb-test and plumb-build aren't loaded", decision["permissionDecisionReason"])
        # Held once for a set: the repeat from a later turn goes through.
        refusal = {"type": "tool_result", "is_error": True, "content": run("Edit", {"file_path": "a.py"}, [LOADED, build])["permissionDecisionReason"]}
        self.assertFalse(held("Edit", {"file_path": "a.py"}, [LOADED, build, refusal]))
        # A skill whose text was read only part way is not loaded.
        self.assertTrue(held("Edit", {"file_path": "a.py"}, [LOADED, build, test.rstrip("\n").rsplit("\n", 1)[0]]))
        # A search, diff or listing that prints a skill's last line has not loaded it; a read of the whole file has.
        last = test.rstrip("\n").rsplit("\n", 1)[1]
        grep = {"type": "user", "message": {"content": [{"type": "tool_result", "content": "skills/plumb-test/SKILL.md:42:" + last}]}}
        diff = {"type": "user", "message": {"content": [{"type": "tool_result", "content": "@@ -40,3 +40,3 @@\n " + last}]}}
        whole = {"type": "user", "message": {"content": [{"type": "tool_result", "content": test}]}}
        self.assertTrue(held("Edit", {"file_path": "a.py"}, [LOADED, build, grep]))
        self.assertTrue(held("Edit", {"file_path": "a.py"}, [LOADED, build, diff]))
        self.assertFalse(held("Edit", {"file_path": "a.py"}, [LOADED, build, whole]))

    def test_holds_once_so_work_that_isnt_code_can_go_on(self):
        first = run("Write", {"file_path": "notes.md"}, ["write notes"])
        refusal = {"type": "tool_result", "is_error": True, "content": first["permissionDecisionReason"]}
        self.assertFalse(held("Write", {"file_path": "notes.md"}, ["write notes", refusal]))

    def test_holds_again_after_a_compaction_drops_the_charter(self):
        loaded = LOADED
        boundary = {"type": "system", "subtype": "compact_boundary", "content": "Conversation compacted"}
        summary = {"type": "user", "isCompactSummary": True, "message": {"content": "Loaded " + charter_mark()}}
        self.assertTrue(held("Edit", {"file_path": "a.py"}, [loaded, boundary, summary, "go on"]))
        self.assertFalse(held("Edit", {"file_path": "a.py"}, [boundary, "go on", loaded]))
        first = run("Edit", {"file_path": "a.py"}, [loaded, boundary])
        refusal = {"type": "tool_result", "is_error": True, "content": first["permissionDecisionReason"]}
        self.assertFalse(held("Edit", {"file_path": "a.py"}, [loaded, boundary, refusal]))
        # On a host without Claude Code's boundary entry, session-start.sh's compaction line marks it.
        plumb_line = "The conversation was just " "compacted, so plumb skills loaded before it may be cut short or gone"
        self.assertTrue(held("Edit", {"file_path": "a.py"}, [loaded, plumb_line, "go on"]))
        # Reading the hook that writes the line (its source, its tests, a diff) is no compaction.
        with open(os.path.join(ROOT, "hooks", "session-start.sh")) as f:
            source = f.read()
        self.assertFalse(held("Edit", {"file_path": "a.py"}, [loaded, source]))
        # Running the hook, or any tool call or result that quotes the line, is no compaction either.
        quoted = {"type": "user", "message": {"content": [{"type": "tool_result", "content": plumb_line}]}}
        command = {"type": "assistant", "message": {"content": [{"type": "tool_use", "input": {"command": "grep '" + plumb_line + "' x"}}]}}
        self.assertFalse(held("Edit", {"file_path": "a.py"}, [loaded, quoted, "go on"]))
        self.assertFalse(held("Edit", {"file_path": "a.py"}, [loaded, command, "go on"]))
        hold = run("Edit", {"file_path": "a.py"}, ["fix it"])
        refused = {"type": "tool_result", "is_error": True, "content": hold["permissionDecisionReason"]}
        self.assertFalse(held("Edit", {"file_path": "a.py"}, ["fix it", refused, quoted]))

    def test_passes_after_a_compaction_where_the_host_gives_the_skills_back_whole(self):
        # Claude Code 2.1.340 re-attaches each skill invoked before an in-process compaction, whole, in one
        # invoked_skills entry after its boundary; session-start.sh's compaction line comes after that entry. Read
        # as a second compaction, the line dropped the skills the agent held, and each edit was held for a reload
        # of text already in context (field report, 2026-12-09).
        with open(os.path.join(ROOT, "skills", "plumb", "SKILL.md")) as f:
            charter = f.read().split("---\n", 2)[2]
        boundary = {"type": "system", "subtype": "compact_boundary", "content": "Conversation compacted"}
        attached = {"type": "attachment", "attachment": {"type": "invoked_skills", "skills": [
            {"name": "plumb:plumb", "path": "plugin:plumb:plumb", "content": "Base directory for this skill: /p\n\n" + charter}]}}
        note = {"type": "attachment", "attachment": {"type": "hook_success", "hookEvent": "SessionStart", "content":
                "The conversation was just " "compacted, so plumb skills loaded before it may be cut short or gone"}}
        self.assertFalse(held("Edit", {"file_path": "a.py"}, [LOADED, boundary, attached, note, "go on"]))
        # A skill the host did not give back is still missing.
        self.assertTrue(held("Edit", {"file_path": "a.py"}, [LOADED, boundary, note, "go on"]))
        # Where the host writes no boundary (Codex), the line still marks the compaction.
        self.assertTrue(held("Edit", {"file_path": "a.py"}, [LOADED, note, "go on"]))

    def test_reads_a_subagents_own_transcript(self):
        # A subagent's call carries the session's transcript path and the agent's id.
        loaded = LOADED
        with tempfile.TemporaryDirectory() as d:
            session = os.path.join(d, "s1.jsonl")
            with open(session, "w") as f:
                f.write(json.dumps(entry(loaded)) + "\n")
            os.makedirs(os.path.join(d, "s1", "subagents"))
            agent = os.path.join(d, "s1", "subagents", "agent-a1b2.jsonl")

            def call():
                payload = {"hook_event_name": "PreToolUse", "transcript_path": session, "agent_id": "a1b2",
                           "tool_name": "Write", "tool_input": {"file_path": "notes.md"}}
                out = subprocess.run(["sh", HOOK], input=json.dumps(payload), capture_output=True,
                                     text=True, check=True).stdout
                return json.loads(out)["hookSpecificOutput"] if out else None

            with open(agent, "w") as f:
                f.write(json.dumps(entry("write the notes")) + "\n")
            first = call()
            self.assertTrue(first and HELD in first["permissionDecisionReason"])
            with open(agent, "a") as f:
                f.write(json.dumps(entry({"type": "tool_result", "content": first["permissionDecisionReason"]})) + "\n")
            self.assertIsNone(call())

    def test_holds_every_call_of_the_turn_a_hold_falls_in(self):
        # One model turn's parallel calls (one message id, as Claude Code's transcript writes them): a hold on the
        # first holds the rest of that turn, and only a call from a later turn, once the hold was read, goes on.
        def call(turn, use):
            return {"type": "assistant", "message": {"id": turn, "role": "assistant", "content": [
                {"type": "tool_use", "id": use, "name": "Edit", "input": {"file_path": "tests/test_a.py"}}]}}
        reason = run("Edit", {"file_path": "tests/test_a.py"}, ["fix it"])["permissionDecisionReason"]
        hold = {"type": "user", "message": {"role": "user", "content": [
            {"type": "tool_result", "tool_use_id": "toolu_1", "is_error": True, "content": reason}]}}
        turn = ["fix it", call("msg_A", "toolu_1"), hold, call("msg_A", "toolu_2")]
        self.assertTrue(held("Edit", {"file_path": "a.py"}, turn))
        self.assertFalse(held("Edit", {"file_path": "a.py"}, turn + [call("msg_B", "toolu_3")]))
        self.assertIn("every call in this step is held", reason)
        self.assertNotIn("compaction", reason)
        # The compaction sentence comes only after a compaction.
        boundary = {"type": "system", "subtype": "compact_boundary", "content": "Conversation compacted"}
        self.assertIn("After a compaction", run("Edit", {"file_path": "a.py"}, [boundary])["permissionDecisionReason"])

    def test_holds_an_edit_to_a_path_of_one_kind_until_the_file_that_governs_it_is_loaded(self):
        build, test = skill_loaded("plumb-build"), skill_loaded("plumb-test")

        def read(name):
            with open(os.path.join(ROOT, "skills", "plumb-build", name)) as f:
                return {"type": "user", "message": {"content": [{"type": "tool_result", "content": f.read()}]}}
        for path, name in [("/w/package.json", "dependencies.md"), ("uv.lock", "dependencies.md"),
                           ("/w/.github/workflows/ci.yml", "delivery.md"), ("/w/Dockerfile", "delivery.md"),
                           ("/w/db/migrations/0007_total_cents.py", "migrations.md")]:
            with self.subTest(path=path):
                decision = run("Edit", {"file_path": path}, [LOADED, build, test])
                self.assertIn(f"plumb-build's {name} isn't loaded", decision["permissionDecisionReason"])
                self.assertFalse(held("Edit", {"file_path": path}, [LOADED, build, test, read(name)]))
        # The file's skill is held for too, and an edit elsewhere needs neither.
        decision = run("Write", {"file_path": "/w/go.mod"}, [LOADED])
        self.assertIn("plumb-build, plumb-build's dependencies.md and plumb-test aren't loaded",
                      decision["permissionDecisionReason"])
        self.assertFalse(held("Edit", {"file_path": "/w/app/models.py"}, [LOADED, build, test]))
        # Codex names the file in apply_patch's text.
        patch = {"input": "*** Begin Patch\n*** Update File: requirements.txt\n@@\n-a==1\n+a==2\n*** End Patch"}
        self.assertIn("dependencies.md", run("apply_patch", patch, [LOADED, build, test])["permissionDecisionReason"])

    def test_holds_a_write_to_the_record_in_either_place_until_record_md_is_loaded(self):
        # The record's second place, the operator's state directory, where a host refuses git's (record.md).
        with open(os.path.join(ROOT, "skills", "plumb", "record.md")) as f:
            record = {"type": "user", "message": {"content": [{"type": "tool_result", "content": f.read()}]}}
        # A submodule's records sit in its own git directory, under the superproject's .git/modules.
        for path in ["/w/.git/plumb/main/2026-12-04T06-00Z", "/home/u/.local/state/plumb/records/shop/main/2026-12-04T06-00Z",
                     "/w/.git/modules/lib/plumb/main/2026-12-04T06-00Z"]:
            with self.subTest(path=path):
                decision = run("Write", {"file_path": path}, [LOADED])
                self.assertIn("record.md isn't loaded", decision["permissionDecisionReason"])
                self.assertFalse(held("Write", {"file_path": path}, [LOADED, record]))

    def test_counts_a_skill_a_host_preloads_into_an_agent(self):
        # Claude Code's agent `skills:` field writes each skill as one entry, as a Skill call's load does.
        def preload(name):
            return {"type": "user", "message": {"role": "user", "content": [
                {"type": "text", "text": f"<command-message>{name}</command-message>"},
                {"type": "text", "text": skill_loaded(name)}]}}
        self.assertFalse(held("Edit", {"file_path": "a.py"},
                              ["brief", preload("plumb"), preload("plumb-review"), preload("plumb-test")]))

    def test_reads_a_transcript_path_that_json_escapes(self):
        # A Windows path's backslashes arrive escaped in the hook's JSON input.
        decision = run("Edit", {"file_path": "a.py"}, ["fix the bug"], prefix="C:\\Users\\dev\\")
        self.assertTrue(decision and HELD in decision["permissionDecisionReason"])

    def test_lets_the_call_through_without_a_transcript(self):
        # Copilot CLI gives no transcript here, and a failing hook would refuse the call.
        payload = {"tool_name": "Edit", "tool_input": {"file_path": "a.py"}}
        result = subprocess.run(["sh", HOOK], input=json.dumps(payload), capture_output=True, text=True)
        self.assertEqual((result.returncode, result.stdout), (0, ""))

    def test_holds_a_push_whose_commits_add_what_looks_like_a_credential(self):
        # A push is where a credential becomes leaked; the commit check after a commit sees only HEAD, and only
        # for 120 s, so every commit the push would send is read here first.
        key = "AKIA" + "ABCDEFGHIJKLMNOP"
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.org"]
        with tempfile.TemporaryDirectory() as remote, tempfile.TemporaryDirectory() as d:
            subprocess.run(["git", "init", "-q", "--bare", remote], check=True)
            subprocess.run(["git", "init", "-q", "-b", "main", d], check=True)
            subprocess.run(git + ["-C", d, "commit", "-q", "--allow-empty", "-m", "chore: start"], check=True)
            subprocess.run(["git", "-C", d, "remote", "add", "origin", remote], check=True)
            subprocess.run(["git", "-C", d, "push", "-q", "-u", "origin", "main"], check=True, capture_output=True)
            push = {"command": "git push"}
            self.assertIsNone(run("Bash", push, [LOADED], extra={"cwd": d}))
            # The credential sits in the older of two unpushed commits, which a check of HEAD alone misses.
            with open(os.path.join(d, "settings.py"), "w") as f:
                f.write("REGION = 'eu'\nKEY = '" + key + "'\n")
            subprocess.run(git + ["-C", d, "add", "settings.py"], check=True)
            subprocess.run(git + ["-C", d, "commit", "-q", "-m", "feat: add settings"], check=True)
            with open(os.path.join(d, "README"), "w") as f:
                f.write("x\n")
            subprocess.run(git + ["-C", d, "add", "README"], check=True)
            subprocess.run(git + ["-C", d, "commit", "-q", "-m", "docs: add readme"], check=True)
            reason = run("Bash", push, [LOADED], extra={"cwd": d})["permissionDecisionReason"]
            self.assertIn("plumb held this push", reason)
            self.assertIn("settings.py:2", reason)
            self.assertNotIn(key, reason)
            # Read in an earlier turn, the same push goes through: the match may be a fixture.
            after = [LOADED,
                     {"type": "assistant", "message": {"id": "t1", "content": [
                         {"type": "tool_use", "id": "u1", "name": "Bash", "input": push}]}},
                     {"type": "user", "message": {"content": [
                         {"type": "tool_result", "tool_use_id": "u1", "content": reason}]}},
                     {"type": "assistant", "message": {"id": "t2", "content": [{"type": "text", "text": "A fixture."}]}}]
            self.assertIsNone(run("Bash", push, after, extra={"cwd": d}))

    def pushed_repo(self, d, remote):
        # A repository whose main is pushed, with a credential committed on an unpushed branch `side`.
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.org"]
        subprocess.run(["git", "init", "-q", "--bare", remote], check=True)
        subprocess.run(["git", "init", "-q", "-b", "main", d], check=True)
        subprocess.run(git + ["-C", d, "commit", "-q", "--allow-empty", "-m", "chore: start"], check=True)
        subprocess.run(["git", "-C", d, "remote", "add", "origin", remote], check=True)
        subprocess.run(["git", "-C", d, "push", "-q", "-u", "origin", "main"], check=True, capture_output=True)
        subprocess.run(["git", "-C", d, "checkout", "-q", "-b", "side"], check=True)
        with open(os.path.join(d, "settings.py"), "w") as f:
            f.write("KEY = '" + "AKIA" + "ABCDEFGHIJKLMNOP" + "'\n")
        subprocess.run(git + ["-C", d, "add", "settings.py"], check=True)
        subprocess.run(git + ["-C", d, "commit", "-q", "-m", "feat: add settings"], check=True)

    def test_holds_any_push_while_a_tag_alone_holds_a_credential(self):
        # A tag no branch holds is read too, whatever the push names (r7 test 2).
        with tempfile.TemporaryDirectory() as remote, tempfile.TemporaryDirectory() as d:
            self.pushed_repo(d, remote)
            subprocess.run(["git", "-C", d, "tag", "v1", "side"], check=True)
            subprocess.run(["git", "-C", d, "checkout", "-q", "main"], check=True)
            subprocess.run(["git", "-C", d, "branch", "-q", "-D", "side"], check=True)
            for command in ["git push --mirror origin", "git push --tags origin", "git push --all origin"]:
                with self.subTest(command=command):
                    decision = run("Bash", {"command": command}, [LOADED], extra={"cwd": d})
                    self.assertIn("settings.py:1", decision and decision["permissionDecisionReason"] or "")
    def test_holds_a_push_the_reader_finds_no_git_call_in(self):
        # Text that names a git push the word reader can't read as one (git held in a variable) is held once as
        # unread, never passed unscanned (r7 test 2).
        with tempfile.TemporaryDirectory() as remote, tempfile.TemporaryDirectory() as d:
            self.pushed_repo(d, remote)
            self.held_then_lifted("git=/usr/bin/git; $git push origin side", d,
                                  "can't read every commit it may send (no git push the check could read")

    def test_holds_a_push_of_each_credential_shape_and_passes_its_near_miss(self):
        # One row per shape the SECRET pattern knows (r7 test 3).
        with tempfile.TemporaryDirectory() as remote, tempfile.TemporaryDirectory() as d:
            self.pushed_repo(d, remote)
            subprocess.run(["git", "-C", d, "checkout", "-q", "main"], check=True)
            for shape, line, near in hooktest.CREDENTIALS:
                for text, held in ((line, True), (near, False)):
                    with self.subTest(shape=shape, held=held):
                        with open(os.path.join(d, "settings.txt"), "w") as f:
                            f.write("# settings\n" + text + "\n")
                        subprocess.run(["git", "-C", d, "add", "settings.txt"], check=True)
                        subprocess.run(["git", "-C", d, "commit", "-q", "-m", "feat: add settings"], check=True)
                        decision = run("Bash", {"command": "git push origin main"}, [LOADED], extra={"cwd": d})
                        self.assertEqual(bool(decision) and "settings.txt:2" in decision["permissionDecisionReason"], held)
                        subprocess.run(["git", "-C", d, "reset", "-q", "--hard", "origin/main"], check=True)

    def test_holds_each_credit_form_before_the_commit_and_passes_its_near_miss(self):
        with tempfile.TemporaryDirectory() as d:
            for line, held in hooktest.CREDITS:
                with self.subTest(line=line):
                    command = "git commit -m 'feat: add tax' -m 'Carts need tax.' -m " + shlex.quote(line)
                    decision = run("Bash", {"command": command}, [LOADED], extra={"cwd": d})
                    self.assertEqual(bool(decision) and "credits an AI tool" in decision["permissionDecisionReason"], held)

    def test_holds_once_a_call_that_commits_and_pushes(self):
        # The commit doesn't exist when the hook runs, so nothing could read it before it is sent.
        with tempfile.TemporaryDirectory() as remote, tempfile.TemporaryDirectory() as d:
            self.pushed_repo(d, remote)
            subprocess.run(["git", "-C", d, "checkout", "-q", "main"], check=True)
            subprocess.run(["git", "-C", d, "branch", "-q", "-D", "side"], check=True)
            self.assertIsNone(run("Bash", {"command": "git commit -am 'feat: add key'"}, [LOADED], extra={"cwd": d}))
            for command in ["git commit -am 'feat: add key' && git push",
                            "git commit -am 'feat: add key' && git push -u origin HEAD",
                            "git cherry-pick abc1234 && git push",
                            "git revert --no-edit HEAD && git push", "git am < fix.patch && git push",
                            "sh -c 'git commit -qam wip' && git push origin main"]:
                with self.subTest(command=command):
                    # Held once; read in an earlier turn, the same call goes through.
                    self.held_then_lifted(command, d, "makes or brings in commits before it pushes")
    def test_hooks_json_sends_each_tool_the_gate_reads(self):
        with open(os.path.join(ROOT, "hooks", "hooks.json")) as f:
            matchers = [m["matcher"] for m in json.load(f)["hooks"]["PreToolUse"]]
        self.assertTrue({"Edit", "Write", "MultiEdit", "NotebookEdit", "apply_patch", "Bash"}
                        <= set("|".join(matchers).split("|")))

    def test_reads_only_a_git_call_whose_subcommand_pushes_or_commits(self):
        # r6 sec M1: a raw-text match held each of these as an unreadable push, or as a commit and push in one call.
        with tempfile.TemporaryDirectory() as remote, tempfile.TemporaryDirectory() as d:
            self.pushed_repo(d, remote)
            subprocess.run(["git", "-C", d, "checkout", "-q", "main"], check=True)
            subprocess.run(["git", "-C", d, "branch", "-q", "-D", "side"], check=True)
            for command in ["git grep -n push", "git log -S push --oneline", "git log --grep push",
                            "git stash push -m wip", "git branch push", "git rm -r push", "git help push",
                            'git commit -m "fix: push"', "git commit -m 'feat: add push notifications'",
                            "git -C . push origin main"]:
                with self.subTest(command=command):
                    self.assertIsNone(run("Bash", {"command": command}, [LOADED], extra={"cwd": d}))
    def test_holds_every_push_while_an_unpushed_local_commit_adds_a_credential(self):
        # Which refs a push sends was worked out from its words, and each of r6 to r10's reviews found a form that
        # sent a credential unread: a branch an earlier call in the command made, moved, rebased or reset, a ref
        # given by a variable, the configuration's default. Every unpushed local commit is read instead, so each
        # form is held, whatever the command does before its push.
        with tempfile.TemporaryDirectory() as remote, tempfile.TemporaryDirectory() as d:
            self.pushed_repo(d, remote)
            subprocess.run(["git", "-C", d, "checkout", "-q", "main"], check=True)
            for command in ["git push", "git push origin main", "git push -u origin HEAD",
                            "git switch side && git push", "git checkout side; git push -u origin HEAD",
                            "git rebase side && git push origin main", "git reset --hard side && git push origin main",
                            "git checkout -b other side && git push -u origin other",
                            "git pull . side && git push origin main", "git rebase main..side && git push origin main",
                            # r10 PE 1: a branch made, moved or set earlier in the same command.
                            "git branch fix side && git switch fix && git push -u origin HEAD",
                            "git branch fix side && git checkout fix && git push",
                            "git branch -f main side && git push origin main",
                            "git update-ref refs/heads/main side && git push",
                            "git fetch . side:fix && git switch fix && git push -u origin HEAD",
                            "git push origin $(echo side)", "git push origin `echo side`", "git checkout - && git push",
                            'git rebase "$BASE" && git push origin main', "git push origin '~nope'",
                            "git push origin =nope", "git push origin 'refs/heads/*:refs/heads/*'",
                            "git push origin +side:refs/heads/other", "git push --mirror origin", "git push --tags",
                            "gh repo create acme/x --private -s=. --push",
                            'sh -c \'git push -u origin "$(git branch --show-current)"\'']:
                with self.subTest(command=command):
                    decision = run("Bash", {"command": command}, [LOADED], extra={"cwd": d})
                    reason = decision and decision["permissionDecisionReason"] or ""
                    self.assertIn("settings.py:1", reason)
                    self.assertIn("may be on a ref this push doesn't send", reason)
            # On a branch this push doesn't send, the credential holds it once; read in an earlier turn, the same
            # call goes through.
            after = self.held_then_lifted("git push -u origin main", d, "settings.py:1")
            # r11 sec 1: that read lifts only that call; a later push that sends the commit is held again.
            decision = run("Bash", {"command": "git push -u origin side"}, after, extra={"cwd": d})
            self.assertIn("settings.py:1", decision and decision["permissionDecisionReason"] or "")
            # A commit on no branch, where HEAD is detached, is read too.
            subprocess.run(["git", "-C", d, "checkout", "-q", "--detach", "side"], check=True)
            subprocess.run(["git", "-C", d, "branch", "-q", "-D", "side"], check=True)
            decision = run("Bash", {"command": "git push origin HEAD:refs/heads/x"}, [LOADED], extra={"cwd": d})
            self.assertIn("settings.py:1", decision and decision["permissionDecisionReason"] or "")

    def test_passes_ordinary_pushes_when_no_unpushed_local_commit_adds_a_credential(self):
        # r9 sec M2: ordinary one-liners were held as "HEAD moved". With nothing unpushed that looks like a
        # credential, no git call before the push changes that: checkout, switch, reset, rebase, branch, tag,
        # stash, worktree and a pull or fetch from a configured remote write no line that isn't already on an
        # unpushed local commit or on a remote.
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.org"]
        with tempfile.TemporaryDirectory() as remote, tempfile.TemporaryDirectory() as d:
            self.pushed_repo(d, remote)
            subprocess.run(["git", "-C", d, "checkout", "-q", "main"], check=True)
            subprocess.run(["git", "-C", d, "branch", "-q", "-D", "side"], check=True)
            subprocess.run(["git", "-C", d, "checkout", "-q", "-b", "feat"], check=True)
            with open(os.path.join(d, "a.py"), "w") as f:
                f.write("x = 1\n")
            subprocess.run(git + ["-C", d, "add", "a.py"], check=True)
            subprocess.run(git + ["-C", d, "commit", "-q", "-m", "feat: a"], check=True)
            subprocess.run(["git", "-C", d, "tag", "v1"], check=True)
            for command in ["git push", "git push -u origin feat", "git push -u origin HEAD", "git push --force-with-lease",
                            "git push origin HEAD:refs/for/main", "git pull --rebase && git push",
                            "git pull --rebase origin main && git push", "git pull --ff-only && git push",
                            "git fetch origin && git rebase origin/main && git push --force-with-lease",
                            "git stash && git push", "git stash && git pull --rebase && git stash pop && git push",
                            "git worktree add -q ../wt -b other && git push", "git checkout main && git push",
                            "git checkout feat && git push", "git checkout -- a.py && git push",
                            "git checkout -b other && git push -u origin other", "git reset -q HEAD a.py && git push",
                            "git branch -f main feat && git push origin main", "git tag v2 && git push origin v2",
                            "git push --tags", "git push origin v1", "git push --follow-tags",
                            "git push origin --delete old", "git push origin :old", "git push --mirror origin",
                            "git merge --ff-only origin/main && git push", "git fetch . feat:copy && git push",
                            "git pull && git push", "git pull origin main && git push", "git merge main && git push",
                            "git fetch --depth 1 origin && git push", "git fetch -j 4 origin && git push",
                            "git push -u origin feat && gh pr create --fill",
                            'git push -u origin "$(git branch --show-current)"',
                            "sh -c 'git push -u origin \"$(git branch --show-current)\"'"]:
                with self.subTest(command=command):
                    self.assertIsNone(run("Bash", {"command": command}, [LOADED], extra={"cwd": d}))

    def test_holds_once_a_push_after_a_call_that_brings_in_commits_the_check_cant_read(self):
        # r10 PE 1: what a pull or fetch from a path or URL brings is on no remote-tracking branch and isn't in the
        # repository when the check runs; a pull that may merge writes a commit of its own.
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.org"]
        with tempfile.TemporaryDirectory() as remote, tempfile.TemporaryDirectory() as d, \
                tempfile.TemporaryDirectory() as other:
            self.pushed_repo(d, remote)
            subprocess.run(git + ["clone", "-q", "-b", "side", d, other], check=True, capture_output=True)
            subprocess.run(["git", "-C", d, "checkout", "-q", "main"], check=True)
            subprocess.run(["git", "-C", d, "branch", "-q", "-D", "side"], check=True)
            q = shlex.quote(other)
            for command in [f"git pull --no-rebase --ff-only {q} side && git push",
                            f"git fetch {q} side && git merge --ff-only FETCH_HEAD && git push",
                            f"git pull --ff-only {q} side; git push origin main",
                            "git fetch https://example.org/x.git main && git push",
                            "git fetch --depth 1 https://example.org/x.git main && git push"]:
                with self.subTest(command=command):
                    self.held_then_lifted(command, d, "makes or brings in commits before it pushes")
    def test_reads_many_small_commits_whole_and_holds_once_past_its_bound_on_diff(self):
        # r6 sec M3: the credential in the oldest of 101 unpushed commits passed with no word. r11 sec 2: a bound of
        # 100 commits held every push of a clone whose tags or squash-merged branches no remote-tracking branch
        # holds, and its note's count changed with each commit, so a read hold came back. The bound is on diff read.
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.org"]
        with tempfile.TemporaryDirectory() as remote, tempfile.TemporaryDirectory() as d:
            self.pushed_repo(d, remote)
            subprocess.run(["git", "-C", d, "checkout", "-q", "main"], check=True)
            subprocess.run(["git", "-C", d, "branch", "-q", "-D", "side"], check=True)
            def commits(branch, first=None):
                # 110 small commits on a branch the host merged and deleted, some tagged: more than 100.
                subprocess.run(["git", "-C", d, "checkout", "-q", "-b", branch, "main"], check=True)
                if first:
                    with open(os.path.join(d, "settings.py"), "w") as f:
                        f.write(first)
                    subprocess.run(git + ["-C", d, "add", "settings.py"], check=True)
                    subprocess.run(git + ["-C", d, "commit", "-q", "-m", "feat: add settings"], check=True)
                for n in range(110):
                    with open(os.path.join(d, "dist.js"), "w") as f:
                        f.write(f"// build {n}\n")
                    subprocess.run(git + ["-C", d, "add", "dist.js"], check=True)
                    subprocess.run(git + ["-C", d, "commit", "-q", "-m", f"chore: release {n}"], check=True)
                    if n % 2:
                        subprocess.run(["git", "-C", d, "tag", f"{branch}{n}"], check=True)
            # A credential in the oldest of them is read.
            commits("keyed", "KEY = '" + "AKIA" + "ABCDEFGHIJKLMNOP" + "'\n")
            decision = run("Bash", {"command": "git push origin main"}, [LOADED], extra={"cwd": d})
            self.assertIn("settings.py:1", decision and decision["permissionDecisionReason"] or "")
            subprocess.run(["git", "-C", d, "checkout", "-q", "main"], check=True)
            subprocess.run(["git", "-C", d, "branch", "-q", "-D", "keyed"], check=True, capture_output=True)
            subprocess.run("git tag -l 'keyed*' | xargs git tag -d", shell=True, cwd=d, check=True, capture_output=True)
            # Without one, they are read whole and nothing is held.
            commits("merged")
            self.assertIsNone(run("Bash", {"command": "git push origin main"}, [LOADED], extra={"cwd": d}))
            # Past 32 MB of diff, newest first, the push is held once as unread; read, the same call goes through,
            # a commit made since too.
            with open(os.path.join(d, "big.txt"), "w") as f:
                f.write(("x" * 99 + "\n") * 340000)
            subprocess.run(git + ["-C", d, "add", "big.txt"], check=True)
            subprocess.run(git + ["-C", d, "commit", "-q", "-m", "feat: import"], check=True)
            after = self.held_then_lifted("git push origin merged", d, "past the newest 32 MB of diff it reads")
            subprocess.run(git + ["-C", d, "commit", "-q", "--allow-empty", "-m", "chore: more"], check=True)
            self.assertIsNone(run("Bash", {"command": "git push origin merged"}, after, extra={"cwd": d}))

    def test_names_a_pushed_commit_no_remote_tracking_branch_holds_as_such(self):
        # r11 sec 2(c): a single-branch clone gets no remote-tracking branch for what it pushes, so a pushed fixture
        # is read again; the note says what the check knows, never that the commit is unpushed.
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.org"]
        with tempfile.TemporaryDirectory() as remote, tempfile.TemporaryDirectory() as d, \
                tempfile.TemporaryDirectory() as base:
            self.pushed_repo(d, remote)
            clone = os.path.join(base, "c")
            subprocess.run(["git", "clone", "-q", "--depth", "1", "-b", "main", "file://" + remote, clone],
                           check=True, capture_output=True)
            subprocess.run(["git", "-C", clone, "checkout", "-q", "-b", "feat"], check=True)
            with open(os.path.join(clone, "fixture.py"), "w") as f:
                f.write("FAKE = '" + "AKIA" + "ABCDEFGHIJKLMNOP" + "'\n")
            subprocess.run(git + ["-C", clone, "add", "fixture.py"], check=True)
            subprocess.run(git + ["-C", clone, "commit", "-q", "-m", "test: add fixture"], check=True)
            subprocess.run(["git", "-C", clone, "push", "-q", "-u", "origin", "feat"], check=True, capture_output=True)
            subprocess.run(git + ["-C", clone, "commit", "-q", "--allow-empty", "-m", "fix: tidy"], check=True)
            reason = run("Bash", {"command": "git push"}, [LOADED], extra={"cwd": clone})["permissionDecisionReason"]
            self.assertIn("a local commit no remote-tracking branch holds adds what looks like a credential", reason)
            self.assertNotIn("unpushed", reason)

    def test_holds_a_push_in_the_repository_git_c_or_a_cd_names(self):
        with tempfile.TemporaryDirectory() as remote, tempfile.TemporaryDirectory() as d, \
                tempfile.TemporaryDirectory() as elsewhere:
            self.pushed_repo(d, remote)
            parent, name = os.path.dirname(d), os.path.basename(d)
            # r7 PE 1: a push word followed directly by ) ; & | or > was passed over unread.
            for command, cwd in [(f"git -C {shlex.quote(d)} push", elsewhere), (f"cd {shlex.quote(d)} && git push", elsewhere),
                                 (f"git -C {name} push origin side", parent), (f"cd {name}\ngit push", parent),
                                 (f"(cd {name} && git push)", parent), (f"out=$(cd {name} && git push)", parent),
                                 ("git push;echo done", d), ("git push&&echo ok", d), ("git push|cat", d),
                                 ("(git push)", d), ("git push>/dev/null 2>&1", d)]:
                with self.subTest(command=command):
                    decision = run("Bash", {"command": command}, [LOADED], extra={"cwd": cwd})
                    self.assertIn("settings.py:1", decision and decision["permissionDecisionReason"] or "")

    def test_holds_a_push_in_a_repository_named_from_home(self):
        # A leading ~ is the hook's own $HOME, as check-commit.sh reads it.
        home = os.environ["HOME"]
        with tempfile.TemporaryDirectory() as remote, tempfile.TemporaryDirectory(dir=home) as d, \
                tempfile.TemporaryDirectory() as elsewhere:
            self.pushed_repo(d, remote)
            name = os.path.basename(d)
            for command in [f"git -C ~/{name} push origin side", f"cd ~/{name} && git push origin side"]:
                with self.subTest(command=command):
                    decision = run("Bash", {"command": command}, [LOADED], extra={"cwd": elsewhere})
                    self.assertIn("settings.py:1", decision and decision["permissionDecisionReason"] or "")

    def test_holds_a_commit_push_or_pull_request_that_no_check_or_review_judged(self):
        # Charter rule 14 runs the project's checks after the last edit, and plumb-build's step 7 reviews the
        # change as it is sent; a reply's report of either comes after the commit or pull request exists, so the
        # transition itself is held while the session's last code change is newer than its last check or review.
        def call(i, name, given):
            return {"type": "assistant", "message": {"id": f"m{i}", "content": [
                {"type": "tool_use", "id": f"c{i}", "name": name, "input": given}]}}
        edit = lambda i: call(i, "Edit", {"file_path": "/w/pricing.py", "old_string": "a", "new_string": "b"})
        doc = lambda i: call(i, "Edit", {"file_path": "/w/README.md", "old_string": "a", "new_string": "b"})
        test = lambda i: call(i, "Bash", {"command": "python3 -m pytest -q"})
        review = lambda i: call(i, "Agent", {"subagent_type": "plumb:plumb-reviewer", "prompt": "Request: ..."})
        commit, push, opens = "git commit -qm 'fix: round once'", "git push origin HEAD", "gh pr create --fill"
        for command, lines, why in [
                (commit, [edit(1)], "after the last check run"),
                (commit, [test(1), edit(2)], "after the last check run"),
                (commit, [edit(1), test(2)], None),
                (commit, [test(1), doc(2)], None),
                (commit, [], None),
                (opens, [edit(1), test(2)], "after the last review round"),
                (opens, [edit(1), test(2), review(3)], None),
                (opens, [edit(1), test(2), review(3), edit(4), test(5)], "after the last review round"),
                (opens, [edit(1), test(2), review(3), edit(4), test(5), call(6, "SendMessage", {"to": "r"})], None),
                (push, [edit(1), review(2)], "after the last check run"),
                # Only a gh call that opens one is a pull request: a search or a message naming it is text.
                ('grep -rn "gh pr create" docs', [edit(1)], None),
                ('echo "next: gh pr create"', [edit(1)], None),
                ("cd sub && gh pr create --fill", [edit(1), test(2)], "after the last review round")]:
            with self.subTest(command=command, calls=len(lines)):
                decision = run("Bash", {"command": command}, [LOADED] + lines, extra={"cwd": "/w"})
                reason = decision and decision["permissionDecisionReason"] or ""
                if why:
                    self.assertIn(why, reason)
                else:
                    self.assertNotIn("changed after the last", reason)
        # Held once: read in an earlier turn, the same call goes through.
        decision = run("Bash", {"command": commit}, [LOADED, edit(1)], extra={"cwd": "/w"})
        after = [LOADED, edit(1), call(2, "Bash", {"command": commit}),
                 {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "c2",
                                                           "content": decision["permissionDecisionReason"]}]}},
                 {"type": "assistant", "message": {"id": "m3", "content": [{"type": "text", "text": "No checks here."}]}}]
        self.assertIsNone(run("Bash", {"command": commit}, after, extra={"cwd": "/w"}))

    def held_then_lifted(self, command, cwd, why):
        # Held, then read in an earlier turn, the same call goes through, as the hold says.
        decision = run("Bash", {"command": command}, [LOADED], extra={"cwd": cwd})
        reason = decision and decision["permissionDecisionReason"] or ""
        self.assertIn(why, reason)
        after = [LOADED,
                 {"type": "assistant", "message": {"id": "t1", "content": [
                     {"type": "tool_use", "id": "u1", "name": "Bash", "input": {"command": command}}]}},
                 {"type": "user", "message": {"content": [
                     {"type": "tool_result", "tool_use_id": "u1", "content": reason}]}},
                 {"type": "assistant", "message": {"id": "t2", "content": [{"type": "text", "text": "Read it."}]}}]
        self.assertIsNone(run("Bash", {"command": command}, after, extra={"cwd": cwd}))
        return after

    def test_lifts_a_hold_once_read_where_the_call_quotes_a_word_before_its_commit_or_push(self):
        # r7 PE 2: a quote between git and push ended the transcript's match, so the hold was never counted read.
        trailer = "Co-Authored-By: Claude <noreply@anthropic.com>"
        with tempfile.TemporaryDirectory() as remote, tempfile.TemporaryDirectory() as d, \
                tempfile.TemporaryDirectory() as elsewhere:
            self.pushed_repo(d, remote)
            for command, cwd, why in [
                    ('git -C "$REPO" push origin side', elsewhere, "can't read every commit it may send"),
                    (f'git -C "{d}" push origin side', elsewhere, "settings.py:1"),
                    (f"git -c user.name=\"A B\" commit -m 'feat: x' -m '{trailer}'", d, "credits an AI tool")]:
                with self.subTest(command=command):
                    self.held_then_lifted(command, cwd, why)

    def test_holds_a_push_in_a_subshell_a_script_handed_to_a_shell_or_a_git_directory(self):
        # r5 M1: each form ran the push with nothing scanned; `(cd dir && git push)` is an ordinary idiom.
        with tempfile.TemporaryDirectory() as remote, tempfile.TemporaryDirectory() as d, \
                tempfile.TemporaryDirectory() as elsewhere:
            self.pushed_repo(d, remote)
            subprocess.run(["git", "-C", d, "checkout", "-q", "main"], check=True)
            parent, name = os.path.dirname(d), os.path.basename(d)
            for command, cwd in [("(git push origin side)", d), ("sh -c 'git push origin side'", d),
                                 ("{ git push origin side; }", d), ("timeout 60 git push origin side", d),
                                 ("(cd elsewhere) ; git push origin side", d),
                                 (f"(cd {name} && git push origin side)", parent),
                                 (f'bash -lc "cd {shlex.quote(d)} && git push origin side"', elsewhere),
                                 (f"GIT_DIR={shlex.quote(d + '/.git')} git push origin side", elsewhere),
                                 (f"git --git-dir={shlex.quote(d + '/.git')} push origin side", elsewhere),
                                 (f"git --git-dir {name}/.git push origin side", parent),
                                 (f"env GIT_DIR={name}/.git git push origin side", parent),
                                 (f"export GIT_DIR={shlex.quote(d + '/.git')}; git push origin side", elsewhere),
                                 (f"sh <<'EOF'\ncd {shlex.quote(d)}\ngit push origin side\nEOF", elsewhere),
                                 (f'eval "cd {shlex.quote(d)} && git push origin side"', elsewhere),
                                 (f"cat <<'EOF' | sh\ncd {shlex.quote(d)}\ngit push origin side\nEOF", elsewhere),
                                 ("watch -n 60 'git push origin side'", d)]:
                with self.subTest(command=command):
                    decision = run("Bash", {"command": command}, [LOADED], extra={"cwd": cwd})
                    self.assertIn("settings.py:1", decision and decision["permissionDecisionReason"] or "")
            # Where nothing unpushed adds a credential, a push from a folder a subshell named goes through, as does text
            # that only names a push (a message, a file written from a here-document) and a comment.
            subprocess.run(["git", "-C", d, "branch", "-q", "-D", "side"], check=True)
            self.assertIsNone(run("Bash", {"command": f"(cd {name} && git push origin main)"}, [LOADED],
                                  extra={"cwd": parent}))
            for command in ["echo 'then git push origin feature-x'", "printf 'git push\\n'", "git push origin main # done",
                            "cat > notes.md <<'EOF'\nRun git push origin side when ready.\nEOF"]:
                with self.subTest(command=command):
                    self.assertIsNone(run("Bash", {"command": command}, [LOADED], extra={"cwd": d}))
            # Where the repository can't be read, the push is held once rather than let through unscanned.
            for command, cwd in [('cd "$REPO" && git push origin side', elsewhere), ("cd - && git push", d),
                                 ("git push origin side", elsewhere)]:
                with self.subTest(command=command):
                    decision = run("Bash", {"command": command}, [LOADED], extra={"cwd": cwd})
                    self.assertIn("can't read every commit it may send", decision and decision["permissionDecisionReason"] or "")
                    reason = decision["permissionDecisionReason"]
                    after = [LOADED,
                             {"type": "assistant", "message": {"id": "t1", "content": [
                                 {"type": "tool_use", "id": "u1", "name": "Bash", "input": {"command": command}}]}},
                             {"type": "user", "message": {"content": [
                                 {"type": "tool_result", "tool_use_id": "u1", "content": reason}]}},
                             {"type": "assistant", "message": {"id": "t2", "content": [{"type": "text", "text": "Read it."}]}}]
                    self.assertIsNone(run("Bash", {"command": command}, after, extra={"cwd": cwd}))

    def test_reads_every_ref_and_worktree_head_the_stash_and_notes_too(self):
        # r11 PE 2: a note or the stash, pushed by name or by --mirror, sent a credential unread. r9 sec m2 had a
        # stash, which an ordinary push doesn't send, pass; it is read now and holds once, as a fixture does.
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.org"]
        with tempfile.TemporaryDirectory() as remote, tempfile.TemporaryDirectory() as d, \
                tempfile.TemporaryDirectory() as wt:
            self.pushed_repo(d, remote)
            subprocess.run(["git", "-C", d, "checkout", "-q", "main"], check=True)
            subprocess.run(["git", "-C", d, "branch", "-q", "-D", "side"], check=True, capture_output=True)
            self.assertIsNone(run("Bash", {"command": "git push --mirror origin"}, [LOADED], extra={"cwd": d}))
            key = "KEY = '" + "AKIA" + "ABCDEFGHIJKLMNOP" + "'"
            subprocess.run(git + ["-C", d, "notes", "add", "-m", key, "main"], check=True)
            main = subprocess.run(["git", "-C", d, "rev-parse", "main"], check=True, capture_output=True,
                                  text=True).stdout.strip()
            for command in ["git push origin refs/notes/commits", "git push origin 'refs/notes/*'",
                            "git push --mirror origin"]:
                with self.subTest(command=command):
                    self.held_then_lifted(command, d, main + ":1")
            subprocess.run(["git", "-C", d, "update-ref", "-d", "refs/notes/commits"], check=True)
            with open(os.path.join(d, "scratch.txt"), "w") as f:
                f.write(key + "\n")
            subprocess.run(["git", "-C", d, "add", "scratch.txt"], check=True)
            subprocess.run(git + ["-C", d, "stash", "-q"], check=True)
            for command in ["git push origin refs/stash:refs/heads/x", "git push origin 'stash@{0}:refs/heads/x'",
                            "git push"]:
                with self.subTest(command=command):
                    self.held_then_lifted(command, d, "scratch.txt:1")
            subprocess.run(["git", "-C", d, "stash", "drop", "-q"], check=True)
            # Another worktree's detached HEAD, pushed by hash from this one.
            subprocess.run(["git", "-C", d, "worktree", "add", "-q", "--detach", os.path.join(wt, "w")], check=True)
            with open(os.path.join(wt, "w", "w.py"), "w") as f:
                f.write(key + "\n")
            subprocess.run(git + ["-C", os.path.join(wt, "w"), "add", "w.py"], check=True)
            subprocess.run(git + ["-C", os.path.join(wt, "w"), "commit", "-q", "-m", "feat: w"], check=True)
            head = subprocess.run(["git", "-C", os.path.join(wt, "w"), "rev-parse", "HEAD"], check=True,
                                  capture_output=True, text=True).stdout.strip()
            decision = run("Bash", {"command": f"git push origin {head}:refs/heads/x"}, [LOADED], extra={"cwd": d})
            self.assertIn("w.py:1", decision and decision["permissionDecisionReason"] or "")

    def test_counts_what_maintenance_prefetched_as_sent(self):
        # --all holds refs/prefetch/, where git maintenance's prefetch task (Scalar runs it hourly) keeps what it
        # fetched from a remote: on the remote already, never this push's to send.
        with tempfile.TemporaryDirectory() as remote, tempfile.TemporaryDirectory() as d:
            self.pushed_repo(d, remote)
            subprocess.run(["git", "-C", d, "push", "-q", "origin", "side"], check=True, capture_output=True)
            subprocess.run(["git", "-C", d, "checkout", "-q", "main"], check=True)
            subprocess.run(["git", "-C", d, "branch", "-q", "-D", "side"], check=True, capture_output=True)
            subprocess.run(["git", "-C", d, "update-ref", "-d", "refs/remotes/origin/side"], check=True)
            subprocess.run(["git", "-C", d, "maintenance", "run", "--task=prefetch"], check=True, capture_output=True)
            self.assertIn("refs/prefetch/remotes/origin/side", subprocess.run(
                ["git", "-C", d, "for-each-ref", "refs/prefetch"], check=True, capture_output=True, text=True).stdout)
            self.assertIsNone(run("Bash", {"command": "git push"}, [LOADED], extra={"cwd": d}))

    def test_reads_a_submodules_commits_a_push_can_send(self):
        # r11 sec 3: a push with --recurse-submodules=on-demand, or push.recurseSubmodules set, sends a
        # submodule's commits, which only the superproject's scan never read.
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.org", "-c", "protocol.file.allow=always"]
        with tempfile.TemporaryDirectory() as remote, tempfile.TemporaryDirectory() as d, \
                tempfile.TemporaryDirectory() as subremote:
            subprocess.run(["git", "init", "-q", "--bare", "-b", "main", subremote], check=True)
            self.pushed_repo(d, remote)
            subprocess.run(["git", "-C", d, "checkout", "-q", "main"], check=True)
            subprocess.run(["git", "-C", d, "branch", "-q", "-D", "side"], check=True, capture_output=True)
            subprocess.run(["git", "-C", d, "push", "-q", "origin", "main:seed"], check=True, capture_output=True)
            subprocess.run(["git", "-C", subremote, "fetch", "-q", remote, "seed:main"], check=True, capture_output=True)
            subprocess.run(git + ["-C", d, "submodule", "add", "-q", subremote, "lib/sub"], check=True,
                           capture_output=True)
            subprocess.run(git + ["-C", d, "commit", "-q", "-m", "chore: add sub"], check=True)
            self.assertIsNone(run("Bash", {"command": "git push --recurse-submodules=on-demand origin main"}, [LOADED],
                                  extra={"cwd": d}))
            sub = os.path.join(d, "lib", "sub")
            with open(os.path.join(sub, "conf.py"), "w") as f:
                f.write("KEY = '" + "AKIA" + "ABCDEFGHIJKLMNOP" + "'\n")
            subprocess.run(git + ["-C", sub, "add", "conf.py"], check=True)
            subprocess.run(git + ["-C", sub, "commit", "-q", "-m", "feat: conf"], check=True)
            subprocess.run(git + ["-C", d, "commit", "-q", "-am", "chore: bump sub"], check=True)
            for command in ["git push --recurse-submodules=on-demand origin main", "git push"]:
                with self.subTest(command=command):
                    decision = run("Bash", {"command": command}, [LOADED], extra={"cwd": d})
                    self.assertIn("conf.py:1", decision and decision["permissionDecisionReason"] or "")

    def test_holds_once_where_a_partial_clone_lacks_what_it_reads_and_fetches_nothing(self):
        # r11 sec 4: in a blobless clone the scan fetched missing blobs from the remote, and where that failed,
        # git log stopped before an older commit holding a credential and the push passed.
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.org"]
        with tempfile.TemporaryDirectory() as remote, tempfile.TemporaryDirectory() as d, \
                tempfile.TemporaryDirectory() as base:
            self.pushed_repo(d, remote)
            subprocess.run(["git", "-C", d, "checkout", "-q", "main"], check=True)
            subprocess.run(["git", "-C", d, "branch", "-q", "-D", "side"], check=True, capture_output=True)
            subprocess.run(["git", "-C", remote, "config", "uploadpack.allowfilter", "true"], check=True)
            clone = os.path.join(base, "c")
            subprocess.run(["git", "clone", "-q", "--filter=blob:none", "file://" + remote, clone], check=True,
                           capture_output=True)
            subprocess.run(["git", "-C", clone, "checkout", "-q", "-b", "fix"], check=True)
            with open(os.path.join(clone, "k.py"), "w") as f:
                f.write("KEY = '" + "AKIA" + "ABCDEFGHIJKLMNOP" + "'\n")
            subprocess.run(git + ["-C", clone, "add", "k.py"], check=True)
            subprocess.run(git + ["-C", clone, "commit", "-q", "-m", "feat: k", "--date", "2001-01-01T00:00:00"],
                           check=True, env={**os.environ, "GIT_COMMITTER_DATE": "2001-01-01T00:00:00"})
            # A release commit no branch holds, newer than the credential, whose blob the clone lacks.
            subprocess.run(["git", "-C", d, "checkout", "-q", "--detach"], check=True)
            with open(os.path.join(d, "dist.js"), "w") as f:
                f.write("built\n")
            subprocess.run(git + ["-C", d, "add", "dist.js"], check=True)
            subprocess.run(git + ["-C", d, "commit", "-q", "-m", "chore: release"], check=True)
            subprocess.run(["git", "-C", d, "tag", "v2"], check=True)
            subprocess.run(["git", "-C", d, "push", "-q", "origin", "v2"], check=True, capture_output=True)
            subprocess.run(["git", "-C", clone, "fetch", "-q", "--tags", "origin"], check=True, capture_output=True)

            def missing():
                out = subprocess.run(["git", "-C", clone, "rev-list", "--objects", "--all", "--missing=print"],
                                     check=True, capture_output=True, text=True).stdout
                return sum(line.startswith("?") for line in out.splitlines())
            before = missing()
            self.assertGreater(before, 0)
            # HEAD's commits are read first, so the credential is found past the release no ref the push names holds.
            self.held_then_lifted("git push -u origin fix", clone, "k.py:1")
            self.assertEqual(missing(), before)
            # A push that names the release: nothing is fetched, and the push is held once as unread.
            subprocess.run(["git", "-C", clone, "checkout", "-q", "main"], check=True, capture_output=True)
            subprocess.run(["git", "-C", clone, "branch", "-q", "-D", "fix"], check=True, capture_output=True)
            self.held_then_lifted("git push origin v2", clone, "commits git log could not read")
            self.assertEqual(missing(), before)
            # One that names neither it nor HEAD's history goes through: other refs are read only as far as they can be.
            self.assertIsNone(run("Bash", {"command": "git push origin main"}, [LOADED], extra={"cwd": clone}))
            # Unreachable, a push to another remote is held too.
            subprocess.run(["git", "init", "-q", "--bare", os.path.join(base, "backup.git")], check=True)
            subprocess.run(["git", "-C", clone, "remote", "add", "backup", os.path.join(base, "backup.git")], check=True)
            os.rename(remote, remote + ".off")
            try:
                decision = run("Bash", {"command": "git push backup v2"}, [LOADED], extra={"cwd": clone})
                self.assertIn("can't read every commit", decision and decision["permissionDecisionReason"] or "")
            finally:
                os.rename(remote + ".off", remote)

    def test_counts_a_shallow_submodules_pinned_commit_as_sent(self):
        # r12 PE 5(a): in a submodule cloned with --depth 1 below its upstream tip, no remote-tracking branch holds
        # the pinned commit, and read as a root it adds the library's whole tree, a test fixture's key included,
        # so every push of the superproject was held.
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.org", "-c", "protocol.file.allow=always"]
        key = "KEY = '" + "AKIA" + "ABCDEFGHIJKLMNOP" + "'\n"
        with tempfile.TemporaryDirectory() as base:
            lib, src, up = (os.path.join(base, n) for n in ("lib.git", "libsrc", "up.git"))
            subprocess.run(["git", "init", "-q", "--bare", "-b", "main", lib], check=True)
            subprocess.run(["git", "-C", lib, "config", "uploadpack.allowAnySHA1InWant", "true"], check=True)
            subprocess.run(["git", "init", "-q", "-b", "main", src], check=True)
            for name, text in (("fixture.py", key), ("b", "2\n"), ("c", "3\n")):
                with open(os.path.join(src, name), "w") as f:
                    f.write(text)
                subprocess.run(git + ["-C", src, "add", name], check=True)
                subprocess.run(git + ["-C", src, "commit", "-q", "-m", "feat: " + name], check=True)
            subprocess.run(["git", "-C", src, "push", "-q", "file://" + lib, "main"], check=True, capture_output=True)
            pinned = subprocess.run(["git", "-C", src, "rev-parse", "HEAD~1"], check=True, capture_output=True,
                                    text=True).stdout.strip()
            app = os.path.join(base, "app")
            subprocess.run(["git", "init", "-q", "--bare", "-b", "main", up], check=True)
            subprocess.run(["git", "init", "-q", "-b", "main", app], check=True)
            subprocess.run(git + ["-C", app, "submodule", "add", "-q", "file://" + lib, "vendor/lib"], check=True,
                           capture_output=True)
            subprocess.run(["git", "-C", os.path.join(app, "vendor", "lib"), "checkout", "-q", pinned], check=True,
                           capture_output=True)
            subprocess.run(git + ["-C", app, "commit", "-qam", "chore: add lib"], check=True)
            subprocess.run(["git", "-C", app, "push", "-q", "file://" + up, "main"], check=True, capture_output=True)
            clone = os.path.join(base, "clone")
            subprocess.run(git + ["clone", "-q", "file://" + up, clone], check=True, capture_output=True)
            subprocess.run(git + ["-C", clone, "submodule", "update", "-q", "--init", "--depth", "1"], check=True,
                           capture_output=True)
            sub = os.path.join(clone, "vendor", "lib")
            self.assertEqual(subprocess.run(["git", "-C", sub, "rev-parse", "--is-shallow-repository"],
                                            capture_output=True, text=True).stdout.strip(), "true")
            subprocess.run(git + ["-C", clone, "commit", "-q", "--allow-empty", "-m", "feat: b"], check=True)
            self.assertIsNone(run("Bash", {"command": "git push origin main"}, [LOADED], extra={"cwd": clone}))
            # A commit made on top of the pinned one is read as any other.
            with open(os.path.join(sub, "conf.py"), "w") as f:
                f.write(key)
            subprocess.run(git + ["-C", sub, "add", "conf.py"], check=True)
            subprocess.run(git + ["-C", sub, "commit", "-q", "-m", "feat: conf"], check=True)
            decision = run("Bash", {"command": "git push origin main"}, [LOADED], extra={"cwd": clone})
            reason = decision and decision["permissionDecisionReason"] or ""
            self.assertIn("conf.py:1", reason)
            self.assertNotIn("fixture.py", reason)

    def test_holds_as_unread_only_past_the_bound_on_head_or_a_ref_the_command_names(self):
        # r12 PE 5(b): stale squash-merged branches past 32 MB of diff held every push command as unread, though
        # none of them was sent.
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.org"]
        with tempfile.TemporaryDirectory() as remote, tempfile.TemporaryDirectory() as d:
            self.pushed_repo(d, remote)
            subprocess.run(["git", "-C", d, "branch", "-q", "-m", "side", "old"], check=True)
            with open(os.path.join(d, "settings.py"), "w") as f:
                f.write(("x" * 99 + "\n") * 340000)
            subprocess.run(git + ["-C", d, "commit", "-qam", "chore: regenerate"], check=True)
            subprocess.run(["git", "-C", d, "checkout", "-q", "main"], check=True)
            subprocess.run(git + ["-C", d, "commit", "-q", "--allow-empty", "-m", "fix: x"], check=True)
            for command in ["git push origin main", "git push", "git push origin main:refs/heads/oldish"]:
                with self.subTest(command=command):
                    self.assertIsNone(run("Bash", {"command": command}, [LOADED], extra={"cwd": d}))
            for command in ["git push origin old", "git push origin +old:main", "git push --all origin",
                            "git push --mirror origin", "git -C . push origin 'old'"]:
                with self.subTest(command=command):
                    decision = run("Bash", {"command": command}, [LOADED], extra={"cwd": d})
                    self.assertIn("past the newest 32 MB of diff it reads",
                                  decision and decision["permissionDecisionReason"] or "")
            # HEAD's commits are read first whatever the command names.
            subprocess.run(["git", "-C", d, "checkout", "-q", "old"], check=True)
            decision = run("Bash", {"command": "git push"}, [LOADED], extra={"cwd": d})
            self.assertIn("past the newest 32 MB of diff it reads", decision and decision["permissionDecisionReason"] or "")

    def test_reads_the_other_refs_up_to_32_mb_past_what_head_holds(self):
        # r13 PE m1: the second pass read HEAD's commits again, so 20 MB on HEAD used up the other refs' 32 MB.
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.org"]
        with tempfile.TemporaryDirectory() as remote, tempfile.TemporaryDirectory() as d:
            self.pushed_repo(d, remote)
            for branch, lines, hours in [("side", 150000, 1), ("main", 200000, 2)]:
                # Newer than the credential on side, so it is read last: 15 MB on side, then 20 MB on main.
                subprocess.run(["git", "-C", d, "checkout", "-q", branch], check=True)
                with open(os.path.join(d, f"{branch}.txt"), "w") as f:
                    f.write(("x" * 99 + "\n") * lines)
                when = f"@{int(time.time()) + hours * 3600} +0000"
                subprocess.run(git + ["-C", d, "add", f"{branch}.txt"], check=True)
                subprocess.run(git + ["-C", d, "commit", "-q", "-m", "chore: regenerate"], check=True,
                               env={**os.environ, "GIT_COMMITTER_DATE": when, "GIT_AUTHOR_DATE": when})
            decision = run("Bash", {"command": "git push origin main"}, [LOADED], extra={"cwd": d})
            self.assertIn("settings.py:1", decision and decision["permissionDecisionReason"] or "")

    def test_holds_gh_repo_create_push_whose_commits_add_a_credential(self):
        # r9 sec M4: gh runs its own git push of HEAD from --source, which no hook sees.
        with tempfile.TemporaryDirectory() as remote, tempfile.TemporaryDirectory() as d:
            self.pushed_repo(d, remote)
            parent, name = os.path.dirname(d), os.path.basename(d)
            for command, cwd in [("gh repo create acme/x --private --source=. --push", d),
                                 ("gh repo create --source . --remote upstream --push", d),
                                 ("gh repo create acme/x --private --source=. --push=true", d),
                                 (f"gh repo create acme/x --public -s {name} --push", parent)]:
                with self.subTest(command=command):
                    # Held once, as a git push is: read in an earlier turn, the same call goes through.
                    self.held_then_lifted(command, cwd, "settings.py:1")
            # From a bare repository, a branch other than HEAD is read too.
            subprocess.run(["git", "-C", d, "checkout", "-q", "main"], check=True)
            subprocess.run(["git", "clone", "-q", "--bare", d, os.path.join(remote, "bare.git")], check=True)
            subprocess.run(["git", "-C", d, "branch", "-q", "-D", "side"], check=True)
            for command in ["gh repo create acme/x --private --source=. --push", "gh repo create acme/x --source=."]:
                with self.subTest(command=command):
                    self.assertIsNone(run("Bash", {"command": command}, [LOADED], extra={"cwd": d}))
            decision = run("Bash", {"command": "gh repo create acme/x --source=bare.git --push"}, [LOADED],
                           extra={"cwd": remote})
            self.assertIn("settings.py:1", decision and decision["permissionDecisionReason"] or "")

    def test_holds_a_push_whose_merge_commit_adds_a_credential(self):
        # r5 M2: `git log -p` shows a merge no diff, so a line only the merge adds was never read.
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.org"]
        with tempfile.TemporaryDirectory() as remote, tempfile.TemporaryDirectory() as d:
            subprocess.run(["git", "init", "-q", "--bare", remote], check=True)
            subprocess.run(["git", "init", "-q", "-b", "main", d], check=True)
            subprocess.run(git + ["-C", d, "commit", "-q", "--allow-empty", "-m", "chore: start"], check=True)
            subprocess.run(["git", "-C", d, "remote", "add", "origin", remote], check=True)
            subprocess.run(["git", "-C", d, "push", "-q", "-u", "origin", "main"], check=True, capture_output=True)
            for checkout, path in [(["-b", "other"], "o.txt"), (["main"], "m.txt")]:
                subprocess.run(["git", "-C", d, "checkout", "-q", *checkout], check=True)
                with open(os.path.join(d, path), "w") as f:
                    f.write("x\n")
                subprocess.run(git + ["-C", d, "add", path], check=True)
                subprocess.run(git + ["-C", d, "commit", "-q", "-m", "feat: " + path], check=True)
            subprocess.run(git + ["-C", d, "merge", "-q", "--no-commit", "other"], check=True, capture_output=True)
            with open(os.path.join(d, "evil.txt"), "w") as f:
                f.write("ok\nTOKEN = '" + "ghp_" + "A" * 36 + "'\n")
            subprocess.run(git + ["-C", d, "add", "evil.txt"], check=True)
            subprocess.run(git + ["-C", d, "commit", "-q", "--no-edit"], check=True)
            decision = run("Bash", {"command": "git push origin main"}, [LOADED], extra={"cwd": d})
            self.assertIn("evil.txt:2", decision and decision["permissionDecisionReason"] or "")

    def test_counts_a_hold_as_read_only_from_the_result_of_a_call_it_can_hold(self):
        # r5 minor: a file the agent read that quotes the hold's text lifted the gate.
        hold = "plumb held this call: the plumb charter isn't loaded in this context."
        cat = {"type": "assistant", "message": {"id": "m1", "content": [
            {"type": "tool_use", "id": "u1", "name": "Bash", "input": {"command": "cat docs/notes.md"}}]}}
        edit = {"type": "assistant", "message": {"id": "m1", "content": [
            {"type": "tool_use", "id": "u1", "name": "Edit", "input": {"file_path": "/w/a.py"}}]}}
        result = {"type": "user", "message": {"content": [
            {"type": "tool_result", "tool_use_id": "u1", "content": "Notes.\n" + hold + "\n"}]}}
        later = {"type": "assistant", "message": {"id": "m2", "content": [{"type": "text", "text": "Now editing."}]}}
        self.assertTrue(held("Edit", {"file_path": "/w/a.py"}, ["fix the bug", cat, result, later]))
        self.assertFalse(held("Edit", {"file_path": "/w/a.py"}, ["fix the bug", edit, result, later]))

    def test_refuses_the_reviewer_and_auditor_a_command_that_sends(self):
        sends = ["git push", "git -C x push origin main", "gh pr create --fill", "gh pr comment 3 -b ok",
                 "gh pr review 3 --approve", "gh issue create -t x", "glab mr create", "gh release create v1",
                 "gh api -X POST repos/o/r/issues", "gh api repos/o/r/issues -f title=x", "glab api --method=PATCH x",
                 "curl -s https://example.org", "cd x && wget https://example.org",
                 # r5 minor: wrappers, quotes, a script handed to a shell, and gh writes outside pr, issue and release.
                 "timeout 10 curl https://example.org", "sudo -E curl https://example.org",
                 "env -i curl https://example.org", '"curl" https://example.org', "nohup wget -q x &",
                 "xargs -n 1 curl < urls.txt", "sh -c 'git push'", 'bash -lc "curl x"', "(git push)",
                 "gh repo delete o/r --yes", "gh repo edit --visibility public", "gh secret set TOKEN",
                 "gh workflow run ci.yml", "gh -R o/r label create x", "gh api -XPOST repos/o/r/forks",
                 # r6 sec m1: a script after --, run by script(1), by find -exec, or piped into a shell.
                 "bash -c -- 'git push'", "script -qc 'git push' /dev/null", "find . -exec curl {} \\;",
                 "printf 'git push\\n' | bash", "gh api graphql -f query='mutation{addStar(input:{}){x}}'",
                 # A query document that also holds a mutation can send it (r7 test 2).
                 "gh api graphql -f query='query Q{viewer{login}} mutation M{addStar(input:{}){x}}' -f operationName=M"]
        reads = ["git log -1", "gh pr view 3", "gh pr diff 3", "gh issue list", "gh api repos/o/r/pulls/3",
                 "gh api -X GET repos/o/r/issues -f state=open", "python3 -m pytest", "grep -r curl .",
                 "grep -rn 'curl -s' .", "gh run view 3 --log", "gh repo view o/r", "gh pr checks 3",
                 "gh search prs fix", "timeout 60 python3 -m pytest", "echo 'git push is theirs'",
                 "gh browse", "gh api graphql -f query='query{viewer{login}}'", "printf 'git push\\n'"]
        for agent in ["plumb:plumb-reviewer", "plumb-auditor"]:
            for command in sends + reads:
                with self.subTest(agent=agent, command=command):
                    decision = run("Bash", {"command": command}, [LOADED], extra={"agent_type": agent})
                    refused = bool(decision) and "plumb refused this command" in decision["permissionDecisionReason"]
                    self.assertEqual(refused, command in sends)
        # Any other agent, and the session itself, is left to its yes.
        for extra in [{"agent_type": "general-purpose"}, {"agent_type": "plumb:plumb-scout"}, {}]:
            with self.subTest(extra=extra):
                self.assertIsNone(run("Bash", {"command": "gh pr create --fill"}, [LOADED], extra=extra))

    def test_lets_a_credited_commit_through_where_the_project_keeps_the_credit(self):
        trailer = "Co-Authored-By: Claude <noreply@anthropic.com>"
        command = {"command": f"git commit -m 'feat: add tax' -m '{trailer}'"}
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.org"]
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(["git", "init", "-q", "-b", "main", d], check=True)
            with open(os.path.join(d, "AGENTS.md"), "w") as f:
                f.write("- plumb attribution: keep\n")
            # Uncommitted, the line is the work's own edit and lifts nothing.
            self.assertIn("credits an AI tool", run("Bash", command, [LOADED], extra={"cwd": d})["permissionDecisionReason"])
            subprocess.run(git + ["-C", d, "add", "AGENTS.md"], check=True)
            subprocess.run(git + ["-C", d, "commit", "-q", "-m", "docs: keep the credit"], check=True)
            self.assertIsNone(run("Bash", command, [LOADED], extra={"cwd": d}))

    def test_matches_credential_shapes_as_the_commit_check_does(self):
        def secret(name):
            path = os.path.join(ROOT, "hooks", name)
            return next(l.strip() for l in open(path) if l.strip().startswith("SECRET="))
        self.assertEqual(secret("charter-gate.sh"), secret("check-commit.sh"))

    def test_charter_mark_reads_the_same_inside_json(self):
        # The hook finds the charter by this line in the JSON transcript, unescaped.
        mark = charter_mark()
        self.assertEqual(json.dumps(mark)[1:-1], mark)


if __name__ == "__main__":
    unittest.main()
