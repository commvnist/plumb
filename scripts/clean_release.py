"""Removes the owner's handle from a copy of plumb's files, for the release's clean zip.

A redaction removes who wrote the files, never where code is fetched or verified from. A location that
installs, clones or verifies (`<handle>/plumb`, `github.com/<handle>`) becomes `<owner>`, which no account
can hold, so a command copied from the zip fails instead of reaching another account's repository; every
other mention of the handle becomes "maintainer". Exits non-zero if the handle is left anywhere, or if the
redaction made a line point at a "maintainer" account (a "maintainer" followed by a slash that the line didn't
hold before); text that already held one, such as a record quoting this check, is the repository's own.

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


STAND_IN = re.compile(r"(?i)\bmaintainer/")


def problems(before, after, handle):
    found = []
    if re.search(re.escape(handle), after, re.I):
        found.append("owner handle still present")
    # redact() keeps every newline, so line i of each text is the same line.
    if any(len(STAND_IN.findall(a)) > len(STAND_IN.findall(b))
           for b, a in zip(before.split("\n"), after.split("\n"))):
        found.append("the redaction made a location point at a 'maintainer' account")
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
            bad += [f"{path}: {p}" for p in problems(text, new, handle)]
    for line in bad:
        print(line, file=sys.stderr)
    return 1 if bad else 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1], sys.argv[2]))
