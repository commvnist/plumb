---
name: plumb-debug
description: Use for bugs, errors, crashes, hangs, leaks, slowdowns, failing or flaky tests, "why does this fail", "why is this slow", regressions: finds the root cause from evidence and fixes it at its origin with a regression test. Users being hurt now is plumb-operate's first.
---

# Plumb: debug

Load `plumb`, the charter, and `plumb-test` before this skill's first step if they aren't loaded, and `plumb-build` before the first edit to code, whose standards it meets: this skill applies it, cites its rules by number and ends in its Output, else the charter's report.

When users are being hurt now, load plumb-operate first.

A test that passes and fails on the same code is a defect, in the test or the code, never a pass: a rerun that goes green is reported as the failure it hid; its cause is forced before any fix (ordering, timing, shared state, the clock, the network, concurrency); quarantining it needs a yes and a tracked issue, and leaves it running where its result is seen.

A failure is read on what actually ran: the version or digest, configuration, flags and input of the failing run, from what the system records, before any code is read as its cause. One seen in only one environment (production, CI, one machine) is halved over what differs from one where it passes (versions, configuration and flags, data and its size, load, the platform), and reproduced outside any live system, from what that system already records and the failing input reduced as plumb-test's test data says. A step on the live system itself (a replayed request, a raised log level, an attached debugger or profiler, a query on its stores) is a change under plumb-operate, with its yes, way back and log, and reads only the records the failure involves.

A slowdown, hang or leak is a failure like any other: its reproduction is a measurement at the size and load where it is seen, by plumb-build's Qualities; its trace a profile, thread dump or heap comparison that names where the time or memory goes, never a reading of the code; its lock the bound on work plumb-test sets.

## Steps

1. **Reproduce** the exact error; an intermittent one first as a rate, by one command that repeats the run and tallies it (runs, failures, the machine), reported as one run, until a step forces its cause and makes it fail every time.
2. **Trace** backward from the symptom; the nearest state that passes (the default branch, an earlier commit) bounds the cause, and halving what differs (commits, input, configuration) narrows it (`git bisect run` with step 1's command where history bounds it). Test each candidate cause alone, by a run whose outcome you predict first; say what each ruled out.
3. **Name the cause** in one sentence, confirmed by runs that differ only in it: with it the failure occurs, without it the failure doesn't, as often as step 1's reproduction showed it, both under Verified; a change that only makes the failure go away (a delay, a retry, a different order) confirms nothing (an outage's contributing causes go in its postmortem, plumb-operate). An unconfirmed cause is a suspect, reported with its evidence and unfixed; where nothing reproduces it, the report gives what was tried and ruled out and offers the smallest observation that would confirm or clear the leading suspect when it next occurs (a log line with the values involved, a metric, a captured input), as its own change by plumb-build. Asked only why, stop here and offer the fix.
4. **Measure what it already did:** from when the fault first ran where users meet it, find what it wrote, sent or exposed (records, messages, caches, copies downstream), by a read-only query or search given with its count; the repair is a data fix by plumb-operate, offered for a yes, never folded into the code fix. Anything shown or sent to someone not entitled to it is put to the operator first, before the fix, naming the contact the project names for it and any deadline the project's rules or the law they name set for reporting it, which runs from when it is known; sending it is a write on a yes.
5. **Lock it** with a test, to plumb-test, that forces the cause and fails before the fix on every run.
6. **Fix at the origin** with the smallest diff, never a suppression; a mitigation an incident shipped is removed in this diff, or kept only on a yes with its reason. Where the origin lies outside the project (a dependency, the platform, another team's service), the change here is a workaround where the project meets it, named as one under Decided, its comment citing the upstream issue (charter rule 10) and the version that lets it go; the upstream report is offered (plumb-jira, a yes), and a dependency moves to a fixed version by plumb-build's Dependencies, never edited where it is installed.
7. **Clean up** the instrumentation and scratch files added only for this session, then rerun step 1's reproduction: while it fails, the bug isn't fixed. Where the cause can't be forced, the fix is shown by runs with none failing, claimed only to charter rule 13's bound for the old rate. A failure seen in a live system is fixed only once the fix runs there and the signal or log that showed it stays clear over that same exposure (plumb-operate's incident end), with the mitigation lifted; until then Done says so, and the mitigation stays under Risk and way back.
8. **Send the change to the plumb-reviewer agent** before reporting, whatever its size, by plumb-build's step 7; then **report** as Output says.

## Output

Under Why, the commit that introduced the fault where history reaches it (the bisect's first bad commit, else the search that found none), and the releases and release branches carrying it (`git tag --contains`, `git branch -r --contains`), which set where plumb-ship carries the fix; under Suggestions, other places with the same fault, unfixed, and the check that would have caught it before it shipped.
