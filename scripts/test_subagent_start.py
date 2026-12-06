"""Tests for plumb/hooks/subagent-start.sh. Run: python3 scripts/test_subagent_start.py"""

import json
import os
import subprocess
import unittest

import hooktest

hooktest.isolate()

HOOK = os.path.join(os.path.dirname(__file__), "..", "plumb", "hooks", "subagent-start.sh")


def run(agent_type, copilot=False):
    env = {k: v for k, v in os.environ.items() if k != "COPILOT_PLUGIN_ROOT"}
    if copilot:
        env["COPILOT_PLUGIN_ROOT"] = "/plugin"
    payload = json.dumps({"hook_event_name": "SubagentStart", "agent_type": agent_type})
    out = subprocess.run(["sh", HOOK], input=payload, capture_output=True, text=True, check=True, env=env).stdout
    return json.loads(out) if out.strip() else None


class SubagentStart(unittest.TestCase):
    def test_tells_any_other_agent_that_plumb_governs_its_work(self):
        out = run("general-purpose")
        self.assertEqual(out["hookSpecificOutput"]["hookEventName"], "SubagentStart")
        self.assertIn("load the `plumb` skill", out["hookSpecificOutput"]["additionalContext"])
        self.assertIn("load the `plumb` skill", run("Explore", copilot=True)["additionalContext"])
        # The brief sets what comes back, and only work the charter governs loads it.
        context = out["hookSpecificOutput"]["additionalContext"]
        self.assertIn("Return what your brief asks, in its shape", context)
        self.assertIn("If your brief asks you to write, change, test or judge code, first load", context)
        self.assertNotIn("end with your runs and findings", context)

    def test_tells_an_agent_whose_software_work_is_no_code_to_load_the_charter(self):
        # The charter governs docs, plans, runbooks and tracker writes as it does code, and work handed to an
        # agent names the skills that govern it.
        context = run("general-purpose")["hookSpecificOutput"]["additionalContext"]
        self.assertIn("load them too where it asks you to write or judge docs, a plan, a runbook or a tracker issue", context)

    def test_a_search_or_read_is_not_told_to_load_the_charter(self):
        # An agent that only searches or reads (Explore) runs commands but writes no code: loading the
        # charter for that costs its whole length and changes nothing it returns.
        context = run("Explore")["hookSpecificOutput"]["additionalContext"]
        self.assertNotIn("run code, load", context)
        self.assertIn("A search or read that only reports back needs neither", context)

    def test_plumbs_own_agents_are_given_only_the_installed_version(self):
        # They load their skills themselves; a Codex copy names the version it was built from.
        with open(os.path.join(os.path.dirname(__file__), "..", "plumb", ".claude-plugin", "plugin.json")) as f:
            version = json.load(f)["version"]
        for name in ("plumb-reviewer", "plumb:plumb-auditor", "plumb-scout"):
            with self.subTest(name=name):
                context = run(name)["hookSpecificOutput"]["additionalContext"]
                self.assertIn(f"plumb {version} is installed", context)
                self.assertNotIn("load the `plumb` skill", context)


if __name__ == "__main__":
    unittest.main()
