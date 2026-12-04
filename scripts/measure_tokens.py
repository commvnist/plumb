"""Measures the real tokens of each text a host re-attaches whole after a compaction: every SKILL.md body (what a
skill load holds, frontmatter left out) and every file beside one. Writes scripts/tokens.lock, from which
scripts/lint_skills.py takes each file's characters per token to bound its size.

A text's tokens are the difference in input tokens between two otherwise identical `claude -p` calls, one with
the text and one without, as the API reports them (no tool, no setting source, no MCP server). It needs the
`claude` command, signed in; each run costs about two cents on Haiku 5.5, whose tokenizer Sonnet 5.5 shares
(measured at 38bef8b: the charter, plumb-build, plumb-ship, plumb-operate and plumb-plan count the same on both).

Usage: python3 scripts/measure_tokens.py [--model claude-haiku-5-5]
"""
import datetime
import json
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SKILLS = os.path.join(ROOT, "plumb", "skills")
LOCK = os.path.join(ROOT, "scripts", "tokens.lock")
ASK = "\n\nReply with the single word OK."


def body(path):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    return text[4:].split("\n---\n", 1)[1] if text.startswith("---\n") else text


def texts():
    """{path relative to the repository: the text a load holds}."""
    found = {}
    for name in sorted(os.listdir(SKILLS)):
        for f in sorted(os.listdir(os.path.join(SKILLS, name))):
            if f.endswith(".md"):
                path = os.path.join(SKILLS, name, f)
                found[os.path.relpath(path, ROOT)] = body(path)
    return found


def input_tokens(text, model, cwd):
    out = subprocess.run(["claude", "-p", "--model", model, "--output-format", "json", "--tools", "",
                          "--setting-sources", "", "--strict-mcp-config"], input=text + ASK, capture_output=True,
                         text=True, cwd=cwd, timeout=300, check=True).stdout
    usage = json.loads(out)["usage"]
    return usage["input_tokens"] + usage["cache_creation_input_tokens"] + usage["cache_read_input_tokens"]


def main():
    model = sys.argv[sys.argv.index("--model") + 1] if "--model" in sys.argv else "claude-haiku-5-5"
    found = texts()
    with tempfile.TemporaryDirectory() as cwd, ThreadPoolExecutor(6) as pool:
        base = list(pool.map(lambda t: input_tokens(t, model, cwd), ["", ""]))
        if base[0] != base[1]:
            sys.exit(f"the empty call measured {base[0]} and {base[1]} tokens: the difference method can't hold")
        tokens = dict(zip(found, pool.map(lambda t: input_tokens(t, model, cwd) - base[0], found.values())))
    lock = {"model": model, "date": datetime.date.today().isoformat(),
            "files": {p: {"chars": len(found[p]), "tokens": tokens[p]} for p in found}}
    with open(LOCK, "w") as f:
        json.dump(lock, f, indent=1)
        f.write("\n")
    for p in found:
        print(f"{p}: {len(found[p])} characters, {tokens[p]} tokens, {len(found[p]) / tokens[p]:.2f} a token")


if __name__ == "__main__":
    main()
