"""Writes plumb/skills/plumb/checklist.md from the charter beside it, so the index can't drift from the rules.

The checklist is one screen: each rule's number and title, then the names of the report's form lines and labels,
in the charter's order. It points into the charter and never stands in for it.

Usage: python3 scripts/build_checklist.py [--check]
  --check  write nothing; fail if the checklist is missing or out of date (run in CI).
"""
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
CHARTER = os.path.join(ROOT, "plumb", "skills", "plumb", "SKILL.md")
CHECKLIST = os.path.join(ROOT, "plumb", "skills", "plumb", "checklist.md")
HEAD = """# Plumb: checklist

Generated from the charter, `SKILL.md` beside this file; edit the charter, never this file. Each line indexes a rule
or a part of the report: walk them before each report, and read the charter's text for each one the work touches.
This index carries none of the rules' content, so it never replaces loading the charter whole.
"""


def build(charter):
    rules = re.findall(r"^(\d+)\. \*\*(.+?)\*\*", charter, re.M)
    output = charter.split("\n## Output\n", 1)[1]
    form, labels = output.split("\nEvery reply whose skill gives it no template", 1)
    names = lambda text: re.findall(r"^- \*\*([^*]+?):\*\*", text, re.M)
    if not rules or not names(form) or not names(labels):
        sys.exit("build_checklist: the charter's rules or Output lines weren't found")
    lines = [HEAD, "## Rules\n"]
    lines += [f"{n}. {title.rstrip(':,.')}" for n, title in rules]
    lines += ["", "## Output\n", "Form: " + ", ".join(names(form)) + ".", "",
              "Report lines, in order: " + ", ".join(names(labels)) + "."]
    return "\n".join(lines) + "\n"


def main():
    with open(CHARTER) as f:
        want = build(f.read())
    if "--check" in sys.argv[1:]:
        have = open(CHECKLIST).read() if os.path.exists(CHECKLIST) else None
        if have != want:
            sys.exit("plumb/skills/plumb/checklist.md is out of date: run python3 scripts/build_checklist.py")
        return
    with open(CHECKLIST, "w") as f:
        f.write(want)


if __name__ == "__main__":
    main()
