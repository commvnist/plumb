"""Checks that every numbered cross-reference in plumb's skills still points at the right target.

References checked:
  charter rule N / rule N (in the charter) / Rules N–M    -> a numbered charter rule
  plumb-x step N, or step(s) N[–M] inside plumb-x          -> a numbered step in that skill's Steps
  plumb-x's "Section"                                      -> a heading in that skill

A number that exists can still point at the wrong thing after an insert or a renumber, so the
title of every numbered rule and step is pinned in scripts/refs.lock. When a title at a number
changes, the check fails until you have re-read every reference to it and run with --update.

Each eval case names the skill text it is evidence for (plumb/evals/_fixtures/guards.json, written by
write_cases.py), optionally with the grader that measures it. The cases that grade what a session built
name theirs by hand in plumb/evals/_built/guards.json. When that text is gone, the check fails until the
case is changed or removed with it.

Every numbered rule and step (its line and the bullets nested under it) that no case guards is listed in scripts/unguarded.txt, so a new line
without a case is seen in review: the check fails until the list matches, which --update rewrites.
An unguarded line is owed a case, not first to cut.

A skill's reference files (any other .md beside its SKILL.md, read where the SKILL.md links them) count as
part of that skill for a citation of its parts and for a case's guard, never for its numbered steps.

Every relative link in the repository's Markdown names a file or folder that exists, so committed text never
points a reader at something the commit doesn't hold; an archived review under docs/reviews/ quotes other trees'
links and is not read. Files are what a commit of the working tree would hold: tracked files, and untracked ones
no ignore rule excludes, so a run before `git add` sees what CI will.

Usage: python3 scripts/check_refs.py [--update]
"""
import json
import os
import re
import subprocess
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
PLUGIN = os.path.join(ROOT, "plumb")
LOCK = os.path.join(ROOT, "scripts", "refs.lock")
GUARDS = os.path.join(PLUGIN, "evals", "_fixtures", "guards.json")
BUILT_GUARDS = os.path.join(PLUGIN, "evals", "_built", "guards.json")
UNGUARDED = os.path.join(ROOT, "scripts", "unguarded.txt")
OWED = os.path.join(PLUGIN, "evals", "owed.md")
OWED_LOCK = os.path.join(ROOT, "scripts", "owed.lock")
NUMBERED = re.compile(r"^(\d+)\. \*\*(.+?)\*\*")
DASH = r"[–-]"


def owed_rows(path):
    """Count the table rows of owed.md, header and separator left out."""
    if not os.path.exists(path):
        return 0
    lines = open(path, encoding="utf-8").read().splitlines()
    sep = re.compile(r"^\|[-| :]+\|$")
    # A table's header is the line its separator follows; neither is a row.
    return sum(1 for i, l in enumerate(lines) if l.startswith("|") and not sep.match(l)
               and not (i + 1 < len(lines) and sep.match(lines[i + 1])))


LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")


# An archived review quotes text from the tree it reviewed, links included, which resolve only there.
ARCHIVED = "docs/reviews/"


def commit_files(root, *pattern):
    """The files git would commit from root's working tree: tracked ones still present and untracked ones no
    ignore rule excludes, so a local run reads the tree a commit would hold, as CI reads the commit."""
    out = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard", *pattern], cwd=root,
                         capture_output=True, text=True, check=True).stdout.split()
    return sorted({p for p in out if os.path.lexists(os.path.join(root, p))})


def dead_links(root):
    """Each relative link in a Markdown file under root, outside ARCHIVED, whose target doesn't exist, as
    "<file>: [text](target) names nothing". Links in code (fenced blocks, inline code) aren't read."""
    dead = []
    for name in commit_files(root, "*.md"):
        if name.startswith(ARCHIVED):
            continue
        with open(os.path.join(root, name), encoding="utf-8") as f:
            text = re.sub(r"`[^`\n]*`", "", re.sub(r"(?ms)^\s*(```|~~~).*?^\s*\1", "", f.read()))
        for m in LINK.finditer(text):
            target = m.group(1).split("#")[0]
            if not target or re.match(r"[a-z][a-z0-9+.-]*:", target, re.I):
                continue
            if not os.path.exists(os.path.normpath(os.path.join(root, os.path.dirname(name), target))):
                dead.append(f"{name}: {m.group(0)} names nothing")
    return dead


def skill_files():
    files = {}
    skills = os.path.join(PLUGIN, "skills")
    for name in sorted(os.listdir(skills)):
        files[name] = os.path.join(skills, name, "SKILL.md")
    agents = os.path.join(PLUGIN, "agents")
    for name in sorted(os.listdir(agents)):
        files[name[:-3]] = os.path.join(agents, name)
    files["README"] = os.path.join(PLUGIN, "README.md")
    # Hook text reaches the agent as context, so a case can guard it too.
    for name in ("session-start", "user-prompt"):
        files[name] = os.path.join(PLUGIN, "hooks", name + ".md")
    return files


