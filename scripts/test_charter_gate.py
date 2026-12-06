"""Tests for plumb/hooks/charter-gate.sh. Run: python3 scripts/test_charter_gate.py"""

import json
import os
import subprocess
import tempfile
import unittest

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


def run(tool, tool_input, transcript_lines, prefix=None, extra=None):
    with tempfile.NamedTemporaryFile("w", prefix=prefix, suffix=".jsonl", delete=False) as t:
        for line in transcript_lines:
            t.write(json.dumps(entry(line), separators=(",", ":")) + "\n")
    try:
        payload = {"hook_event_name": "PreToolUse", "transcript_path": t.name,
                   "tool_name": tool, "tool_input": tool_input, **(extra or {})}
        out = subprocess.run(["sh", HOOK], input=json.dumps(payload), capture_output=True,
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
            with open(os.path.join(d, "clean.txt"), "w") as f:
                f.write("feat(pricing): add tax\n\nWithout this, callers round tax their own way.\n")
            cases = [
                ({"command": "git commit -q -F - <<'EOF'\nfeat: add tax\n\nWhy.\n\n" + trailer + "\nEOF"}, True),
                ({"command": f"git commit -m 'feat: add tax' -m '{trailer}'"}, True),
                ({"command": "git add x && git commit -q -F " + os.path.join(d, "msg.txt")}, True),
                ({"command": "git commit -q -F msg.txt"}, True),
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
        for path in ["/w/.git/plumb/main/2026-12-04T06-00Z", "/home/u/.local/state/plumb/records/shop/main/2026-12-04T06-00Z"]:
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

    def test_holds_once_a_call_that_commits_and_pushes(self):
        # The commit doesn't exist when the hook runs, so nothing could read it before it is sent.
        with tempfile.TemporaryDirectory() as remote, tempfile.TemporaryDirectory() as d:
            self.pushed_repo(d, remote)
            subprocess.run(["git", "-C", d, "checkout", "-q", "main"], check=True)
            command = {"command": "git commit -am 'feat: add key' && git push"}
            reason = run("Bash", command, [LOADED], extra={"cwd": d})["permissionDecisionReason"]
            self.assertIn("commits and pushes in one call", reason)
            self.assertIsNone(run("Bash", {"command": "git commit -am 'feat: add key'"}, [LOADED], extra={"cwd": d}))

    def test_holds_a_push_of_a_ref_other_than_head_that_adds_a_credential(self):
        with tempfile.TemporaryDirectory() as remote, tempfile.TemporaryDirectory() as d:
            self.pushed_repo(d, remote)
            subprocess.run(["git", "-C", d, "checkout", "-q", "main"], check=True)
            for command in ["git push origin side", "git push origin +side:refs/heads/other", "git push --all origin"]:
                with self.subTest(command=command):
                    decision = run("Bash", {"command": command}, [LOADED], extra={"cwd": d})
                    self.assertIn("settings.py:1", decision and decision["permissionDecisionReason"] or "")
            self.assertIsNone(run("Bash", {"command": "git push origin main"}, [LOADED], extra={"cwd": d}))

    def test_holds_a_push_in_the_repository_git_c_or_a_cd_names(self):
        with tempfile.TemporaryDirectory() as remote, tempfile.TemporaryDirectory() as d, \
                tempfile.TemporaryDirectory() as elsewhere:
            self.pushed_repo(d, remote)
            parent, name = os.path.dirname(d), os.path.basename(d)
            for command, cwd in [(f"git -C {d} push", elsewhere), (f"cd '{d}' && git push", elsewhere),
                                 (f"git -C {name} push origin side", parent), (f"cd {name}\ngit push", parent)]:
                with self.subTest(command=command):
                    decision = run("Bash", {"command": command}, [LOADED], extra={"cwd": cwd})
                    self.assertIn("settings.py:1", decision and decision["permissionDecisionReason"] or "")

    def test_refuses_the_reviewer_and_auditor_a_command_that_sends(self):
        sends = ["git push", "git -C x push origin main", "gh pr create --fill", "gh pr comment 3 -b ok",
                 "gh pr review 3 --approve", "gh issue create -t x", "glab mr create", "gh release create v1",
                 "gh api -X POST repos/o/r/issues", "gh api repos/o/r/issues -f title=x", "glab api --method=PATCH x",
                 "curl -s https://example.org", "cd x && wget https://example.org"]
        reads = ["git log -1", "gh pr view 3", "gh pr diff 3", "gh issue list", "gh api repos/o/r/pulls/3",
                 "gh api -X GET repos/o/r/issues -f state=open", "python3 -m pytest", "grep -r curl ."]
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
