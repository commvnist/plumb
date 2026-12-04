"""Works out plumb's next release from the commits since the last tag, and writes it into the files.

The bump comes from each commit's Conventional Commits subject, after the leading issue key in
brackets that plumb-ship gives a pull request title, such as `[PROJ-123] `: a `!` or a BREAKING
CHANGE footer is major, feat is minor, fix and perf are patch. Any other commit that changes a file the plugin installs (everything under plumb/ but its
evals and changelog) is patch, since users install from main's head; the rest release nothing. A
`release:major|minor|patch` label on the commit's pull request overrides both; `release:none` holds back
only a change that installs nothing. The largest bump across the commits wins. When the version in the
files has no tag yet (it was bumped by hand), that version is released as it is.

Whether a change releases, and at what bump, is decided here alone: CI asks the same functions about a
pull request (--check-pr), reading its title, labels, changed files and every commit body on the branch, as
the release job asks about the commits on main; a branch footer that makes the change major must show in the
title or a label, which the squash commit the release job reads keeps. The release job applies the changelog
checks the pull request passed to the section it is about to publish, and publishes nothing when one fails.

Writes the version into the plugin manifest and Codex files, turns the changelog's "## Unreleased"
section into the version's section, writes that section to NOTES_PATH as the release notes, and prints
the version. Prints nothing and changes nothing when there is nothing to release; refuses to release
with no entry under Unreleased, since a commit list is not release notes.

Usage: python3 scripts/release.py NOTES_PATH   (needs `gh` signed in, to read pull request labels)
       TITLE=... LABELS="a b" python3 scripts/release.py --check-pr BASE   (the pull request's checks)
"""
import datetime
import json
import os
import re
import subprocess
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
MANIFEST = os.path.join(ROOT, "plumb", ".claude-plugin", "plugin.json")
CHANGELOG = os.path.join(ROOT, "plumb", "CHANGELOG.md")
# plumb-ship leads a pull request title, so its squash subject, with the issue key in brackets: "[PROJ-123] fix: ... (#12)".
SUBJECT = re.compile(r"^(?:\[[A-Z][A-Z0-9_]*-\d+\] )?(\w+)(\([^)]*\))?(!)?: ")
BREAKING = re.compile(r"^BREAKING[ -]CHANGE: ", re.M)
TYPE_BUMPS = {"feat": "minor", "fix": "patch", "perf": "patch"}
ORDER = [None, "patch", "minor", "major"]
NOT_INSTALLED = ("plumb/evals/", "plumb/CHANGELOG.md")


def installed(path):
    """Whether a file reaches users when the plugin is installed from main."""
    return path.startswith("plumb/") and not path.startswith(NOT_INSTALLED)


def bump_for(subject, body, labels, files=()):
    """The bump one commit asks for: major, minor, patch or None."""
    for label in labels:
        if label.startswith("release:"):
            bump = label.removeprefix("release:")
            if bump not in ORDER[1:] + ["none"]:
                sys.exit(f"unknown label {label!r}; use release:major, minor, patch or none")
            return None if bump == "none" else bump
    match = SUBJECT.match(subject)
    if match and (match.group(3) or BREAKING.search(body)):
        return "major"
    bump = TYPE_BUMPS.get(match.group(1)) if match else None
    if not bump and any(installed(f) for f in files):
        return "patch"
    return bump


def entries(text, heading="Unreleased"):
    """The bulleted entries under a "## heading" section of the changelog."""
    found = section(text, heading)
    return [] if not found else re.findall(r"^- .*", text[found[1]:found[2]], re.M)


def changelog_problems(bump, changelog):
    """What the Unreleased section lacks for a release of this bump: the checks the pull request and the release
    job both apply."""
    problems = []
    listed = entries(changelog)
    if bump and not listed:
        problems.append(f"this pull request releases a {bump} version: add what changes for users under "
                        "'## Unreleased' in plumb/CHANGELOG.md")
    breaking = [e.startswith("- Breaking:") for e in listed]
    if listed and (bump == "major") != any(breaking):
        problems.append(f"the bump ({bump}) and the changelog's breaking entries (present: {any(breaking)}) disagree")
    if bump == "major" and any(breaking):
        if breaking != sorted(breaking, reverse=True):
            problems.append("a major version's section opens with its Breaking entries: move each '- Breaking:' "
                            "entry above every other entry under '## Unreleased'")
        found = section(changelog, "Unreleased")
        if not re.search(r"^### Upgrade steps$", changelog[found[1]:found[2]], re.M):
            problems.append("a major version's section holds '### Upgrade steps', the edits users make, in the "
                            "order they run")
    return problems