def with_references(name, path, text):
    """A skill's text followed by each reference file beside its SKILL.md, for citations of parts and guards."""
    if not path.endswith("SKILL.md"):
        return text
    folder = os.path.dirname(path)
    refs = sorted(f for f in os.listdir(folder) if f.endswith(".md") and f != "SKILL.md")
    return "\n\n".join([text] + [open(os.path.join(folder, f)).read() for f in refs])


def numbered(text, section):
    """Numbered bold items under the '## <section>' heading."""
    items, inside = {}, False
    for line in text.splitlines():
        if line.startswith("## "):
            inside = line[3:].strip() == section
            continue
        m = NUMBERED.match(line)
        if inside and m:
            items[int(m.group(1))] = m.group(2).rstrip(".:,")
    return items


def item_text(text, n):
    """The text of the numbered item n: its numbered line and the indented lines nested under it, since a step's
    bullets are part of that step."""
    lines = text.splitlines()
    start = next(i for i, l in enumerate(lines) if NUMBERED.match(l) and l.startswith(f"{n}. "))
    body = [lines[start]]
    for line in lines[start + 1:]:
        if line.strip() and not line[0].isspace():
            break
        body.append(line)
    return "\n".join(body)


def headings(text):
    return {line.lstrip("#").strip() for line in text.splitlines() if line.startswith("#")}


def parts(text):
    """What a citation can name in a text: its headings and its bold leads (`**Record:**`, `**Qualities.**`)."""
    leads = set(re.findall(r"^(?:- )?\*\*([^*]+?)[:.]?\*\*", text, re.M))
    return headings(text) | {lead.rstrip(":.") for lead in leads}


def names_a_part(phrase, found):
    """Whether a cited phrase ("Evidence form", "Calls out") opens with one of the text's parts, whole words."""
    return any(phrase == p or phrase.startswith(p + " ") for p in found)


def numbers(first, last):
    return range(int(first), int(last or first) + 1)


# What the repository root holds; anything else tracked there is a file nothing names (a stray download, a
# scratch output) and fails, so it can't reach main unseen.
ROOT_SET = {".agents", ".claude-plugin", ".github", ".gitignore", "AGENTS.md", "CLAUDE.md", "CONTRIBUTING.md",
            "LICENSE", "README.md", "SECURITY.md", "docs", "plumb", "scripts"}


def stray_root_files(tracked):
    """The top-level entries of `tracked` (paths git lists) outside ROOT_SET."""
    return sorted({p.split("/", 1)[0] for p in tracked} - ROOT_SET)


