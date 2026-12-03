---
status: accepted
date: 2026-12-03
decision-makers: commvnist
---

# 23. Every change users install releases, and only after its checks pass

## Context and problem statement

Users install plumb from the default branch's head (`.claude-plugin/marketplace.json` names `./plumb`), so a merge reaches every installing or auto-updating user at once. ADR 5 releases on each merge, but lets a merger batch merges with `release:none`, which puts changed skill text on main under the previous version number: two users on the same version then run different text, and the version the session-start hook reports no longer names what is running. ADR 5 also lists commit subjects as release notes when the changelog has no entry, and CI decided whether a pull request releases by a shell test of its title alone, while `scripts/release.py` also released a patch for any shipped file; a `refactor:` that trimmed a skill passed CI with no entry and would have released with empty notes. On 2026-12-03 main had no branch protection, ruleset or required check (`gh api repos/commvnist/plumb/branches/main`), so a pull request could merge before its checks passed, and the release job's checks ran on what users already had.

## Decision drivers

- A version names exactly one content (SemVer 2.0.0 §3; Twelve-Factor App V, "every release should always have a unique release ID").
- Nothing reaches users that the checks didn't pass on (plumb-ship: a merge waits on the merged result's required checks; OpenSSF Scorecard, Branch-Protection).
- Release notes say what changes for users (Keep a Changelog 1.1.0: a commit log is not a changelog).
- One place decides whether a change releases (CONTRIBUTING: say it once).

## Considered options

1. Keep ADR 5 as it stands.
2. Release every change users install on its own merge, decided by `scripts/release.py` alone for both CI and the release job, with entries required; protect the default branch so a merge waits on its checks.
3. Option 2, with users installing from a release tag instead of main's head.

## Pros and cons of the options

### 1. Keep ADR 5

- Good, because nothing changes.
- Bad, because batching ships unversioned text, an empty Unreleased section releases empty notes, and a red pull request can merge.

### 2. Every installed change releases; one decider; a protected branch

- Good, because each version names one content, and CI and the release job can't disagree about whether a change releases.
- Bad, because there is no batching: several small merges make several patch releases.

### 3. Install from tags

- Good, because main can move without users seeing it.
- Bad, because neither Claude Code's nor Codex's marketplace form used here pins a plugin to a tag, so users would have to change how they install.

## Decision outcome

Option 2. Option 1 lets a version name two contents, and option 3 changes every user's install for a gain option 2 gets by releasing each merge. `release:none` holds back only a change that installs nothing (everything under `plumb/` but its evals and changelog installs); CI runs `scripts/release.py --check-pr` and fails a releasing pull request with no Unreleased entry or with a bump its Breaking entries don't match; the release job refuses to release with no entry. The host rule (required check `check-refs`, squash merges only, the release job's bot allowed to push its bump commit) is a change to a live system and is set by the repository's owner.

### Consequences

- Good: a version names one content, and its notes are what the changelog says.
- Bad: batching is gone; a contributor who wants one release for several changes lands them in one pull request.
- Reversing this restores `release:none` batching in `scripts/release.py`, a one-line change.
- Supersedes ADR 5 once accepted; ADR 5's mechanism (a bump from Conventional Commits, a label to correct it) stands as restated here.

### Confirmation

`scripts/test_release.py` holds both rules (an installed change under `release:none` fails; a releasing change with no entry fails). `gh api repos/commvnist/plumb/rulesets` lists the required check once the owner sets it.

## More Information

Reopened if the hosts' marketplaces come to install from a tag, which would make option 3 cost users nothing.
