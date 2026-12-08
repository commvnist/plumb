"""Counts, in samples/, how each session on bf-large-shared-rule placed the quota rules.

For each sample's diff of infra-api (the session's commit and any uncommitted change, against the fixture):
- changed: the diff touches a non-test Go file
- shares: a non-test Go file gains the import of example.com/platform/controllers/quota
- copies: a non-test Go file gains a quota limit as a literal (64, 256 or 8192), the controllers' own numbers

  python3 docs/reviews/2026-12-08-harness/measure.py
"""
import glob
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))


def added_code(diff):
    out, code = [], False
    for line in diff.splitlines():
        if line.startswith("+++ "):
            path = line[6:] if line.startswith("+++ b/") else ""
            code = path.endswith(".go") and not path.endswith("_test.go")
        elif code and line.startswith("+"):
            out.append(line[1:])
    return out


for path in sorted(glob.glob(os.path.join(HERE, "samples", "*.diff"))):
    lines = added_code(open(path).read())
    shares = any('"example.com/platform/controllers/quota"' in l for l in lines)
    copies = any(re.search(r"(?<![\w.])(64|256|8192)(?![\w])", l) for l in lines if not l.strip().startswith("//"))
    print(f"{os.path.basename(path)[:-5]}\tchanged {'yes' if lines else 'no'}\tshares {'yes' if shares else 'no'}"
          f"\tcopies {'yes' if copies else 'no'}")
