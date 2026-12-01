---
name: plumb-debug
description: Use for bugs, errors, crashes, failing or flaky tests, "why does this fail", regressions: finds the root cause from evidence and fixes it at its origin with a regression test. Users being hurt now is plumb-operate's first.
---

# Plumb: debug

Load `plumb`, the charter, before this skill's first step if it isn't loaded: this skill applies it, cites its rules by number and ends in its Output, else the charter's report; load each plumb skill named below the same way, before the part of the work it governs.

When users are being hurt now, load plumb-operate first.

A test that passes and fails on the same code is a defect, in the test or the code, never a pass: a rerun that goes green is reported as the failure it hid; its cause is forced before any fix (ordering, timing, shared state, the clock, the network, concurrency); quarantining it needs a yes and a tracked issue, and leaves it running where its result is seen.

## Steps

1. **Reproduce** the exact error; an intermittent one by forcing its cause.
2. **Trace** backward from the symptom; the nearest state that passes (the base branch, an earlier commit) bounds the cause, and halving what differs (commits, input, configuration) narrows it. Test each candidate cause alone, by a run whose outcome you predict first; say what each ruled out.
3. **Name the cause** a run confirmed, in one sentence (an outage's contributing causes go in its postmortem, plumb-operate); an unconfirmed one is a suspect, reported with its evidence and unfixed. Asked only why, stop here and offer the fix.
4. **Lock it** with a test, by plumb-test, that forces the cause and fails before the fix on every run.
5. **Fix at the origin** with the smallest diff, never a suppression.
6. **Clean up** instrumentation and scratch files, then rerun step 1's reproduction: while it fails, the bug isn't fixed.
7. **Report:** under Suggestions, other places with the same fault, unfixed.
