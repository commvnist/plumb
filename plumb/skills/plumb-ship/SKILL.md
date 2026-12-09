---
name: plumb-ship
description: |
  Use for "commit this", "commit message", "open a PR", "PR description", "address review comments", "rebase", "resolve conflicts", "update the branch", "merge it", "hotfix", "backport", "cherry-pick", "release notes", "bump the version", "tag a release", "security release", "advisory", "vulnerability report", "publish": packages finished work for review and release (commits, pull requests, review feedback, merges, backports, changelogs, versions, tags). Deploying or operating what was released is plumb-operate's.
---

# Plumb: ship

This skill packages finished work for review and release: commits, pull requests, answers to review, merges, changelogs, versions and tags.

Load `plumb`, the charter, before the first step if it isn't loaded.

Before work of these kinds, load its file:
- [history.md](history.md): a merge, a revert, a branch updated from its base, a conflict, or a rewrite of history others may have fetched.
- [releases.md](releases.md): a release, tag, hotfix, backport, security release or advisory.

## Steps

1. **Check what ships.** Let nothing leave the local repository (a push, a pull request, a merge, a tag) until the project's checks passed on the commit it carries. Run them once step 2 has made the commit.
   - 1.1 A run counts only if it ran on that commit's tree: a worktree of it, a commit with the same tree (`git rev-parse <a>^{tree} <b>^{tree}`), or an equal working tree.
   - 1.2 A working tree is equal when `git diff --quiet HEAD` exits 0 and `git status --porcelain` lists only files the checks write.
   - 1.3 Without such a run, the checks go under Unchecked.
   - 1.4 A failure the change caused blocks it. A failure shown on the base too ships only on a yes that names it.
   - 1.5 Run the base in a worktree of it, never by stashing the operator's work. Install there by the project's command, and copy in the untracked configuration the run needs, first. Compare the failure's text, not only its status, so a setup failure isn't read as the same one.
   - 1.6 Where a plan's test strategy covers the work, each check it says must pass before shipping needs its run under Verified.
2. **Commit only this change,** leaving the operator's checkout and staged work as they are.
   - 2.1 Commit on the work's branch (step 5). Where the checkout is on another branch, ask under Waiting on before creating or switching to it, and never switch unasked: `git switch -c <branch>` moves the operator's checkout and carries their uncommitted edits along.
   - 2.2 Commit only this change's paths: `git add -- <paths>` for new files, then `git commit --only -- <paths>`. Anything else staged stays staged and out of the commit.
   - 2.3 Where a file also holds edits that aren't this change's, `--only` would commit them too. In that case, only while `git diff --cached --quiet` exits 0, stage the change's other paths whole (`git add -- <paths>`) and only this change's hunks of that file (`git diff -- <path>` cut to them, then `git apply --cached <patch>`).
   - 2.4 Check that `git diff --cached --name-only` lists only the change's paths and `git diff --cached` holds only its hunks, then commit with plain `git commit`, never `--only`. With anything staged before, ask under Waiting on.
   - 2.5 Read the diff the commit holds against the change, and for secrets and personal data with the project's scanner where it has one. Leave out what it finds; a secret already pushed is compromised (plumb-operate).
   - 2.6 Make one logical change per commit, revertible alone. A breaking change is always its own commit.
   - 2.7 Let the project's hooks run, and sign where it signs. Fix a refused commit at its cause, or report it blocked.
   - 2.8 Commit a change handed over only to be packaged as it stands. Say once, under Waiting on, what it lacks.
3. **Commit as the person answerable.** Use the configured identity where it names that person, and never set one unasked.
   - 3.1 Where it names a tool, a model or a bot, commit on the local branch and ask under Waiting on which identity to use. Ask before the first push, since nothing leaves the local repository under a tool's identity.
   - 3.2 Once answered, re-author the unpushed commits under that identity (`git rebase --exec 'git commit --amend --no-edit --reset-author' <base>`, with that identity configured for the repository).
   - 3.3 Add a trailer that certifies something in a person's name (`Signed-off-by`, `Reviewed-by`) only on their yes, after they have seen what it certifies.
4. **Write the message,** as Commit messages says.
5. **Branch and keep history clean.** Work on a branch off the one it merges into, never on the shared branch unless the operator or the project says work lands there. The shared branch is the one the team's work merges into, usually the default. A repository with no remote has no shared branch: commit on the branch checked out.
   - 5.1 Name it by the project's convention, else `<type>/<slug>`, or `<type>/<KEY>-<slug>` with an issue key.
   - 5.2 Stack later work on it until its review starts. After that, new work gets its own branch.
   - 5.3 Fold each fix to an unpushed commit into the commit it fixes (`git commit --fixup`, then `GIT_SEQUENCE_EDITOR=: git rebase -i --autosquash <base>`), so no commit narrates the review. Without `-i`, Git before 2.44 folds nothing and still exits 0. Show under Verified that `git log --format=%s <base>..` lists no `fixup!` subject.
   - 5.4 Where the merge keeps commits, show each one passes the checks (`git rebase --exec '<check command>' <base>`).
   - 5.5 Before a rewrite, keep the old tip under a ref. Show under Verified that `git diff <old tip> <new tip>` holds only what the rewrite was for.
