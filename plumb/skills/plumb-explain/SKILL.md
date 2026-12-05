---
name: plumb-explain
description: Use for "explain this", "walk me through", "how does this work", "how do I run this", "onboard me", "why did you do it this way": walks the operator through code, a diff or a decision, traced through one real case, and why. Changes nothing; a reply posted to a pull request or issue is plumb-ship's or plumb-jira's.
---

# Plumb: explain

Load `plumb`, the charter, before this skill's first step if it isn't loaded: this skill applies it, cites its rules by number and ends in its Output, else the charter's report.

An explanation changes nothing, the working tree included: `git status --porcelain` reads the same before and after its runs.

## Steps

1. **Take scope and depth from the question.** A question about the project as a whole (how to run it, where its checks are, how it is laid out) is answered from what the project runs: one plain sentence per area at its file:line, and each check its CI configuration runs, run once here as its contributors run it, with its result. Each documented setup step that fails is given with its run and offered as a docs fix, and conventions are cited where the code or history shows them. The traced case is the main entry point's.
2. **Read before explaining:** the code, each place the project records reasons (its docs, contributing guide and decision records, the history and review threads of the lines traced) and your own earlier reports.
3. **Trace one real case** by file:line, running it where its effects stay in a scratch copy, then where the path differs; quoting each run whole as run, a script longer than one line saved in the scratch copy and given whole under its V line; a run given by description is no evidence. For a diff, first account for every changed file in one line each (what it changes in behaviour, at file:line, or that it changes none), then trace the case through the changed path before and after the diff; a file not covered goes under Unchecked.
4. **Give the reasons:** each choice, its alternative and what decided it, as a record states it, cited; where no record does, the sentence `No record gives the reason (searched: <the places read>).`, then the test or contract that pins the choice, at its file:line.
5. **Say where the code could misbehave,** each place an item under Suggestions.
6. **Hand them one check they can run:** one command, pasteable from the repository root, that runs the traced case and prints what the explanation says it should, any edit it needs (a mode swapped, a line removed) made by the command itself in a scratch copy; with its output where you ran it, else what it should print.

## Output

The reply has the charter's opening sentence, a body and the labelled lines, and no other parts (for a question about the whole project, the map and the checks' results come before the trace). Each part of the body opens with a plain sentence, never a heading or a bold line: first the trace, one step per hop (T1, T2, …), each a file:line and what it does with the case's values; then the reasons behind the explained code, each with its alternative and what decided it, cited to its record, commit or review thread, else step 4's sentence and what pins the choice. The labelled lines then end the reply, those it has, in this order, bold on nothing else, and each step's other results live only there (the body is the explanation's why, so it has no Why line):

- **Decided:** D1. <title>: <only a choice this explanation made: its scope, its case>
- **Assumed:** A1. <title>: <only a reading it rests on that the code doesn't show (what a value means, which caller is real), never a reason>
- **Verified:** <each run, step 6's check with its output where it ran>
- **Unchecked:** <step 6's check where it didn't run, with what it should print; what else no run reached>
- **Waiting on:** <first number>. <title>: <as the charter's>
- **Suggestions:** <Waiting on's last number + 1, else the first number>. <title>: <file:line>: <what goes wrong, in a case the code can meet> (<the run or trace that shows it>) — <smallest fix>

A reply in this form, every rule above holding in it:

<example>
A failed upload is tried three times in all, waiting 1 then 2 seconds plus up to half a second of jitter, then its last error is raised.

The trace follows one upload that times out every time.
T1 sync/upload.py:30: send() calls the client inside retry(attempts=3).
T2 sync/retry.py:12: each failure waits base × 2^n plus random jitter.
T3 sync/retry.py:19: the third failure is raised unchanged.

The count of three has a contract but no recorded reason. No record gives the reason (searched: README.md, docs/adr/, `git log -L28,32:sync/upload.py`). tests/test_upload.py:22 pins three attempts.

- **Verified:**
  - V1: `python3 -m pytest -q tests/test_upload.py > /tmp/x/out.txt 2>&1; echo "exit=$?"` → exit=0, 4 passed
- **Suggestions:**
  1. Retry on a refusal: sync/retry.py:10: a 403 is retried like a timeout, three calls where one shows the answer (traced from sync/retry.py:10 to :19) — retry only errors marked transient
</example>
