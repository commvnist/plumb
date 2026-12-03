"""Tests for plumb/hooks/subagent-start.sh. Run: python3 scripts/test_subagent_start.py"""

import json
import os
import subprocess
import unittest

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

    def test_plumbs_own_agents_load_their_skills_themselves(self):
        for name in ("plumb-reviewer", "plumb:plumb-auditor", "plumb-scout"):
            with self.subTest(name=name):
                self.assertIsNone(run(name))


if __name__ == "__main__":
    unittest.main()
