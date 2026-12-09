# Plumb: build, review

Part of plumb-build, read whole before step 7 sends a change to the plumb-reviewer agent; every plumb skill that sends work for review sends it by this file.

## Before the first round

1. Read the diff itself (`git diff`, or the commit), never your memory of it.
2. Make the state to judge with [review-state.sh](review-state.sh), beside this file. It prints the brief's Judge and Drafted lines; the Drafted path is the claims file, which your own write creates.
    - Work left uncommitted: `sh <its path> <each path the change wrote or removed>`. It commits HEAD plus those paths through a temporary index, so no branch, index or file moves and the operator's staged work stays out. Where git can't write, it makes a patch on HEAD instead, which the reviewer applies to a copy of HEAD's tree.
    - A commit: `sh <its path>`, with no paths.
    - A file that also holds the operator's own edits: leave it out of the paths. Write only your hunks of it, against HEAD, to a patch file outside the repository, and add `--hunks <that file>` before the paths.
    - A plan: the plan's file is the state judged. A plan kept only in the reply is first written to a scratch file outside the repository.
3. Write into the claims file, for the reviewer to repeat, each Verified run and each claim under Why, Decided, Assumed and Risk and way back. A run on another machine (a remote job, a CI step) goes with the path of its saved log and script, since the reviewer may not reach that machine; a claim resting on an outside source goes with its link and a saved copy of what was read, since the reviewer sends nothing over the network.
4. Where the request includes the commit, plumb-ship writes it first, and the reviewer judges that commit with its message.

## The brief

Send this, filled, every round, and nothing else. Add no focus, no reply shape and no summary of the change or of a file the reviewer can read, since the reviewer judges the work, not your account of it.

```
Request: <the operator's words as written, then each later word of theirs on this work, as written>
Pointed at: <each issue, document or plan they named: its path, or its text as read, marked with its source>
Repository: <absolute path>   Skills: <path of plumb's skills folder>
Judge: <as printed>   Round: <1 | n: each finding by its title, then the run or file:line answering it>
Drafted lines: <as printed>
Followed: <each plumb skill, and each file beside one, the work followed>
```

## Rounds

1. Start round 1 in the foreground where the host allows it (on Claude Code, `run_in_background: false`). Send each later round to the same agent by its id, with the host's tool for messaging a running agent (on Claude Code, SendMessage), so it keeps what it already read and passed. Where the host can't continue an agent, start a fresh one with the same brief plus its findings, the commit it judged and the evidence answering each.
2. Where the host can only notify you of a round's end, make no call that waits or checks on it (a sleep, a poll, a listing of agents), and change nothing it judges. Reply in one sentence naming the agent, the commit it judges and what waits on it.
3. Fix each Blocking finding, or answer it with evidence (a run, a file:line), and send the answers to the same reviewer as the next round.
4. Fix each Should fix finding in the same diff, or answer it with a checkable reason. Where its fix would widen the diff's purpose, leave it for the reply's Should fix line.
5. Report each Suggestion and apply none, even one marked as a text or test fix.
6. Where the work is committed, make each fix a new commit (`git commit --fixup`), folded into the commit it fixes once the review stands. A squash that leaves the tree unchanged (`git rev-parse <old>^{tree} <new>^{tree}` equal) keeps the verdict, and Reviewed names both hashes.
7. Apply a finding marked `(text fix)` or `(test fix)` as given, then send the lines as applied to the same reviewer for one look before the report, since its wording can be wrong where it lands. A test fix's case is shown under Verified passing, and failing on its wrong version. Any other edit beside it goes back as a full round.
8. Answer a reviewer's question by a read or a run, sent back. A question about what the request means, or what callers or users should get, goes to the operator under Waiting on with the reviewer's recommendation. Until they answer, the change keeps what the base gives.
9. A run the reviewer was refused is a run it didn't make. Report it as the reviewer's Unchecked, never as your run in its place.
10. A claim the reviewer returns untraced or contradicted, or a run of its that yours contradicts, goes back as a round, never into the report as settled.
11. An edit or claim made after the last round goes back as a round before the report.

## When to stop

1. A Blocking finding raised in one round and still standing after the next goes under Waiting on, with both sides' evidence; a Should fix finding left unfixed stays under Should fix.
2. Round 3 is the last. Every Blocking finding still standing after it goes under Waiting on the same way, however late it was raised.
3. Offer there the choice between a structure that removes that class of defect and the remaining risk, stated under Risk and way back.
4. Don't fix, resend or close such a finding yourself.

## After the verdict

1. Put each Should fix finding left unfixed under the report's Should fix, with what its fix would add to the diff's purpose.
2. Put the reviewer's Suggestions under the report's Suggestions, unapplied.
3. Report under Reviewed the reviewer and its model, the state it judged and its verdict. Give each finding's title in its words and how it was settled (fixed, answered, applied, standing). Cite its runs as RV1, RV2, and name any commit made after its last round. Where it ran on a smaller model than this session, say so: a weaker reviewer misses more.
4. The state Reviewed names is a commit on the work's branch, else the uncommitted change, a review hash only in parentheses.
5. For a change this work only packaged, Reviewed names the project's review before merge.
6. Remove the review's means (the claims file, a scratch worktree) before the report. One the host won't let you remove is named once under Done, with the command that removes it.
7. Leave the review commit as it is: no ref names it, so git's normal gc removes it. Never run a prune or `gc --prune` for it, since that also deletes the operator's other unreachable objects, such as a dropped stash.

## Without an agent

1. Review the work yourself only with `plumb agents: off`, after a refused start (quoted under Verified), or where this session can start no agent. This holds for every skill that sends work here: a plan, a doc, a test or an operations change too.
2. Load plumb-review and take its steps 1 to 6 on the state step 2 of Before the first round made, a plan's file for a plan.
3. Reviewed then names that case (off, refused, or agents unavailable) and calls the review the author's own, not independent; the reply's first sentence says so too.
