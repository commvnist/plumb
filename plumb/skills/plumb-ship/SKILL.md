---
name: plumb-ship
description: Use for "commit this", "commit message", "open a PR", "PR description", "address review comments", "rebase", "resolve conflicts", "update the branch", "merge it", "hotfix", "backport", "cherry-pick", "release notes", "bump the version", "tag a release", "publish": packages finished work for review and release (commits, pull requests, review feedback, merges, backports, changelogs, versions, tags). Deploying or operating what was released is plumb-operate's.
---

# Plumb: ship

Load `plumb`, the charter, before this skill's first step if it isn't loaded: this skill applies it, cites its rules by number and ends in its Output, else the charter's report; load each plumb skill named below the same way, before the part of the work it governs.

Commit on an instruction, a standing one included; push, open a pull request, merge, tag or publish only on a yes for that step (charter rule 2).

Ship only what the project's checks have passed on as it stands. A failure the change caused blocks it; one shown to predate it (the same failure on the base, or a flaky test with its issue) needs a yes that names it, and is reported; ask before changing code you didn't write. A change to a running system follows plumb-operate.

After each push, read the host's checks once without waiting: report each failing one and list each still running under Unchecked; the work is done only once all pass.

## Commits and branches

One logical change per commit, holding only files the change wrote, staged by name, always in Conventional Commits: `<type>(<scope>)<! if breaking>: <subject>`, the subject an imperative that reads whole in a one-line log (never "fix bug"), the whole header at most 72 characters, lowercase after the colon unless a name starts it, no closing period, type one of `feat`, `fix`, `perf`, `refactor`, `style`, `test`, `docs`, `build`, `ci`, `chore`, `revert`. An issue's key (`PROJ-123`, `#123`) appears only for an issue the operator's own words name, and never as a scope (a scope names a part of the codebase): in a footer, `Refs: <KEY>`, in the branch name and, for a Jira issue, leading the pull request title in brackets (`[PROJ-123] fix(scope): subject`). A keyword the host acts on (one that closes or transitions the issue when the change merges) is a tracker write by another route: it is written only on a yes that names it, and the close plumb-jira requires is posted when it fires.

Every commit gets a body, wrapped at 72 columns and as long as the change needs, telling a later reader what the diff can't, whole without any link it cites: what is wrong or missing without the change (the report's Why), then the choices made and what each beat, then the evidence the project's checks don't hold. Footers hold only facts a tool reads, such as `BREAKING CHANGE: <what callers must do>` or the issue closed.

Commit where the work can still be reviewed: one branch off the one it merges into, named `<type>/<slug>` (`<type>/<KEY>-<slug>` with an issue key), the slug lowercase words joined by hyphens naming the change, unless the repo has its own convention, later work stacked on this branch unless the operator asks for a separate one; a fix to an unpushed commit of this work goes into it, so each commit passes on its own. A fix for a released line lands on the branch new work merges into first, then is carried to each release branch it must reach by cherry-picking that commit with its source recorded (`git cherry-pick -x`); where the code has diverged, the backport is its own diff whose body names the original and what differs. Urgency shortens the wait, never the checks or the review the project requires; the release that carries it is the line's next patch version.

## Pull requests

Title it as a commit subject, with `!` if any commit is breaking. Where there is a key, put `Refs: <KEY>`, linked, as the description's first line. Write for a principal engineer deciding whether to merge, as long as the change needs: the result sentence (what changes, for whom) and, for one step of a plan, which step and the pull requests it needs merged first; then the project's template where it has one, adding any of these it lacks, otherwise these headings in order: Read first, Why (what is wrong or missing without it), Decided (the choices and what each beat), Assumed (each reading taken without the operator's answer, and what changes if it is wrong), Risk and way back, Verified (what was run), Unchecked (what nothing exercised). A merge that writes a commit shapes it like any other: the title as its subject (a leading issue key moved to a `Refs:` footer, so the subject stays Conventional Commits), a body built from the description as any commit body is (its Why, then its Decided, then its Assumed, then the evidence its Verified holds that the checks don't) and every footer its commits carry, never the tool's list of commits.

## Review feedback and integration

Every point a review raises, in a thread, the review's body or from a tool, gets in its own place, after checking it against the code, the fix and its commit or a reasoned disagreement, never a bare "done"; a thread is resolved by the person who opened it. A fix to a commit others have reviewed lands as a new commit (a fixup, squashed only when the branch merges), so the reviewer sees what changed since their review. History others may have fetched is rewritten only with a yes, and a branch of this work is replaced only with a lease (`--force-with-lease`). A conflict is resolved by reading what each side's commit meant and keeping both intents, a generated file by regenerating it with its tool; the resolution goes under Decided and is re-verified by the project's checks.

## Changelogs and releases

What changes for users and what they must do (every breaking change and deprecation), never the commit list, in the project's file and versioning scheme (where it has none, Keep a Changelog and Semantic Versioning), the bump decided by what changed for callers as charter rule 3 defines it, not by commit types alone, and stated with that evidence, each breaking change first in its version's section, opening with what users must do; where an unreleased section exists, the entry lands there in the change's own diff, and that section states the net change since the last release: a change that overtakes an unreleased entry rewrites or removes it rather than adding another.

Release notes are the version's entry, then **Upgrade steps** (in the order they must run) and **Known issues** (each with its workaround), where the release has them. A release is cut from a commit the project's checks passed on, as it stands on the shared branch: its version tag (annotated, signed where the project signs) names that commit, and its artifacts are built once from it by the project's release pipeline where one exists, never from a working copy, then promoted unchanged through each environment, carrying the signature and provenance the ecosystem supports. A published version or tag is never moved, rebuilt or replaced: a mistake ships as the next version, and the bad one is yanked or deprecated where the registry allows.
