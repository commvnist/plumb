"""Removes the owner's handle from a copy of plumb's files, for the release's clean zip.

A redaction removes who wrote the files, never where code is fetched or verified from. A location that
installs, clones or verifies (`<handle>/plumb`, `github.com/<handle>`) becomes `<owner>`, which no account
can hold, so a command copied from the zip fails instead of reaching another account's repository; every
other mention of the handle becomes "maintainer". Exits non-zero if the handle is left anywhere, or if any
location points at a `maintainer/` account.

Usage: python3 scripts/clean_release.py DIR HANDLE
"""
import os
import re
import sys


def redact(text, handle):
    h = re.escape(handle)
    text = re.sub(rf"(?i)github\.com/{h}\b", "github.com/<owner>", text)
    text = re.sub(rf"(?i)\b{h}/", "<owner>/", text)
    return re.sub(rf"(?i)\b{h}\b", "maintainer", text)


def problems(text, handle):
    found = []
    if re.search(re.escape(handle), text, re.I):
        found.append("owner handle still present")
    if re.search(r"(?i)\bmaintainer/", text):
        found.append("a location points at a 'maintainer' account")
    return found


def main(root, handle):
    bad = []
    for folder, _, files in os.walk(root):
        for name in files:
            path = os.path.join(folder, name)
            try:
                with open(path, encoding="utf-8") as f:
                    text = f.read()
            except (UnicodeDecodeError, OSError):
                continue
            new = redact(text, handle)
            if new != text:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(new)
            bad += [f"{path}: {p}" for p in problems(new, handle)]
    for line in bad:
        print(line, file=sys.stderr)
    return 1 if bad else 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1], sys.argv[2]))
