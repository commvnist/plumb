"""Runs plumb's end-of-turn check (plumb/hooks/check-reply.sh, as committed at the checkout) on each sample's final
reply alone, written as a transcript in which the charter was loaded, and prints each sample it sends back for a
menu line that runs several numbered items in one line, then how many of how many it sent back.

  python3 docs/reviews/2026-12-05-ux/crowded_on_samples.py docs/reviews/2026-12-05-menu/samples/*/*.md \
    docs/reviews/2026-12-05-ux/samples/*/*.md
"""
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
HOOK = os.path.join(ROOT, "plumb", "hooks", "check-reply.sh")
CHARTER = os.path.join(ROOT, "plumb", "skills", "plumb", "SKILL.md")


def crowded(reply):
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
    return "runs several numbered items in one line" in out


def main(paths):
    hits = 0
    for path in sorted(paths):
        with open(path) as f:
            reply = f.read().split("## Final reply\n", 1)[1].strip()
        if crowded(reply):
            hits += 1
            print(os.path.relpath(path, ROOT))
    print(f"{hits} of {len(paths)} sent back")


if __name__ == "__main__":
    main(sys.argv[1:])