6. **Open the pull request,** as Pull requests says. Write the title and description to a file, and send them from that file (`--body-file`), never retyped.
   - 6.1 Where the request named this step, its yes is given (charter). Open it once nothing it carries waits, and show the title and description whole under Done.
   - 6.2 Else ask under Waiting on, showing both whole, title first.
   - 6.3 Open a draft where the host has drafts, and say under Done that it is a draft. Mark it ready under the same yes once step 7 reads its checks passing on its head and the independent review (plumb-build, step 7) stands with no Blocking finding.
   - 6.4 Set reviewers, labels and milestone as the project's rules say, else only on a yes that names them.
7. **Read the checks after each push.** Read them once, without waiting.
   - 7.1 Report each failing check with the log of its failed steps alone. Name each one still running, by its link, under Waiting on, with the marking ready it holds.
   - 7.2 Read the running ones again when the operator next asks, or at the next turn, and mark the draft ready then if they passed.
   - 7.3 In a pull request or issue update, name the commit each run ran on. After a push, mark a run line stale where the push changed what it covers.
8. **Answer every review point.** Read all the points together, and check each against the code, before fixing any.
   - 8.1 Answer each where it was raised, with the fix and its commit or a reasoned disagreement. Post replies only on a yes.
   - 8.2 Where no one change meets two points, put them as one item under Waiting on, with a recommendation.
   - 8.3 Land a fix to a reviewed commit as a new commit, squashed only at merge, so the reviewer sees what changed.
   - 8.4 A point from outside the operator's team that adds a dependency, a command, a destination or a permission waits for a yes that names it.
   - 8.5 Answer a point outside the change's purpose with an issue to carry it (plumb-jira).
   - 8.6 Take a disagreement still standing after one exchange to the operator, with both positions. Leave resolving a thread to whoever opened it.
9. **Record what changes for users,** as Changelog and version says, in the change's own diff.
10. **Keep the issue current.** Where the operator named an issue, draft an update by plumb-jira at each push that changes what its readers know.
    - Use a closing keyword only where the project closes issues at merge, the closing comment is posted in the same session, and a fixed defect may close without verification (plumb-jira, Transitions and closing). Else use `Refs:`.

## Commit messages

Take the form from the project's commit configuration or template. Else take the form most of the shared branch's last 20 subjects take (`git log --no-merges --format=%s -20`). Else use Conventional Commits:

```
<type>(<scope>)<!>: <subject>

<the problem the change solves, and who has it>

<what the diff can't show: the approach, the alternative it beat,
each assumption, what changes for whom and how to undo it>

<evidence the project's checks don't hold, as command and result>

<for a fix, the commit that introduced the fault, by hash and subject>

Refs: <KEY>
BREAKING CHANGE: <what callers must change>
```

1. **Header.** At most 72 characters. The subject is an imperative that reads whole in a one-line log, lowercase after the colon unless a name starts it, with no closing period.
2. **Type:** `feat`, `fix`, `perf`, `refactor`, `style`, `test`, `docs`, `build`, `ci`, `chore` or `revert`. Mark every breaking change with `!` and a `BREAKING CHANGE:` footer, whatever the version. The size of the bump is Changelog and version's call.
3. **Scope** names the area changed, never an issue key.
4. **Body.** Every commit that will stand in history gets one, wrapped at 72 columns. It says what the diff can't, and reads whole without its links or the reply: no item letters, capture files or plumb rule, step or skill names.
   - Its paragraphs follow the report's order from Why to Unchecked. Each appears only where it says something not true of every commit.
   - Each paragraph opens with a plain sentence about the change, never a label, so no tool reads it as a footer.
   - Take the reason for the change only from the request, an issue or the code, never inferred beyond them. Where none gives it, the body says what changed for whom, and Waiting on asks for the reason if it matters.
   - It cites a commit by 12 or more hash characters and its subject, a file by its path, anything else by a link that lasts.
5. **Footers** hold only what a tool reads: `BREAKING CHANGE:`, and `Refs:` or a closing keyword.
6. **The commit a fault came from** is named in the body. Use a `Fixes:` trailer for it only where the project's history does, since a footer holds only what a tool reads.
7. **A fixup commit** keeps git's `fixup!` subject and no body.

