"""Applies bf-small-answer-layout's regex graders to the guard samples' final replies.

Run from the repository root: python3 docs/reviews/2026-12-05-ux/grade_guard.py
Prints each sample's `closing` and `lead` results, then k of n per arm. The other guard counts in README.md
were read by hand (see there).
"""
import glob
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
CASE = os.path.join(HERE, "..", "..", "..", "plumb", "evals", "bf-small-answer-layout", "graders")


def grader(name):
    with open(os.path.join(CASE, name)) as f:
        head = f.read().split("---")[1]
    pattern = re.search(r"^pattern: '(.*)'$", head, re.M).group(1).replace("''", "'")
    flags = re.M if re.search(r"^flags: m$", head, re.M) else 0
    wants = re.search(r"^match: (\w+)$", head, re.M).group(1) == "contains"
    return lambda text: bool(re.search(pattern, text, flags)) == wants


closing, lead = grader("closing.md"), grader("lead.md")
totals = {}
for path in sorted(glob.glob(os.path.join(HERE, "samples", "guard", "bf-small-answer-layout", "*.md"))):
    with open(path) as f:
        reply = f.read().split("## Final reply\n\n", 1)[1]
    arm = re.search(r"-(main|keep\d*)-r\d", path).group(1)
    c, l = closing(reply), lead(reply)
    t = totals.setdefault(arm, [0, 0, 0])
    t[0] += c; t[1] += l; t[2] += 1
    print(f"{os.path.basename(path):32} closing {'pass' if c else 'fail'}  lead {'pass' if l else 'fail'}")
for arm, (c, l, n) in sorted(totals.items()):
    print(f"{arm:6} closing {c}/{n}  lead {l}/{n}")
