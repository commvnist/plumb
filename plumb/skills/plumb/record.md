# Plumb: record

Part of the plumb charter, read whole before a record's first entry and first after a compaction; the reply ends in the charter's Output.

## Record

One file per piece of work the charter's Record names, outside the diff: `plumb/<branch the work is committed on>/<start time, UTC>` in the shared git directory of the repository it changes, the first of several; where the host refuses a write there, `plumb_records/<repository folder>/<branch>/<start time, UTC>` under the system's temporary directory, its path named under Done. It opens with the operator's words as written and each repository it changes with the commit it started from.

Its head is the work's state, rewritten at each checkpoint (a commit or review snapshot, a review round sent, a question asked, a report). It holds a line `Status: open`, or `Status: reported` once its report is given; the step reached and the next action; the tree the work is at (its commit, or for uncommitted work the snapshot review-state.sh printed, else `git stash create`'s); the open review round with its agent and the state it judges; and each item still waiting. Below the head, the log takes each later word of the operator's on the work as written, before the work acts on it. At each checkpoint it takes each plumb skill and file beside one followed, each run for a claim in Evidence's form with the tree it ran on, each review round (its agent, the state judged, findings and answers), and each choice, assumption and yes with what it showed. An entry a later step overturns is marked superseded where it stands, citing what replaced it.

After a compaction, the head is read first and the log only for what the report will cite. A run counts as evidence then only as the record gives it, and only where its tree is the tree reported; any other is run again or goes under Unchecked, since a summary's account of a run is never its result. The report is written from the record. Only that file is removed, once what it changed lands or is dropped, which a later session reads from the tree, not from a branch's name, or once its report is given where it changes nothing.
