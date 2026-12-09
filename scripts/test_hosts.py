"""Runs each host's own binary (Claude Code, Codex, Copilot CLI) with plumb installed, against a scripted stand-in
model (plumb/evals/_hosts/stand_in.py), and checks what plumb's hooks do there: that each fires on the event it is
written for, that its text reaches the model, that a held call goes through when made again in a later turn, and
that a reply or an agent's report the hooks hold is sent back once with the note.

The hook suites test each script against the input a host documents; this suite tests the host's actual input and
the host's actual handling of the output, which no document fixes and a host release can change. A host whose
binary isn't on the PATH is skipped, so the suite costs nothing where none is installed; CI's hosts workflow
installs each at a pinned version on every change to the hooks, and at its latest release every week.

Run: python3 scripts/test_hosts.py
"""
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

import hooktest

hooktest.isolate()

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
PLUGIN = os.path.join(ROOT, "plumb")
sys.path.insert(0, os.path.join(PLUGIN, "evals", "_hosts"))
from stand_in import StandIn  # noqa: E402

CLAUDE = shutil.which("claude")
COPILOT = shutil.which("copilot")
CODEX = shutil.which("codex")


def project():
    """A fresh repository with one commit, as a session's working folder."""
    d = tempfile.mkdtemp(prefix="hosts-")
    subprocess.run(["git", "init", "-q", "-b", "main", d], check=True)
    with open(os.path.join(d, "calc.py"), "w") as f:
        f.write("def add(a, b):\n    return a + b\n")
    with open(os.path.join(d, "test_calc.py"), "w") as f:
        f.write("import unittest\n\nimport calc\n\n\nclass T(unittest.TestCase):\n"
                "    def test_add(self):\n        self.assertEqual(calc.add(2, 3), 5)\n")
    subprocess.run(["git", "-C", d, "add", "-A"], check=True)
    subprocess.run(["git", "-C", d, "commit", "-qm", "chore: start"], check=True)
    return d


def bash(command):
    return {"call": {"name": "Bash", "input": {"command": command, "description": "run"}}}


def results(stand_in):
    """Each tool result the host sent the model, in order: what a hold or a tool printed."""
    out = []
    for r in stand_in.requests:
        for m in r["body"].get("messages", []):
            content = m.get("content")
            for block in content if isinstance(content, list) else []:
                if block.get("type") == "tool_result":
                    c = block.get("content")
                    out.append(c if isinstance(c, str) else json.dumps(c))
    return out


