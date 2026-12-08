# Plumb: record

Part of the plumb charter. Read it whole before the record's first entry, and again first after a compaction.

A record is a file that holds long work's state and evidence outside the conversation. A compaction replaces the conversation with a summary, and a summary's account of a run is not its result. The record is what the work resumes from and what its report is written from.

A wait on the operator starts a record only while the work's own steps are unfinished. A report whose only open items are a push or a pull request starts none.

## Where it lives

1. Keep one file per piece of work at `plumb/<branch>/<start time, UTC>` in the repository's shared git directory (`git rev-parse --git-common-dir`). The branch is the one the work is committed on. Write the start time as `2026-12-06T10-00Z`, with no colon, so the name is valid on Windows too.
2. If the host refuses writes there, use `plumb/records/<repository folder>/<branch>/<start time, UTC>` under the operator's state directory (`${XDG_STATE_HOME:-$HOME/.local/state}`) instead. Never use the shared temporary directory, where another user can read the record or plant one.
3. In either place, create the `plumb` folder, its folders and the record under `umask 077` (folders mode 0700), so only the operator can read or write them. A later session's start reads no record from a folder another user or group could write, and says which folder it skipped; a default umask of 002 (Fedora, RHEL) makes every folder so.
4. Writing, updating and removing this file is part of the work and needs no yes. Change nothing else in that folder: other sessions keep their records there.
5. The first report after the record exists names its path under Done, so the operator can open it.

## What it holds

Head first, rewritten at each checkpoint: a commit, a review round sent, a question asked, a report. Keep the head short, because it is read first after every compaction.

```
<the operator's request, as written, on one line>
Status: open
Started: <repository> at <commit>, for each repository the work changes
Skills: <each plumb skill and file beside one the work has loaded>
Step: <the step reached>; next: <the next action>
Tree: <the commit the work is at, or the review snapshot of uncommitted work>
Review: <the open round: its agent and the tree it judges>, or none
Waiting on: <each open item, numbered as the report numbers it>, or none
Open: <each Unchecked, Should fix and Suggestions item not yet filed or done, numbered as reported>, or none

## Log
<time> operator: "<each later word of the operator's on the work, as written>"
<time> V<n> <run in the charter's Evidence form> (tree <commit or snapshot>)
<time> review round <n> (<agent>, tree <commit>): <each finding and its answer>
<time> D<n> or A<n> <title>: <the choice or assumption and what showed it>
<time> yes: "<the operator's words>" for <the step>
```

1. Write the operator's later words into the log before acting on them.
2. Save each run's whole output in the record's folder (`<record>.d/`, made under the same umask), and log its file and sha256 beside its V-line, so the operator can read what it printed then. These files are the operator's: no commit, pull request or comment links them.
3. Add each run, review round, choice, assumption and yes at the next checkpoint.
4. When a later step overturns an entry, mark it `superseded by <entry>` where it stands. Never delete it.
5. Set `Status: reported` once the report is given. Work marked reported resumes only when the operator's words return to it.

## After a compaction

1. Read the head, then load again each skill it lists, the charter last.
2. Read the log only for what the report will cite.
3. Treat a run as evidence only if the log holds it and its tree is the tree the report names. Run any other claim again, or put it under Unchecked.
4. Write the report from the record, not from the summary.

A session that finds a record it was not asked to resume writes nothing to it. It names the record, its branch and its first unfinished step, and offers to resume it.

## Removing it

Before removing a record that holds Open items, offer under Suggestions to file them as issues, each written to stand alone for its readers.

Remove the file and its folder, and only those, once what the work changed has landed or been dropped. Tell landed from dropped by the tree's content, not by a branch's name, because a squash merge leaves the branch unmerged. Work that changed nothing removes its record once its report is given.

The operator may remove records by hand at any time, losing only the resume point they hold. `rm -r "$(git rev-parse --git-common-dir)/plumb"`, run in the repository, removes all of its records. Records kept under the state directory are at `${XDG_STATE_HOME:-$HOME/.local/state}/plumb/records/<repository folder>`.
