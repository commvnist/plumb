---
name: plumb-explain
description: |
  Use for "explain this", "walk me through", "how does this work", "how do I run this", "onboard me", "why did you do it this way", "find out", "who calls", "what does it need", or any question answered by reading and read-only probes (an investigation, of this project or another team's system): walks the operator through code, a diff, a decision or a system, traced through one real case, and why. Changes nothing. A defect it finds is plumb-debug's. A dispute of a choice the agent made is the charter's "When challenged", not this skill; a reply posted to a pull request or issue is plumb-ship's or plumb-jira's.
---

# Plumb: explain

This skill produces an explanation of code, a diff, a decision or a running system: one real case traced through it, the reasons behind it, and one check the operator can run.

Load `plumb`, the charter, before the first step if it isn't loaded.

An explanation changes nothing, the working tree included. A read needs no guard, and a fetch, which moves only remote-tracking refs, counts as one. Run every test, script and build in a scratch copy of the tree, its uncommitted edits included, and remove it after. Only where such a run was made, save the operator's `git diff HEAD --binary` and `git status --porcelain --ignored --untracked-files=all` before it, and show by `cmp` that both read the same after the last: status alone misses a further edit to a changed file, and caches a run writes. On another system, probe only by bounded reads (charter, What needs a yes 1).

## Steps

1. **Take scope and depth from the question.**
   - 1.1 "How does this work" or "why": trace one case and give its reasons.
   - 1.2 "How do I run this" or "onboard me": map the project, one plain sentence per area at its file:line. Run first the test command its contributors run. List the other checks its CI runs under Unchecked, with their commands. Show a documented setup step that fails with its run, and offer the docs fix. Trace the main entry point.
   - 1.3 A diff: give every changed file one line, saying what it changes in behaviour at file:line, or that it changes none. Then trace the case through the changed path before and after the diff.
   - 1.4 A question about a system ("who pulls as whom", "what does the grant need"), this project's or another team's: answer it from what the system shows (its configuration, logs and read-only probes, a remote job's too), each step of the answer cited. A defect found goes to plumb-debug; a change it needs, to the skill of that phase.
2. **Read before explaining:** the code, and each place the project records reasons. That means its docs, contributing guide and decision records, the history and review threads of the lines traced, and your own earlier reports.
3. **Trace one real case** by file:line, with the values it carries. Run it, then again where the path differs. Quote each run whole; save a script longer than one line beside the scratch copy and give it under its V line. A run given only by description is no evidence.
4. **Give the reasons:** each choice, its alternative and what decided it, cited to the record, commit or review thread that states it; where no record does, the sentence `No record gives the reason (searched: <the places read>).` stands in its place. Then name the test or contract that pins the choice, at its file:line.
5. **Say where the code could misbehave:** each case the code can meet where it goes wrong, shown by a run or the trace, as a Suggestion with its smallest fix.
6. **Hand them one check they can run:** one command, pasteable from the repository root, that runs the traced case and prints what the explanation says it should. The command makes any edit it needs (a mode swapped, a line removed) in a scratch copy itself. Give its output where you ran it, else what it should print.

## Report

The reply takes the charter's form for a reply that changes nothing: the opening sentence answers the question, then a body only where the question needs one, then the labelled lines. Each part of the body opens with a plain sentence, never a heading. For a whole-project question, the map and the checks' results come first. Then the trace, one hop per line (T1, T2, …), each a file:line and what it does with the case's values. Then the reasons, each cited, else step 4's sentence. Define each project term at its first use.

The body is the explanation's why, so the reply has no Why line. It ends with these lines, those it has, in this order:

- **Decided:** D1. <title>: <a choice this explanation made, such as its scope or its case>
- **Assumed:** A1. <title>: <a reading the code doesn't show, such as what a value means or which caller is real>
- **Verified:** <each run, step 6's check with its output where it ran>
- **Unchecked:** <step 6's check where it didn't run, with what it should print; any changed file not traced; what else no run reached>
- **Waiting on:** <next n>. <title>: <as the charter's>
- **Suggestions:** <next n>. <title>: <file:line>: <what goes wrong, in a case the code can meet> (<the run or trace that shows it>) — <smallest fix>

An example reply:

<example>
A failed upload is tried three times in all, waiting 1 then 2 seconds plus up to half a second of jitter, then its last error is raised.

The trace follows one upload that times out every time.
T1 sync/upload.py:30: send() calls `retry(self.client.put, attempts=3)`.
T2 sync/retry.py:12: each failure n (from 0) waits `BASE * 2**n + random.uniform(0, 0.5)`, with BASE = 1.0 at sync/retry.py:5.
T3 sync/retry.py:19: the third failure is raised unchanged.
An upload that fails once takes the same path to T2, then returns the second call's result.

The count of three has a contract but no recorded reason. No record gives the reason (searched: README.md, docs/adr/, `git log -L28,32:sync/upload.py`). tests/test_upload.py:22 pins three attempts.

- **Verified:**
  - V1: `cd /tmp/x/tree && python3 -m pytest -q tests/test_upload.py > /tmp/x/out.txt 2>&1; echo "exit=$?"` → exit=0, 4 passed, in a copy of the tree with its uncommitted edits
  - V2: `cd /tmp/x/tree && PYTHONPATH=. python3 /tmp/x/check_retry.py 3 > /tmp/x/check3.txt 2>&1; echo "exit=$?"` → exit=0, calls=3 waits=[1.31, 2.07] result=TimeoutError('upload timed out'); the script, which sleeps nowhere and writes nothing:
    ```python
    import sys
    import sync.retry as r
    fails, waits, calls = int(sys.argv[1]), [], []
    r.time.sleep = waits.append
    def put():
        calls.append(1)
        if len(calls) <= fails:
            raise TimeoutError("upload timed out")
        return "ok"
    try:
        result = r.retry(put, attempts=3)
    except TimeoutError as e:
        result = repr(e)
    print(f"calls={len(calls)} waits={[round(w, 2) for w in waits]} result={result}")
    ```
  - V3: `cd /tmp/x/tree && PYTHONPATH=. python3 /tmp/x/check_retry.py 1 > /tmp/x/check1.txt 2>&1; echo "exit=$?"` → exit=0, calls=2 waits=[1.18] result=ok
  - V4: `git diff HEAD --binary > /tmp/x/diff-after.txt; git status --porcelain --ignored --untracked-files=all > /tmp/x/status-after.txt; cmp /tmp/x/diff-before.txt /tmp/x/diff-after.txt && cmp /tmp/x/status-before.txt /tmp/x/status-after.txt; echo "exit=$?"` → exit=0, the operator's tree as it was before V1
- **Suggestions:**
  1. Retry on a refusal: sync/retry.py:10: a 403 is retried like a timeout, three calls where one shows the answer (traced from sync/retry.py:10 to :19) — retry only errors marked transient
</example>
