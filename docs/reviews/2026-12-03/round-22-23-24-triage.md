# Rounds 22 to 24: triage

Rounds: 22 tool-use efficiency, 23 long-running and autonomous work, 24 multi-host portability, each read at 343a106. Each finding is accepted, adapted (with what changed and why) or declined (with why), judged against the north star alone.

## Round 22

1. Evidence's complete output and a pipe's exit status: accepted. Evidence now reads "(exit status, never a pipe's; counts, skips included) read from its complete output, a long one saved to a file and read there"; plumb-ship reads a failing host check through its failed steps' log alone (`gh run view <id> --log-failed`). Adapted: rule 7's measurement example moved to plumb-build's Qualities instead of being cut, since an optimisation's need may be shown by a measurement as well as by data sizes, and deleting it would have narrowed the rule.
2. Runs scoped to the step: accepted. plumb-build step 5 runs step 3's check and what failed last while working, the full checks once on what goes to review; plumb-auto step 5 runs the full checks on each diff's commit; plumb-review step 4 repeats on a later round only the claims the new commit can change.
3. The reviewer's scratch worktree can't run the checks: accepted. It installs from the commit's lockfile and the local cache, or reuses the author's install read-only where the inputs are equal; plumb-ship's "a worktree of it" points at that sentence.
4. Search-first reading: accepted. plumb-build step 1 rewritten; plumb-auto step 1 now points at it, keeping its title; plumb-review step 2 finds what the diff touches by search from each changed name.
5. Auditors return everything: accepted. Auditors write full findings to a scratch file and return the top 15 with the path; plumb-audit sends the scratch directory and reads a file only to serve "N more", follow a trace or repeat a run. The auditor's description now says it changes nothing it audits, since it writes that file.
6. Cost never measured in spend: accepted. `_fast/run.py` records turns and tool calls beside cost (built cases from the stream-json log; suite cases where the report gives them, else n/a) and prints each arm's median per model; CONTRIBUTING's cost bullet says so.
7. Rates and bisects by hand: accepted, as proposed in plumb-debug steps 1 and 2.

## Round 23

1. The record keyed by branch: accepted. The Record is one file per piece of work under `plumb/<branch>/<start time, UTC>`, keeps each run with its commit and each review round, is read first after a compaction, and is removed when the work ends (branch merged or discarded, else its report given). To fit the 18,000-character bound, three examples moved unchanged to plumb-build (a standard is a dependency's job; types that can't express an invalid state; the `TODO(<id>)` form) and rule 7's measurement example moved to Qualities.
2. A stopped task is invisible from another branch: adapted. session-start.sh lists the newest five records under `.git/plumb/` from any branch, each with its branch, "(branch gone)" where it no longer exists, and its first two lines quoted. Whether the base holds the branch's changes is left to plumb-auto's resume paragraph, which already checks it by content: doing it in the hook costs a diff per record at every start. README:95 rewritten.
3. Runs without the state they ran on: accepted through finding 1's text.
4. Review rounds missing from the record: accepted through finding 1's text.
5. The compaction note says "before the next change": accepted. It says "before anything else" and gives the resolved folder; the gate's reason adds "After a compaction, read the work's record first."
6. Resume ignores uncommitted work and a hold's second branch: accepted in plumb-auto's Task state.
7. Task state only on the machine: accepted in plumb-auto's Task state, for hosts whose checkout ends with the session.
8. Stale owed row: accepted.

## Round 24

1. Copilot's `tool_result`: accepted. check-commit.sh and after-push.sh read `tool_(response|result)`; tests use Copilot's documented shape, with one new test in each, each seen failing on the old script. README's Copilot paragraph and table cell rewritten. Declined: the proposed caveat on README:40's Copilot cell, since that row already says the held edit does nothing there.
2. A resumed session told its record is another's: accepted. Records are named only at startup, clear or Copilot's new; resume, fork and compact carry their own. Tested.
3. Codex keeps `.git` read-only: accepted (table row, Codex section, plumb-auto's opening paragraph).
4. Copy fallbacks in shared project files: accepted. One user-level pointer line replaces every copy instruction; the upgrade step says to remove old copies.
5. CLAUDE.md-only tuning advice: accepted in plumb/README.
6. Codex agent copies drift and a `model` line overrides: accepted. build_codex writes "plumb <version> agent." first in each TOML (release.py already rebuilds them on a bump), subagent-start.sh tells plumb's own agents the installed version, README's model sentence replaced.
7. `sh` on every host: accepted as the sentence in "What the hooks run and read". `commandWindows` declined for now: no Codex run on Windows here can show Claude Code's schema accepts it.
8. Partial skill reads on Codex: accepted. "whole" added to the index, the per-request reminder and both agents' loading sentence; the gate's mark is now the charter's last line, with a test that a read stopping after the first rule is held (it fails on the old mark).

## Runs

- V1: `python3 plumb/evals/_fast/run.py --static-only` → exit 0, 19 of 19 checks ok.
- V2: the old charter-gate.sh (`git show 343a106:plumb/hooks/charter-gate.sh`) against the new test_charter_gate.py → 3 failures, the cut-short read among them.
- V3: the old check-commit.sh against the new test → 1 failure, `test_ignores_an_operator_commit_when_this_command_failed_on_copilot`.
- V4: the old after-push.sh against the new test → 1 failure, `test_a_rejected_push_on_copilot_is_not_reminded`.
- V5: `log_stats` on a three-line stream-json log (one assistant entry with two tool_use blocks and a text block, one non-JSON line, one result with total_cost_usd 0.25 and num_turns 4) → `(0.25, 4, 2)`.
