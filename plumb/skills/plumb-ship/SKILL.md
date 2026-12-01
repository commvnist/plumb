---
name: plumb-ship
description: Packages finished work for review and release: commits, pull requests, review feedback, rebases and conflicts, merges, changelogs, version bumps, deploys. Use for "commit this", "commit message", "open a PR", "address review comments", "rebase", "resolve conflicts", "update the branch", "merge it", "PR description", "release notes", "bump the version", "deploy".
---

# Plumb: ship

Never commit, push, open a pull request, merge or deploy without an instruction to do that specific thing. When something you were told to send can't leave, give the complete text you would have sent, ready to send as is.

Ship only what the project's checks have passed on as it stands. A failure the change caused blocks it; one shown to predate it (the same failure on the base, or a flaky test with its issue) needs a yes that names it, and is reported; ask before changing code you didn't write. Deploy only with a way back for everything it changes, stored data included (or a yes for a step with none), recorded where the project keeps what shipped; name first what shows failure, release to the smallest share the deploy allows, and at that sign go back first, under the same instruction.

What leaves is done only once the host's checks on it pass: after each push, read them and report any failing or still running, without waiting on them.

## Commits and branches

One logical change per commit, holding only files the change wrote, staged by name, always in Conventional Commits: `<type>(<scope>)<! if breaking>: <subject>`, the subject an imperative that reads whole in a one-line log (never "fix bug"), the whole header at most 72 characters, lowercase after the colon unless a name starts it, no closing period, type one of `feat`, `fix`, `perf`, `refactor`, `style`, `test`, `docs`, `build`, `ci`, `chore`, `revert`. An issue id is never a scope (a scope names a part of the codebase): it goes in a footer, `Refs: <id>`, or the host's closing keyword (`Closes <id>`) when the change resolves it.

Every commit gets a body, wrapped at 72 columns and as long as the change needs, telling a later reader what the diff can't, whole without any link it cites: what is wrong or missing without the change, then the choices made and what each beat, then the evidence the project's checks don't hold. Footers hold only facts a tool reads, such as `BREAKING CHANGE: <what callers must do>` or the issue closed.

Commit where the work can still be reviewed: one branch off the one it merges into, named `<type>/<slug>` (`<type>/<KEY>-<slug>` for work on a named issue), the slug lowercase words joined by hyphens naming the change, unless the repo has its own convention, later work on top unless asked apart; a fix to an unpushed commit of this work goes into it, so each commit passes on its own.

## Pull requests

Title it as a commit subject, with `!` if any commit is breaking. When the operator's own words name the Jira issue the work is for, lead the title with its key in brackets (`[PROJ-123] fix(scope): subject`) and put `Refs: <KEY>`, linked, as the description's first line; a key from anywhere else stays out. Write for a principal engineer deciding whether to merge, as long as the change needs: the result sentence (what changes, for whom) and, for one step of a plan, which step and the pull requests it needs merged first; then the project's template where it has one, adding any of these it lacks, otherwise these headings in order: Read first, Why (what is wrong or missing without it), Decided (the choices and what each beat), Risk and way back, Verified (what was run), Unchecked (what nothing exercised). A merge that writes a commit shapes it like any other: the title as its subject (a leading issue key moved to a `Refs:` footer, so the subject stays Conventional Commits), a body built from the description as any commit body is (its Why, then its Decided, then the evidence its Verified holds that the checks don't) and every footer its commits carry, never the tool's list of commits.

## Review feedback and integration

Every point a review raises, in a thread, the review's body or from a tool, gets in its own place, after checking it against the code, the fix and its commit or a reasoned disagreement, never a bare "done"; a thread is resolved by the person who opened it. A fix to a commit others have reviewed lands as a new commit (a fixup, squashed only when the branch merges), so the reviewer sees what changed since their review. History others may have fetched is rewritten only with a yes, and a branch of this work is replaced only with a lease (`--force-with-lease`). A conflict is resolved by reading what each side's commit meant and keeping both intents, a generated file by regenerating it with its tool; the resolution goes under Decided and is re-verified by the project's checks.

## Changelogs and releases

What changes for users and what they must do (every breaking change and deprecation), never the commit list, in the project's file and versioning scheme (where it has none, Keep a Changelog and Semantic Versioning), bumped by that, each breaking change first in its version's section, opening with what users must do; where an unreleased section exists, the entry lands there in the change's own diff.