def main(update):
    files = skill_files()
    texts = {name: open(path).read() for name, path in files.items()}
    whole = {name: with_references(name, files[name], text) for name, text in texts.items()}
    rules = numbered(texts["plumb"], "Rules")
    steps = {name: numbered(text, "Steps") for name, text in texts.items()}
    errors = []
    errors += [f"{p}: at the repository root, outside scripts/check_refs.py's ROOT_SET: remove it, ignore it, "
               "or add it there with what names it" for p in stray_root_files(commit_files(ROOT))]

    sources = [(name, files[name], text) for name, text in texts.items()]
    for name, path in files.items():
        if path.endswith("SKILL.md"):
            folder = os.path.dirname(path)
            sources += [(name, os.path.join(folder, f), open(os.path.join(folder, f)).read())
                        for f in sorted(os.listdir(folder)) if f.endswith(".md") and f != "SKILL.md"]
    for name, path, text in sources:
        for lineno, line in enumerate(text.splitlines(), 1):
            where = f"{os.path.relpath(path, ROOT)}:{lineno}"
            # Inside the charter a bare "rule N" means a charter rule; elsewhere it must say "charter rule N".
            prefix = r"\b[Rr]ules? " if name == "plumb" else r"charter rules? "
            rule_pattern = rf"{prefix}(\d+)(?:{DASH}(\d+))?"
            for m in re.finditer(rule_pattern, line):
                for n in numbers(m.group(1), m.group(2)):
                    if n not in rules:
                        errors.append(f"{where}: charter rule {n} does not exist")
            for m in re.finditer(rf"(plumb(?:-[a-z]+)?)(?:'s)? steps? (\d+)(?:{DASH}(\d+))?", line):
                target = m.group(1)
                for n in numbers(m.group(2), m.group(3)):
                    if n not in steps.get(target, {}):
                        errors.append(f"{where}: {target} step {n} does not exist")
            own = re.sub(r"plumb(?:-[a-z]+)?(?:'s)? steps? \d+(?:[–-]\d+)?", "", line)
            for m in re.finditer(rf"\b[Ss]teps? (\d+)(?:{DASH}(\d+))?", own):
                for n in numbers(m.group(1), m.group(2)):
                    if n not in steps.get(name, {}):
                        errors.append(f"{where}: step {n} does not exist in {name}")
            # "the charter's Record", "plumb-build's Qualities": a capitalised name after a possessive is a part
            # of that text, so a part moved or renamed leaves no citation pointing at nothing.
            for m in re.finditer(r"(the charter|plumb(?:-[a-z]+)?)'s ([A-Z][a-z]+(?: [a-z]+)*)", line):
                target = "plumb" if m.group(1) == "the charter" else m.group(1)
                if target in whole and not names_a_part(m.group(2), parts(whole[target])):
                    errors.append(f"{where}: {m.group(1)} has no part named by \"{m.group(2)}\"")
            for m in re.finditer(r"(plumb(?:-[a-z]+)?)'s \"([^\"]+)\"", line):
                if m.group(2) not in headings(whole.get(m.group(1), "")):
                    errors.append(f"{where}: {m.group(1)} has no section \"{m.group(2)}\"")

    guards = json.load(open(GUARDS))
    guards.update({f"_built/{case}": entries for case, entries in json.load(open(BUILT_GUARDS)).items()})
    for case, entries in guards.items():
        for name, phrase, *_ in entries:
            if phrase not in whole.get(name, ""):
                errors.append(f"evals/{case} guards {phrase!r} in {name}, which is no longer there: "
                              "change or remove the case with the text")

    unguarded = []
    for name, items in [("plumb", rules)] + sorted(steps.items()):
        for n, title in sorted(items.items()):
            body = item_text(texts[name], n)
            if not any(e[0] == name and e[1] in body for entries in guards.values() for e in entries):
                unguarded.append(f"{name} {n}: {title}")

    current = {"charter rules": {str(k): v for k, v in rules.items()},
               "steps": {name: {str(k): v for k, v in s.items()} for name, s in steps.items() if s}}
    owed = owed_rows(OWED)
    if update:
        with open(OWED_LOCK, "w") as f:
            f.write(f"{owed}\n")
        with open(LOCK, "w") as f:
            json.dump(current, f, indent=2, ensure_ascii=False)
            f.write("\n")
        with open(UNGUARDED, "w") as f:
            f.write("".join(u + "\n" for u in unguarded))
        print(f"updated {os.path.relpath(LOCK, ROOT)}, {os.path.relpath(UNGUARDED, ROOT)} and {os.path.relpath(OWED_LOCK, ROOT)}")
    else:
        ceiling = int(open(OWED_LOCK).read().strip()) if os.path.exists(OWED_LOCK) else 0
        if owed > ceiling:
            errors.append(f"plumb/evals/owed.md holds {owed} rows, over the ceiling of {ceiling} in scripts/owed.lock: "
                          "pay rows first, or raise the ceiling with --update as its own choice in the pull request")
        listed = open(UNGUARDED).read().splitlines() if os.path.exists(UNGUARDED) else []
        for u in sorted(set(unguarded) - set(listed)):
            errors.append(f"{u} has no eval case guarding it: add one, or run with --update to list it as owed")
        for u in sorted(set(listed) - set(unguarded)):
            errors.append(f"scripts/unguarded.txt lists {u!r}, which is now guarded or gone: run with --update")
        pinned = json.load(open(LOCK)) if os.path.exists(LOCK) else {}
        if pinned != current:
            errors.append("a numbered rule or step changed its title or number since scripts/refs.lock: "
                          "re-read every reference to it, then run with --update")

    # The README's key to the report lists the labels in the charter's order, so it can't drift from it.
    labels = re.search(r"\*\*Labels[:.]\*\*.*?in this order: .*?(Why.*?Suggestions)\.", texts["plumb"])
    if labels:
        order = [re.sub(r" \(.*", "", x).strip() for x in re.split(r", (?![^()]*\))", labels.group(1))]
        # A review's and an audit's menu lines are named in one plain bullet of the key, as the head lines are.
        order = [x for x in order if x not in ("Blocking", "Should fix")]
        shown = re.findall(r"^- \*\*([^:*]+):\*\* ", texts["README"].split("A report for a small change")[0], re.M)
        if shown != order:
            errors.append(f"plumb/README.md lists the report's labels as {shown}, but the charter's order is {order}")
    else:
        errors.append("plumb/SKILL.md: the Labels line's list after \"in this order:\" can't be read")

    errors += dead_links(ROOT)

    for e in errors:
        print(e)
    if errors:
        sys.exit(1)
    print("references ok")


if __name__ == "__main__":
    main("--update" in sys.argv)
