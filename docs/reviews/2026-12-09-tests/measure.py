"""Counts what each sample added to the test suite, from its saved change applied to the fixture.

For each samples/<arm>-<scenario>-<model>-<n>/change.diff: copy fixture/ to a scratch directory, apply the diff,
and count the test cases pytest collects there, less the fixture's own 4, and the lines the diff adds under
tests/. For scenario s1 (a bug fix) it also runs the sample's tests against the fixture's code, which holds the
bug, and reports how many fail there. Prints one row per sample, then the totals per arm and scenario.

Usage: python3 docs/reviews/2026-12-09-tests/measure.py   (needs pytest)
"""
import collections
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
FIXTURE = os.path.join(HERE, "fixture")
BASE_CASES = 4
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")


def collected(root):
    out = subprocess.run([sys.executable, "-m", "pytest", "-q", "--collect-only", "-p", "no:cacheprovider"],
                         cwd=root, capture_output=True, text=True, env=ENV).stdout
    return sum(1 for line in out.splitlines() if "::" in line)


def failed_on_fixture_code(root):
    """The sample's tests run against the fixture's code (the code before any fix)."""
    with tempfile.TemporaryDirectory() as old:
        shutil.copytree(FIXTURE, old, dirs_exist_ok=True)
        shutil.rmtree(os.path.join(old, "tests"))
        shutil.copytree(os.path.join(root, "tests"), os.path.join(old, "tests"))
        out = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"],
                             cwd=old, capture_output=True, text=True, env=ENV).stdout
    last = out.strip().splitlines()[-1] if out.strip() else ""
    return last


def test_lines(diff):
    lines, in_tests = 0, False
    for line in diff.splitlines():
        if line.startswith("diff --git"):
            in_tests = " b/tests/" in line
        elif in_tests and line.startswith("+") and not line.startswith("+++") and line[1:].strip():
            lines += 1
    return lines


def main():
    totals = collections.defaultdict(lambda: [0, 0, 0, 0])
    for name in sorted(os.listdir(os.path.join(HERE, "samples"))):
        arm, scenario, model, _ = name.split("-")
        with open(os.path.join(HERE, "samples", name, "change.diff"), encoding="utf-8") as f:
            diff = f.read()
        with tempfile.TemporaryDirectory() as root:
            shutil.copytree(FIXTURE, root, dirs_exist_ok=True)
            if diff.strip():
                subprocess.run(["git", "apply", "--whitespace=nowarn", "-"], cwd=root, input=diff, text=True,
                               check=True)
            cases = collected(root) - BASE_CASES
            extra = f" on-fixture-code: {failed_on_fixture_code(root)}" if scenario == "s1" else ""
        lines = test_lines(diff)
        print(f"{name:18} cases_added={cases:3} test_lines_added={lines:4}{extra}")
        for key in ((arm, scenario), (arm, model), (arm, "all")):
            t = totals[key]
            t[0] += cases
            t[1] += lines
            t[2] += 1
            t[3] += cases == 0
    print()
    for group in ["s1", "s2", "s3", "s4", "s5", "s6", "s7", "haiku", "sonnet", "all"]:
        m, n = totals[("main", group)], totals[("new", group)]
        print(f"{group:7} main: {m[0]:3} cases, {m[1]:4} lines, {m[3]} of {m[2]} runs with none"
              f"  |  new: {n[0]:3} cases, {n[1]:4} lines, {n[3]} of {n[2]} runs with none")


if __name__ == "__main__":
    main()
