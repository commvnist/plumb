# Plumb: ship, history

Part of plumb-ship, read whole before any merge, revert, base update, conflict resolution or history rewrite.

## Merges

1. **Wait for what will land.** Merge only once the project's required checks pass on what will land, every required approval stands on the head being merged, and no thread the project requires resolved is open.
2. **What will land** is the branch merged into the base as the base stands now. Check it through the host's merge queue where the project has one, else by the host's run on the pull request's merge ref, else by a trial merge in a scratch worktree.
3. **Use the project's merge method.** A merge that a queue or auto-merge will make later is reported as queued, by its link under Waiting on, never as merged.
4. **A protection the host enforces** (a required check or review, a queue) is bypassed only on a yes that names the bypass. List it under Decided.
5. **Write the merge commit** like any other: the pull request title as its subject. Its body is the description as it stands now, read from the host, less Where to start, never drafted again. Wrap prose at 72 columns, leaving code blocks, tables, list markers and URLs as they are. Add every footer the branch's commits carry, and never the host's list of commits.
6. **After the merge,** read the shared branch's checks on the merge commit as after a push. Attribute a failure there by a rerun and the base's result on its last commit before the merge. Where it is this change's, propose the fix or the revert as the first Waiting on item.

## Updating a branch from its base

1. Where the merge keeps the branch's commits, merge the base in only for a reason the merge commit's body names (a conflict, code the branch needs, a host that requires it).
2. Where the merge squashes or rebases, take the base by the project's method, the host's update button included. Where the host requires linear history, rebase.
3. Whenever a branch's commits change, move each branch stacked on it onto the new tip (`git rebase --onto <new tip> <old tip>`, or `--update-refs` for the whole stack). Retarget its pull request once its base merges.

## Conflicts

1. Resolve a conflict by reading what each side's commit meant, and keep both intents.
2. A file a tool generates takes the base's version and is regenerated from the merged sources, never merged by hand.
3. After any integration, search the branch's own added lines, prose and configuration included, for each name the base renamed or removed.
4. Put the resolution under Decided and the search under Verified, then run the project's checks on the result.

## Reverts

1. **First find what rests on the change** since it merged: later commits that use a name it added, data it wrote that the older code must read. Revert each with it or adapt it in the same diff, under Decided.
2. **Message:** `revert: <the reverted commit's subject>`. The body says why the change is withdrawn, citing the evidence, and what must hold before it lands again. Keep the `This reverts commit <full hash>.` line `git revert` writes, since changelog tools read it, and add a `Refs: <full hash>` footer per commit reverted.
3. **A merge commit** is reverted against its first parent (`git revert -m 1`). The change lands again by reverting the revert, never by merging its branch again.
4. **A revert of released behaviour** gets a changelog entry saying what users lose.

## Rewriting shared history

1. Rewrite history others may have fetched only on a yes that lists every commit the push removes from the remote branch. Name what the push does to approvals where the host dismisses them on a push.
2. Read the remote tip first, show what the push drops with `git log <new tip>..<remote tip>`, and push with a lease on that tip (`--force-with-lease=<branch>:<hash>`).
3. Integrate a commit someone else pushed before rewriting; never drop it.
4. A file removed from history is shown absent from every rewritten commit (`git log --all -- <path>`). Removing a secret this way protects no copy already made; revoking it does (plumb-operate).
