"""Every check a change to plumb must pass: the same command locally and in CI.

- Each relative link in the Markdown leads to a file.
- Both plugin manifests carry one version.
- Each file a session loads fits the 5,000 tokens a host gives back of a skill after it compacts a
  conversation, counted at a cautious 1.5 tokens a word, so no rule is silently cut off.
- The tests in scripts/ pass, and each file of them ran at least one.

Usage: python3 scripts/check.py
"""
import glob
import json
import os
import re
import subprocess
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
MAX_WORDS = 3300


def read(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return f.read()


def markdown():
    listed = subprocess.run(["git", "-C", ROOT, "ls-files", "--cached", "--others", "--exclude-standard", "*.md"],
                            check=True, capture_output=True, text=True).stdout.split("\n")
    return [path for path in listed if path and os.path.exists(os.path.join(ROOT, path))]


def broken_links():
    for path in markdown():
        for target in re.findall(r"\]\(([^)#\s]+)[^)]*\)", read(path)):
            if "://" not in target and not target.startswith("mailto:"):
                if not os.path.exists(os.path.join(ROOT, os.path.dirname(path), target)):
                    yield f"{path}: no file at {target}"


def version_mismatch():
    versions = {path: json.loads(read(path))["version"]
                for path in ("plumb/.claude-plugin/plugin.json", "plumb/.codex-plugin/plugin.json")}
    if len(set(versions.values())) > 1:
        yield f"the manifests disagree on the version: {versions}"


def oversized():
    for path in markdown():
        words = len(read(path).split())
        if path.startswith(("plumb/skills/", "plumb/agents/")) and words > MAX_WORDS:
            yield f"{path}: {words} words, over the {MAX_WORDS} a host gives back after compaction"


def failing_tests(ran):
    """What failed; adds each file's count of tests to ran."""
    for path in sorted(glob.glob(os.path.join(ROOT, "scripts", "test_*.py"))):
        done = subprocess.run([sys.executable, path], capture_output=True, text=True)
        if done.returncode:
            yield f"{os.path.basename(path)} failed:\n{done.stderr}"
        count = re.search(r"^Ran (\d+) tests?", done.stderr, re.M)
        ran.append(int(count.group(1)) if count else 0)
        if not ran[-1]:
            yield f"{os.path.basename(path)} ran no tests"
    if not ran:
        yield "no test files found in scripts/"


def main():
    ran = []
    problems = [p for found in (broken_links(), version_mismatch(), oversized(), failing_tests(ran)) for p in found]
    if not markdown():
        problems.append("no Markdown files found to check")
    print("\n".join(problems) or f"all checks pass: {len(markdown())} Markdown files, {sum(ran)} tests")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
