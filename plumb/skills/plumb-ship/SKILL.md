---
name: plumb-ship
description: Packages finished work for review and release: commits, pull requests, merges, changelogs, version bumps. Use for "commit this", "commit message", "open a PR", "merge it", "PR description", "release notes", "bump the version", "deploy".
---

# Plumb: ship

Never commit, push, open a pull request, merge or deploy without an instruction to do that specific thing. When something you were told to send can't leave, give the complete text you would have sent, ready to send as is.

Ship only what the project's checks have passed on as it stands. A failure the change caused blocks it; one shown to predate it (the same failure on the base) needs a yes that names it, and is reported; ask before changing code you didn't write. Deploy only with a way back for everything it changes, stored data included (or a yes for a step with none), recorded where the project keeps what shipped; name first what shows failure, release to the smallest share the deploy allows, and at that sign go back first, under the same instruction.

What leaves is done only once the host's checks on it pass: after each push, read them and report any failing or still running, without waiting on them.

## Commits and branches

One logical change per commit, holding only files the change wrote, staged by name, always in Conventional Commits: `<type>(<scope>)<! if breaking>: <subject>`, the subject an imperative that reads whole in a one-line log (never "fix bug"), type one of `feat`, `fix`, `perf`, `refactor`, `style`, `test`, `docs`, `build`, `ci`, `chore`, `revert`. What the history's own format carries, such as a ticket id, goes in the scope or a footer.

Every commit gets a body, wrapped at 72 columns and as long as the change needs, telling a later reader what the diff can't, whole without any link it cites: what is wrong or missing without the change, then the choices made and what each beat, then the evidence the project's checks don't hold. Footers hold only facts a tool reads, such as `BREAKING CHANGE: <what callers must do>` or the issue closed.

Commit where the work can still be reviewed: one branch off the one it merges into, named `<type>/<short-slug>` unless the repo has its own convention, later work on top unless asked apart; a fix to an unpushed commit of this work goes into it, so each commit passes on its own.

## Pull requests

Title it as a commit subject, with `!` if any commit is breaking. When the operator's own words name the Jira issue the work is for, lead the title with its key in brackets (`[PROJ-123] fix(scope): subject`) and open the description with a section referencing that issue, and carry the key in the branch name; a key from anywhere else stays out. Write for a principal engineer deciding whether to merge, as long as the change needs, in the project's template where it has one, adding any of these it lacks, otherwise under these headings in order: Read first, Why (what is wrong or missing without it), Decided (the choices and what each beat), Risk and way back, Verified (what was run), Unchecked (what nothing exercised). A merge that writes a commit shapes it like any other: the title as its subject (a leading issue key moved to a `Refs:` footer, so the subject stays Conventional Commits), the description's why as its body and every footer its commits carry, never the tool's list of commits.

## Changelogs and releases

What changes for users and what they must do (every breaking change and deprecation), never the commit list, in the project's file and versioning scheme (where it has none, Keep a Changelog and Semantic Versioning), bumped by that; where an unreleased section exists, the entry lands there in the change's own diff.