def pr_problems(title, labels, files, changelog, body=""):
    """What stops a pull request from merging as it stands, by the rules the release job applies. body holds
    every commit message on the branch, whose footers the merge may carry."""
    if "release:none" in labels and any(installed(f) for f in files):
        return ["release:none holds back a change users would install from main: "
                + ", ".join(f for f in files if installed(f))]
    bump = bump_for(title, "", labels, files)
    problems = []
    if bump != "major" and bump_for(title, body, labels, files) == "major":
        problems.append("a commit on the branch carries a BREAKING CHANGE footer, but the title doesn't make the "
                        "change major: put `!` after the title's type, or add a release:major label, so the commit "
                        "the release job reads says so")
    return problems + changelog_problems(bump, changelog)


def next_version(version, bump):
    major, minor, patch = (int(n) for n in version.split("."))
    if bump == "major":
        return f"{major + 1}.0.0"
    if bump == "minor":
        return f"{major}.{minor + 1}.0"
    return f"{major}.{minor}.{patch + 1}"


def section(text, heading):
    """The start and end of a "## heading" section's body, or None; a version's heading may carry its date."""
    match = re.search(rf"^## {re.escape(heading)}(?: - \d{{4}}-\d{{2}}-\d{{2}})?\n", text, re.M)
    if not match:
        return None
    end = text.find("\n## ", match.end())
    return match.start(), match.end(), len(text) if end == -1 else end + 1


def changelog_for(text, version, day=None, compare=None):
    """The changelog with the Unreleased section turned into version's, headed with its release date
    (Keep a Changelog) and, given (last tag, URL of the diff from it), a link to that diff, and that section's
    body as release notes. Raises ValueError where Unreleased holds no entry."""
    day = day or datetime.date.today().isoformat()
    found = section(text, version)
    if found:
        return text, text[found[1]:found[2]].strip() + "\n"
    found = section(text, "Unreleased")
    if not found or not entries(text):
        raise ValueError(f"nothing under '## Unreleased' in plumb/CHANGELOG.md to release as {version}")
    start, body, end = found
    link = f"[Changes since {compare[0]}]({compare[1]})\n\n" if compare else ""
    notes = link + text[body:end].strip() + "\n"
    return text[:start] + f"## {version} - {day}\n\n" + link + text[body:].lstrip("\n"), notes


def git(*args):
    return subprocess.run(["git", "-C", ROOT, *args], check=True, capture_output=True, text=True).stdout


def pr_labels(sha):
    repo = os.environ["GITHUB_REPOSITORY"]
    out = subprocess.run(["gh", "api", f"repos/{repo}/commits/{sha}/pulls", "--jq", ".[].labels[].name"],
                         check=True, capture_output=True, text=True).stdout
    return out.split()


def main(notes_path):
    with open(MANIFEST) as f:
        manifest = json.load(f)
    current = manifest["version"]
    last_tag = git("describe", "--tags", "--abbrev=0", "--match", "v*").strip()
    log = git("log", "--format=%H%x00%s%x00%b%x1e", f"{last_tag}..HEAD")
    commits = [entry.strip("\n").split("\0") for entry in log.split("\x1e") if entry.strip()]
    bumps = [(subject, bump_for(subject, body, pr_labels(sha), git("show", "--name-only", "--format=", sha).split()))
             for sha, subject, body in commits]

    with open(CHANGELOG) as f:
        log_text = f.read()
    if git("tag", "--list", f"v{current}").strip():
        bump = max((b for _, b in bumps), key=ORDER.index, default=None)
        if not bump:
            return
        problems = changelog_problems(bump, log_text)
        if problems:
            sys.exit("\n".join(problems))
        version = next_version(current, bump)
    else:
        version = current

    manifest["version"] = version
    with open(MANIFEST, "w") as f:
        f.write(json.dumps(manifest, indent=2) + "\n")
    subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "build_codex.py")], check=True,
                   stdout=subprocess.DEVNULL)
    compare = (last_tag, f"https://github.com/{os.environ['GITHUB_REPOSITORY']}/compare/{last_tag}...v{version}")
    try:
        text, notes = changelog_for(log_text, version, compare=compare)
    except ValueError as e:
        sys.exit(str(e))
    with open(CHANGELOG, "w") as f:
        f.write(text)
    with open(notes_path, "w") as f:
        f.write(notes)
    print(version)


def check_pr(base):
    files = git("diff", "--name-only", f"{base}...HEAD").split()
    body = git("log", "--format=%B", f"{base}..HEAD")
    with open(CHANGELOG) as f:
        problems = pr_problems(os.environ["TITLE"], os.environ.get("LABELS", "").split(), files, f.read(), body)
    for p in problems:
        print(p)
    return 1 if problems else 0


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--check-pr":
        sys.exit(check_pr(sys.argv[2]))
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
