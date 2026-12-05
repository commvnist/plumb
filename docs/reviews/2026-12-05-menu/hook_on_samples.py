"""Runs plumb's end-of-turn check (plumb/hooks/check-reply.sh, as committed at the checkout) on each sample's final
reply, written as a transcript in which the charter was loaded, and prints, per sample, whether the hook would send
the reply back and for which of its checks. The samples were made by agents that ran no hooks, so this shows what
the hook would have done, never what a session did after it.

  python3 docs/reviews/2026-12-05-menu/hook_on_samples.py docs/reviews/2026-12-05-menu/samples/*/*.md
"""
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
HOOK = os.path.join(ROOT, "plumb", "hooks", "check-reply.sh")
CHARTER = os.path.join(ROOT, "plumb", "skills", "plumb", "SKILL.md")
CHECKS = {"out of the charter's order": "order", "numbers what the operator may order": "menu",
          "goes on after its labelled lines": "trailing", "as a bold paragraph or a heading": "label-form"}


def held(reply):
    with open(CHARTER) as f:
        charter = f.read()
    with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False, encoding="utf-8") as t:
        t.write(json.dumps({"type": "user", "message": {"content": [{"type": "tool_result", "content": charter}]}}) + "\n")
        t.write(json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": reply}]}},
                           separators=(",", ":"), ensure_ascii=False) + "\n")
    try:
        out = subprocess.run(["sh", HOOK], input=json.dumps({"hook_event_name": "Stop", "transcript_path": t.name}),
                             capture_output=True, text=True, check=True).stdout
    finally:
        os.unlink(t.name)
    reason = json.loads(out)["reason"] if out.strip() else ""
    return [name for phrase, name in CHECKS.items() if phrase in reason]


for path in sys.argv[1:]:
    with open(path) as f:
        reply = f.read().split("## Final reply", 1)[1].strip()
    print(f"{os.path.relpath(path)}\t{', '.join(held(reply)) or 'passes'}")