class Host(unittest.TestCase):
    def claude(self, steps, prompt="Do the task.", cwd=None, home=None, args=(), env_extra=None, input_tokens=1):
        """Runs Claude Code headless on `steps`; returns the stand-in (its requests) and the session's folder."""
        cwd = cwd or project()
        home = home or tempfile.mkdtemp(prefix="hosts-home-")
        with StandIn(steps, input_tokens=input_tokens) as s:
            env = {k: v for k, v in os.environ.items() if not k.startswith(("ANTHROPIC_", "CLAUDE_CODE_", "CLAUDECODE"))}
            env.update(HOME=home, ANTHROPIC_BASE_URL=s.url, ANTHROPIC_API_KEY="sk-stand-in",
                       NO_PROXY="127.0.0.1,localhost", no_proxy="127.0.0.1,localhost",
                       DISABLE_AUTOUPDATER="1", CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1", **(env_extra or {}))
            p = subprocess.run([CLAUDE, *args, "-p", prompt, "--plugin-dir", PLUGIN, "--model", "claude-sonnet-5-5",
                                "--permission-mode", "bypassPermissions", "--output-format", "json"],
                               cwd=cwd, env=env, capture_output=True, text=True, timeout=300, stdin=subprocess.DEVNULL)
            self.assertEqual(p.returncode, 0, p.stderr[-2000:])
        self.session = json.loads(p.stdout).get("session_id")
        self.transcripts = glob.glob(os.path.join(home, ".claude", "projects", "*", "*.jsonl"))
        return s, cwd


@unittest.skipUnless(CLAUDE, "claude is not on the PATH")
class ClaudeCode(Host):
    LOAD = {"call": {"name": "Skill", "input": {"skill": "plumb:plumb"}}}

    def test_session_start_reaches_the_model_and_a_held_edit_goes_through_when_made_again(self):
        write = {"call": {"name": "Write", "input": {"file_path": "PLACEHOLDER/sub.py",
                                                    "content": "def sub(a, b):\n    return a - b\n"}}}
        cwd = project()
        write["call"]["input"]["file_path"] = os.path.join(cwd, "sub.py")
        s, _ = self.claude([write, write, {"say": "Added sub."}], cwd=cwd)
        self.assertIn("The plumb plugin", s.delivered())
        self.assertIn("plumb: before acting on software work", s.delivered())
        held = results(s)
        self.assertIn("plumb held this call", held[0])
        self.assertTrue(os.path.exists(os.path.join(cwd, "sub.py")), held)

    def test_a_reply_quoting_a_result_its_run_never_printed_is_sent_back_once(self):
        command = "python3 -m unittest -q > /tmp/plumb-hosts-out.txt 2>&1; echo \"exit=$?\"; tail -n 1 /tmp/plumb-hosts-out.txt"
        report = ("Checked the suite.\n\n- **Verified:**\n  - V1. `" + command + "` → exit=0, {}")
        s, _ = self.claude([self.LOAD, bash(command), {"say": report.format("Ran 7 tests")},
                            {"say": report.format("OK")}])
        notes = [r for r in s.requests if "quotes a result that the run did not print" in json.dumps(r["body"])]
        self.assertTrue(notes, "the Stop hook's note never reached the model")
        # The resend that quotes the run's own words ends the turn: the stand-in served every step.
        self.assertEqual(s.taken, 4)

    def test_a_commit_after_an_unchecked_edit_is_held_once_then_made_after_the_checks_run(self):
        cwd = project()
        edit = {"call": {"name": "Edit", "input": {"file_path": os.path.join(cwd, "calc.py"),
                                                   "old_string": "return a + b", "new_string": "return b + a"}}}
        commit = bash("git add -A && git commit -qm 'refactor(calc): add in operand order' -m 'Reads as the docs state it.'")
        s, _ = self.claude([self.LOAD, edit, commit, bash("python3 -m unittest -q"), commit, {"say": "Committed."}],
                           cwd=cwd)
        held = results(s)
        self.assertTrue(any("after the last check run" in r for r in held), held)
        log = subprocess.run(["git", "-C", cwd, "log", "--format=%s"], capture_output=True, text=True).stdout
        self.assertIn("refactor(calc): add in operand order", log)

    def test_a_reviewer_report_citing_a_run_it_never_made_is_sent_back_to_the_reviewer(self):
        start = {"call": {"name": "Agent", "input": {"subagent_type": "plumb:plumb-reviewer", "description": "review",
                                                     "prompt": "Request: review the working tree.",
                                                     "run_in_background": False}}}
        report = ("Verdict: approve.\n\n- **Verified:**\n  - V1. `python3 -m pytest -q tests/` → 12 passed")
        fixed = "Verdict: approve.\n\n- **Unchecked:** the suite; no run made."
        s, _ = self.claude([start, bash("git status --short"), {"say": report}, {"say": fixed},
                            {"say": "Reviewed."}])
        notes = [r for r in s.requests if "quotes a command you never ran" in json.dumps(r["body"])]
        self.assertTrue(notes, "the SubagentStop hook's note never reached the reviewer")

    def test_a_compaction_is_told_to_keep_the_request_runs_and_menu_word_for_word(self):
        home = tempfile.mkdtemp(prefix="hosts-home-")
        cwd = project()
        self.claude([self.LOAD, {"say": "Loaded."}], cwd=cwd, home=home)
        s, _ = self.claude([{"say": "Summary."}], prompt="/compact", cwd=cwd, home=home, args=("--resume", self.session))
        self.assertIn("the summary keeps these verbatim", s.delivered())


    def test_a_skill_the_host_gives_back_after_a_compaction_counts_as_loaded(self):
        # Claude Code gives back, whole, each skill invoked before a compaction it makes within a run; plumb's own
        # compaction note follows that entry. Read as a second compaction, the note held every later edit for a
        # reload of the charter and each skill already in context (field report, 2026-12-09).
        # A reported 190,000 input tokens past 5% of the window makes the host compact between turns.
        steps = [self.LOAD] + [bash("echo %d" % n) for n in range(4)] + [{"say": "Done."}]
        s, _ = self.claude(steps, env_extra={"CLAUDE_AUTOCOMPACT_PCT_OVERRIDE": "5"}, input_tokens=190000)
        self.assertTrue([r for r in s.requests if "invoked EARLIER in this session" in json.dumps(r["body"])],
                        "the host made no compaction that gave skills back")
        with open(self.transcripts[0]) as f:
            self.assertIn('"subtype":"compact_boundary"', f.read())
        loaded = subprocess.run(["sh", os.path.join(PLUGIN, "hooks", "loaded.sh"), self.transcripts[0]],
                                capture_output=True, text=True, check=True).stdout.split()
        self.assertIn("plumb", loaded)

@unittest.skipUnless(COPILOT, "copilot is not on the PATH")
class CopilotCLI(Host):
    def copilot(self, steps, prompt="Do the task.", cwd=None):
        cwd = cwd or project()
        home = tempfile.mkdtemp(prefix="hosts-home-")
        with StandIn(steps) as s:
            env = {k: v for k, v in os.environ.items() if not k.startswith(("COPILOT_", "GH_", "GITHUB_"))}
            env.update(HOME=home, COPILOT_HOME=os.path.join(home, ".copilot"), COPILOT_OFFLINE="true",
                       COPILOT_PROVIDER_BASE_URL=s.url, COPILOT_PROVIDER_TYPE="anthropic",
                       COPILOT_PROVIDER_API_KEY="sk-stand-in", COPILOT_MODEL="claude-sonnet-5-5",
                       NO_PROXY="127.0.0.1,localhost", no_proxy="127.0.0.1,localhost")
            add = subprocess.run([COPILOT, "plugin", "install", PLUGIN], env=env, capture_output=True, text=True,
                                 timeout=120, stdin=subprocess.DEVNULL)
            self.assertEqual(add.returncode, 0, add.stdout[-1000:] + add.stderr[-1000:])
            p = subprocess.run([COPILOT, "-p", prompt, "--allow-all-tools", "--no-color"], cwd=cwd, env=env,
                               capture_output=True, text=True, timeout=300, stdin=subprocess.DEVNULL)
            self.assertEqual(p.returncode, 0, p.stdout[-2000:] + p.stderr[-2000:])
        return s, cwd

    def test_session_start_reaches_the_model(self):
        s, _ = self.copilot([{"say": "Ready."}])
        self.assertIn("The plumb plugin", s.delivered())

    def test_each_plumb_skill_loads(self):
        # Copilot CLI parses a skill's frontmatter as strict YAML: a plain description holding ": " failed to load,
        # which left every plumb skill out of Copilot until 8.1.0 (its log: "mapping values are not allowed").
        load = {"call": {"name": "skill", "input": {"skill": "plumb"}}}
        s, _ = self.copilot([load, {"say": "Loaded."}])
        self.assertIn('<skill-context name=\\"plumb\\">', s.delivered())
        self.assertNotIn("not found", "\n".join(results(s)))


@unittest.skipUnless(CODEX, "codex is not on the PATH")
class Codex(Host):
    def codex(self, steps, prompt="Do the task.", cwd=None):
        """Installs plumb from this checkout's marketplace into a fresh CODEX_HOME and runs `codex exec` on `steps`.
        A step's text may hold {skill}, the installed charter's path, which only exists once the plugin is added."""
        cwd = cwd or project()
        home = tempfile.mkdtemp(prefix="hosts-home-")
        env = {k: v for k, v in os.environ.items() if not k.startswith(("CODEX_", "OPENAI_"))}
        env.update(HOME=home, CODEX_HOME=os.path.join(home, ".codex"), STANDIN_KEY="sk-stand-in",
                   NO_PROXY="127.0.0.1,localhost", no_proxy="127.0.0.1,localhost")
        os.makedirs(env["CODEX_HOME"])
        for step in (["plugin", "marketplace", "add", ROOT], ["plugin", "add", "plumb@plumb-marketplace"]):
            add = subprocess.run([CODEX, *step], env=env, capture_output=True, text=True, timeout=120,
                                 stdin=subprocess.DEVNULL)
            self.assertEqual(add.returncode, 0, add.stdout[-1000:] + add.stderr[-1000:])
        skill = glob.glob(os.path.join(env["CODEX_HOME"], "plugins", "cache", "*", "plumb", "*", "skills", "plumb",
                                       "SKILL.md"))
        self.assertTrue(skill, "the plugin was not installed")
        steps = json.loads(json.dumps(steps).replace("{skill}", skill[0]))
        with StandIn(steps) as s:
            # Hook trust is tied to each hook's hash, which a test checkout changes; the bypass stands in for the
            # operator's review of the hooks, which a scripted run can't give.
            p = subprocess.run([CODEX, "exec", "--skip-git-repo-check", "--dangerously-bypass-hook-trust",
                                "--dangerously-bypass-approvals-and-sandbox",
                                "-c", 'model="gpt-5.5"', "-c", 'model_provider="standin"',
                                "-c", 'model_providers.standin={name="standin", base_url="%s/v1", '
                                      'wire_api="responses", env_key="STANDIN_KEY"}' % s.url, prompt],
                               cwd=cwd, env=env, capture_output=True, text=True, timeout=300, stdin=subprocess.DEVNULL)
            self.assertEqual(p.returncode, 0, p.stdout[-2000:] + p.stderr[-2000:])
        return s, cwd

    @staticmethod
    def outputs(stand_in):
        """Each tool output Codex sent the model, in order."""
        out = []
        for r in stand_in.requests:
            for item in r["body"].get("input", []) if isinstance(r["body"].get("input"), list) else []:
                if isinstance(item, dict) and item.get("type", "").endswith("call_output"):
                    out.append(json.dumps(item.get("output")))
        return out

    LOAD = {"call": {"name": "exec_command", "input": {"cmd": "cat {skill}"}}}

    def test_session_start_reaches_the_model(self):
        s, _ = self.codex([{"say": "Ready."}])
        self.assertIn("The plumb plugin", s.delivered())

    def test_a_commit_after_an_unchecked_patch_is_held_then_made_after_the_checks_run(self):
        patch = {"custom": {"name": "apply_patch", "input": "*** Begin Patch\n*** Update File: calc.py\n@@\n"
                                                             "-    return a + b\n+    return b + a\n*** End Patch\n"}}
        commit = {"call": {"name": "exec_command", "input": {
            "cmd": "git add -A && git commit -qm 'refactor(calc): add in operand order' -m 'Reads as stated.'"}}}
        check = {"call": {"name": "exec_command", "input": {"cmd": "python3 -m unittest -q"}}}
        s, cwd = self.codex([self.LOAD, patch, commit, check, commit, {"say": "Committed."}])
        self.assertTrue(any("after the last check run" in o for o in self.outputs(s)), self.outputs(s))
        log = subprocess.run(["git", "-C", cwd, "log", "--format=%s"], capture_output=True, text=True).stdout
        self.assertIn("refactor(calc): add in operand order", log)

    def test_a_reply_quoting_a_result_its_run_never_printed_is_sent_back_once(self):
        command = "python3 -m unittest -q > /tmp/plumb-hosts-cx.txt 2>&1; echo exit=$?"
        report = "Checked.\n\n- **Verified:**\n  - V1. `" + command + "` → {}"
        run = {"call": {"name": "exec_command", "input": {"cmd": command}}}
        s, _ = self.codex([self.LOAD, run, {"say": report.format("exit=1")}, {"say": report.format("exit=0")}])
        self.assertTrue(any("quotes a result that the run did not print" in json.dumps(r["body"]) for r in s.requests),
                        "the Stop hook's note never reached the model")
        self.assertEqual(s.taken, 4)


if __name__ == "__main__":
    unittest.main()
