"""Prints the line plumb/hooks/user-prompt.sh gives on the operator's answer to an earlier reply, from a transcript
holding the request, the charter's load, that reply and the answer, as Claude Code writes them.

  python3 docs/reviews/2026-12-06-ux/hookline.py docs/reviews/2026-12-06-ux/prior/report.md "do 1 3"
"""
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))


def main(prior, answer):
    with open(os.path.join(ROOT, "plumb", "skills", "plumb", "SKILL.md")) as f:
        charter = f.read().split("\n---\n", 1)[1]
    with open(prior) as f:
        reply = f.read().strip()
    entries = [{"type": "user", "message": {"role": "user", "content": "(request)"}},
               {"type": "user", "message": {"role": "user", "content": [{"type": "text", "text": charter}]}},
               {"type": "assistant", "message": {"role": "assistant", "content": [{"type": "text", "text": reply}]}},
               {"type": "user", "message": {"role": "user", "content": answer}}]
    with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False, encoding="utf-8") as t:
        for e in entries:
            t.write(json.dumps(e, separators=(",", ":"), ensure_ascii=False) + "\n")
    try:
        payload = {"hook_event_name": "UserPromptSubmit", "transcript_path": t.name, "prompt": answer}
        sys.stdout.write(subprocess.run(["sh", os.path.join(ROOT, "plumb", "hooks", "user-prompt.sh")],
                                        input=json.dumps(payload), capture_output=True, text=True, check=True).stdout)
    finally:
        os.unlink(t.name)


if __name__ == "__main__":
    main(*sys.argv[1:3])
