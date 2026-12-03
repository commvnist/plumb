# Rounds 19 to 21: triage

## Round 19 (hooks as context)

1. Accepted. The precedence sentence now reads "a plumb hook's text the host didn't deliver" (43 characters for 43).
2. Accepted. charter-gate.sh and after-push.sh count the compaction line only in an entry the host wrote, never in a tool call or its result; three new test assertions fail on the old scripts (`git stash` of the two hooks → both test files FAILED, restored → OK).
3. Adapted. (a) The compaction note gives the record's path. (b) The Record lists each plumb skill followed, and the note reloads "each plumb skill it names". (c) Room came from round 20's named cuts. (d) Declined: a PreCompact hook. The record now holds what the summary would have to keep, and a hook text on Claude Code alone breaks settled point 4.
4. Accepted. `subagent-start.sh` gives every agent other than plumb's own one line, in each host's shape; registered in hooks.json and tested. Observed on Claude Code: a general-purpose subagent's transcript carries the `SubagentStart:general-purpose` hook entry, rendered as "SubagentStart hook additional context: plumb: work handed to you …" (a `claude -p` run with the branch's plugin, Haiku 5.5). Codex and Copilot are listed as untested.
5. Accepted. The compaction test no longer sends Copilot a source it never sends, and a test checks Copilot's three sources give no note; the hooks' comments name where a compaction is reported; the README's host table gains "Skills reloaded after a compaction" with Copilot's instruction-file fallback; CONTRIBUTING's hook paragraph holds the principle.
6. Accepted. README says Codex asks to trust a changed hook again after each update; the changelog names this release's changed and new hook scripts, and CONTRIBUTING requires that of every release.

## Round 20 (memory)

1. Accepted. The Record opens with the operator's words and the start commit, lives under the branch the work lands on, and is removed when that branch merges or is discarded, one lifetime with plumb-auto's Task state. session-start.sh names a record left on the branch at a fresh start, quoting its first two lines as data, and tells the session to write nothing to it until resumed (tested). plumb's three agents keep no record and read none. The cuts named in the review paid for it; rule 21's publishing warning moved to plumb-ship and plumb-jira.
2. Accepted. Rule 20 offers to add, correct or remove a line in the project's instruction file or a skill, with the text whole. plumb-docs' Agent records is renamed Agent instructions (a Breaking entry) and never writes an inferred reason as fact. bf-medium-agent-file now needs the line given whole and fails an edit of AGENTS.md.
3. Accepted. Precedence: the operator's user-level file applies where the project's files are silent; a host's memory is recall under rule 14. Agent instructions never write a host's memory unless asked.
4. Accepted. plumb-auto step 7 writes what was learned as a commit on its own branch, offered with its text whole, merged only by the operator; owed.md's row names the shipped text.
5. Accepted. Agent instructions: the narrowest file every host loads for the work, each file within what every host loads whole, a line past that merging with or replacing an older one.
6. Accepted. plumb/README gives the record's new path and says the reviewer runs on every change; CLAUDE.md's body moved to AGENTS.md with CLAUDE.md importing it; CONTRIBUTING asks a rename to search both READMEs.

## Round 21 (subagents)

1. Accepted. The seven wheels were removed in d8291b4 (staged by a whole-tree add, against plumb-ship's "staged by name"; later commits stage by name). `scripts/check_refs.py` now fails on a tracked file at the root outside a declared set, with a test.
2. Accepted. plumb-build step 7 holds the review loop's exits (questions, a finding standing after a second round, the reviewer's Suggestions); plumb-auto step 6 reviews only what crosses diffs, by that protocol.
3. Accepted. Uncommitted work is judged as a commit written through a temporary index (run in a scratch repository: the commit held tracked, staged and untracked files, and `git status --short` was unchanged); plumb-review step 4 runs checks in a scratch worktree of the judged commit; README's example updated.
4. Accepted. The drafted lines go as a file path the reviewer opens only after writing its Intent.
5. Accepted. The Record keeps the operator's words; the charter's "in an agent as in the session" was cut for room (each agent's body names its loads).
6. Accepted. plumb-audit's areas follow the code's own boundaries, each file in one area, listed; every handed-off trace is followed or listed under Unchecked.
7. Accepted, with round 20 finding 6.
