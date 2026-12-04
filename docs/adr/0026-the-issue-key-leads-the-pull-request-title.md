---
status: accepted
date: 2026-12-04
decision-makers: commvnist
---

# 26. The issue key leads the pull request title

## Context and problem statement

Version 3.0.0 moved an issue key out of the pull request title (`[PROJ-123] fix(scope): subject` → `fix(scope): subject`) into the branch name and a `Refs:` footer, because a host's squash makes the title the commit subject and Conventional Commits parsers reject a subject led by a key. The operator wants the key back at the front of the title, as `[DAWN-123] fix(parser): handle empty input`, where it is the first thing a reader scanning a pull request list meets, and, where the squash commit takes the title, `git log --oneline` on the shared branch. GitHub's default squash subject is the title only for a pull request of more than one commit (a one-commit pull request takes that commit's subject) unless the repository sets `squash_merge_commit_title` to `PR_TITLE`, or the merge passes the title as `commit_title`. That choice is the operator's and is not reopened here; this record settles how it holds with the tools that parse the subject.

What those tools do with a key-led subject, run in [docs/reviews/2026-12-04-jira-title/tooling](../reviews/2026-12-04-jira-title/tooling/README.md):

- commitlint 19.8.1 with `@commitlint/config-conventional` fails it: `✖ subject may not be empty [subject-empty]`, `✖ type may not be empty [type-empty]`, exit 1.
- semantic-release's commit analyzer 13.0.1 with the `conventionalcommits` preset returns no release type for `[DAWN-123] fix(parser): handle empty input (#45)`, against `patch` without the key: the release is skipped silently.
- release-please 17.12.0 drops the commit from its parsed list; its parser, `@conventional-commits/parser` 0.4.1, stops at `unexpected token ' ' at 1:11`. Its README offers no header pattern, only a per-pull-request `BEGIN_COMMIT_OVERRIDE` section.
- commitlint and semantic-release both take a `headerPattern` (and `breakingHeaderPattern`) in their parser options; with `^(?:\[[A-Z][A-Z0-9_]*-\d+\] )?` before the preset's own pattern, the key-led subject passes commitlint and yields `patch`, `minor` and `major` as it would without the key.
- Jira links a pull request to an issue when the key is in its title, its source branch name or one of its non-merge commits, and a branch when its name holds the key ([Jira Software Data Center 11.1, "Referencing issues in your development work"](https://confluence.atlassian.com/jirasoftwareserver111/referencing-issues-in-your-development-work-1652920934.html), last modified 2025-09-10). The key must be uppercase letters, a hyphen and a number.

## Decision drivers

- The operator's decision: the key leads the title, in brackets.
- A release must never be skipped silently, and a lint must not fail on plumb's own output (charter rule 6: follow a convention wherever something depends on it).
- The project's own rules and configuration outrank plumb's formats (the charter's precedence).
- The title keeps the 72-character limit the subject has, counted as the shared branch shows it.

## Considered options

1. Key-led title always; leave the project's parsers to its owners.
2. Key-led title, except where something the project runs reads the title or the subject a squash makes of it, with no header pattern admitting the key: there the key stays out, and a pattern admitting it is offered.
3. Key-led title, and plumb edits the project's parser configuration to admit it.
4. Keep 3.0.0's rule (no key in the title).

## Pros and cons of the options

### 1. Always

- Good, because one form everywhere.
- Bad, because a project on a preset commitlint fails its lint, and one on a preset semantic-release or release-please skips the release with no error.

### 2. Key-led, kept out where a preset parser would read it

- Good, because the operator's form holds wherever the tools admit it or never see it (a commitlint run only as a commit-msg hook, or over a branch's own commits, never reads the title), and nothing fails or is skipped where they would.
- Good, because the fix that lets the form hold is put to the project's owner as one change, with its pattern.
- Bad, because the title's form depends on the project's configuration and where it runs, which the agent reads first.

### 3. Key-led, editing the project's configuration

- Good, because one form everywhere.
- Bad, because it changes a project's release or lint configuration as a side effect of opening a pull request (charter rule 3: one purpose per diff), and release-please has no pattern to set.

### 4. No key in the title

- Bad, because it overturns the operator's decision.

## Decision outcome

Option 2. The title is `[<KEY>] <type>(<scope>)<!>: <subject>` where the key has Jira's form and the operator's own words name the issue (or this work created it); the whole squash subject, with the key and the host's ` (#N)`, stays within 72 characters, and a squash plumb-ship makes passes the title as its subject. The key stays out only where a title check, or a commitlint, semantic-release or release-please run over the shared branch, would read it at a preset header pattern. The branch name keeps the key, since Jira links the branch from it before any pull request exists, and each branch commit keeps its `Refs: <KEY>` footer, since Jira links commits by their message and a merge that keeps the branch's commits never carries the title. The description's linked `Refs:` line after its result sentence stays, since a title's key is plain text on the host. plumb's own release (`scripts/release.py`) and commit hook (`plumb/hooks/check-commit.sh`) read past the key. This supersedes the 3.0.0 rule; there was no record for it.

### Confirmation

- `scripts/test_check_commit.py` and `scripts/test_release.py` hold key-led subjects as Conventional Commits.
- The eval cases `bf-small-pr-jira` (key leads the title), `bf-small-pr-jira-branch-lint` (commitlint only as a commit-msg hook: key still leads) and `bf-small-pr-jira-preset` (semantic-release at its preset on main: key stays out, pattern offered), with before/after samples in [docs/reviews/2026-12-04-jira-title](../reviews/2026-12-04-jira-title/README.md).

## Consequences

- A project that adds the pattern to its commitlint or semantic-release parser options gets key-led titles from then on; one that releases with release-please keeps keys out of titles, unless each pull request carries a `BEGIN_COMMIT_OVERRIDE` section (release-please's README) or it moves to a tool that takes a pattern.
- A GitHub issue number (`#123`) never leads the title, since the host's ` (#N)` already numbers the subject; it stays in `Refs:`.
- Reversing this record is a text change to plumb-ship's title sentence, the eval cases, and the two scripts' comments; the scripts admit both forms either way.