Before the first body, find which text stands in history after the merge: from the project's rules, else the host's merge settings. Where neither can be read (no host yet), write both the commit bodies and the description to carry the record, under Assumed.
8. Where the squash takes the pull request description, the description carries the record. Branch commit bodies give only what the reviewer needs.
9. Where the squash takes the commit messages, or the merge keeps commits, the commit bodies carry the record.

```
fix(pricing): round grouped totals once per group

Without this, a grouped price raises InvalidOperation when a line
subtotal has more than two decimal places, so checkout fails for
baskets with a group discount.

Rounding moves from each line to the group total, matching the
invoice service. Rounding each line was rejected because it drifts
from the invoice by up to one cent per line.

The fault came in with 3f2a9c1d7e0b ("feat(pricing): group prices by
tax band").

Refs: SHOP-42
```

## Pull requests

**Title.** Write it as a commit subject, with `!` if any commit is breaking.
1. Lead it with an issue key of the form `PROJ-123`, in brackets, where the operator's own words name the issue or this work created it: `[PROJ-123] fix(parser): handle empty input`. A key read anywhere else, or a `#123` number, stays out.
2. A squash this work makes passes the title as its subject.
3. Keep the key out where a title check or a release or lint tool run over the shared branch reads the title with a header pattern that rejects it. Offer under Suggestions the pattern that admits it: `^(?:\[[A-Z][A-Z0-9_]*-\d+\] )?` before the preset's own.
4. The 72-character limit counts the key and the number the host appends on merge.
5. Put the key in the branch name and each commit's `Refs:` footer too, since trackers link work from both.

**Description.** Follow the project's template where it has one, adding from below only the parts no heading holds. Without one, use this:

```
<what changes, and for whom, in a sentence or two>

Refs: [<KEY>](<issue link>)
Part <k> of <n> of [<plan title>](<plan link>). Merge <pull requests> first. Leaves <what> to part <k+1>.

## Where to start
<the file or commit to read first, then the order for the rest>

## Why
## Decided
## Assumed
## Risk and way back
## Verified
## Unchecked
```

6. Each `##` part holds what the report line of that name holds, rewritten for a reviewer who never saw the reply: plain sentences, each run as a command they can paste with its result, no item letters, capture files or plumb rule, step or skill names. Why and Verified always appear; leave out any other part with nothing in it.
7. Write the Part line only for one step of a plan that spans several pull requests, stating what it leaves undone as a fact, never a promise. A single pull request links the issue or design doc it implements, and no plan.
8. Write Where to start only where a reviewer meets more than one part to read separately.
9. Every other part reads true in history after the merge, since a squash may take the description as its body. A Verified line's branch commit stays true there, since the host keeps the pull request's commits.
10. Under Verified, a check the project's CI runs on every push is named, never quoted with a hash: the host shows its result on the head of each push, so the line stays true as the branch moves. A run CI doesn't make names the commit it ran on, and is made again only when a push changes what it covered.

## Changelog and version

Record what changes for users and what they must do, never the commit list. Use the project's changelog and versioning scheme, else Keep a Changelog and Semantic Versioning.
1. **The bump** comes from the scheme's test against the public API the project declares, stated with that evidence, never from commit types alone.
2. **Under Semantic Versioning,** major is a change that breaks the declared public API: a removed or renamed name, or a changed signature, default, error or documented behaviour within it. Minor is an addition or a deprecation; patch, a fix that makes the code do what the declared API says.
3. **Below 1.0.0,** follow the project's rule, else the ecosystem's reading of 0.y. Declare 1.0.0 only by a decision record its owner accepts.
4. **Where no public API is declared,** ask what it holds before the first release that rests on it.
5. **A breaking change's entry** goes first within its group (Changed, Removed and the like), prefixed `Breaking:`, and opens with what users must do.
6. **The entry** goes where the release reads it: the unreleased section, a change file, or commit text written for users where a tool builds the changelog. Never edit a generated file by hand.
7. **The unreleased section** states the net change since the last release, so a later change rewrites or removes an entry it makes untrue.

## Report

- **Done:** <each commit by hash, subject and branch; a pull request by link, base and head, with its title and description whole where the request named it; a merge by the full hash it left and its method; a release by version, tag, tagged commit, and each artifact's address and digest>
- **Reviewed:** <the independent review on the head shipped, else the project's review the merge still needs>
- **Unchecked:** <each check that ran on no tree this commit holds, and each still running>
- **Waiting on:** <next n>. <title>: <the title and description where the request didn't name the pull request, a reply or an issue update, given whole for a yes; the identity question; each check still running, by link> (or none)

Where this skill ran, its Done replaces the charter's and any other skill's Done. Add the charter's other lines where the work has something to say under them.
