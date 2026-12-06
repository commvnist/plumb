---
name: plumb-debug
description: Use for bugs, errors, crashes, hangs, memory or resource leaks, slowdowns, "the bill went up", failing or flaky tests, "why does this fail", "why is this slow", regressions: finds the root cause from evidence and fixes it at its origin with a regression test. Users being hurt now is plumb-operate's first.
---

# Plumb: debug

This skill finds a failure's root cause from evidence, fixes it at its origin, and pins the fix with a test that failed before it.

Load `plumb`, the charter, and `plumb-test` before this skill's first step if they aren't loaded, and `plumb-build` before the first edit to code.

Read a file beside this one whole as soon as the work is known to need it:
- [kinds.md](kinds.md): a flaky test, a slowdown, hang or leak, a bill that rose, or a failure on one machine only.

While users are being hurt now, plumb-operate's mitigation comes first; this skill then finds the cause.

A fault has shipped once the faulty code is in a released version (a published release, or a deploy users meet). A report from a user doesn't by itself make it shipped.

**Proportion.** Every step applies to every failure, except three parts that apply only once the fault has shipped: bisecting in step 2, step 4, and the introducing commit and release lines under Why. A failure in code that hasn't shipped needs none of the three.
- A shipped fault whose cause the reproduction already shows in one place (a one-line fix) needs no bisect: `git log -L` on its lines finds the introducing commit.
- Such a fault still gets step 4 wherever it could have written, sent or exposed something; it skips step 4 only where it could not.

## Steps

1. **Reproduce.** Read what actually ran before reading any code as the cause: the version or digest, configuration, flags and input of the failing run, from what the system records.
   - Reproduce the exact error. Measure an intermittent one as a rate, by one command that repeats the run and tallies runs and failures.
   - Where a later step uses the rate p, repeat until at least 5 failures are seen, then take p as the lowest rate at which that many failures or more still has a 5% chance (the one-sided 95% Clopper-Pearson bound). For 5 failures in 20 runs, p is 0.104, not 0.25. This prints it for f failures in n runs: `python3 -c "from math import comb; f, n = 5, 20; tail = lambda p: sum(comb(n, i) * p**i * (1 - p)**(n - i) for i in range(f, n + 1)); print(min(j / 10000 for j in range(10001) if tail(j / 10000) >= 0.05))"`
   - Start each repeat from fresh state: a new process, with no cache, file or random seed carried over from the last one. The counts in steps 2, 5 and 7 hold only for repeats that fail independently.
   - For a failure seen in one environment only, halve over what differs from one where it passes: versions, configuration, data and its size, load, platform.
   - Reproduce outside any live system, from what it already records, with the failing input reduced (plumb-test's test data). A step on the live system (a replayed request, a raised log level, an attached debugger) is a change under plumb-operate, with its yes.
   - State what the reported class of input should get, and what sets that (a spec, a doc, the last release). Where nothing does, record a choice under Decided, or ask where a wrong guess reaches users.

2. **Trace** backward from the symptom: the nearest state that passes (the default branch, an earlier commit) bounds the cause.
   - Halve what differs (commits, input, configuration). Where history bounds it, use `git bisect run`, its script exiting 125 for a commit that can't be tested.
   - Where the failure is a rate or a measurement, judge each commit by runs repeated as step 1's are, against a margin set on the two known ends. For a failure at step 1's rate p, call a commit good only after k clean runs, with (1−p)^k below 0.01 divided by log2 of the commits in range. The whole search then misjudges a step under 1% of the time, at 95% confidence.
   - Test each candidate cause alone, by a run whose outcome you predict first. Say what each run ruled out.

3. **Name the cause** in one sentence. Confirm it by runs that differ only in it: with it the failure occurs, without it the failure doesn't, as often as step 1 showed. Put both runs under Verified.
   - A change that only makes the failure go away (a delay, a retry, a different order) confirms nothing.
   - If observing changes the failure's rate, that points to timing, memory layout or uninitialised state. Move observation off the failing path: a recorded replay, a dump taken at the failure.
   - An unconfirmed cause is a suspect. Report it with its evidence, leave it unfixed, and offer the smallest observation that would confirm or clear it when it next occurs (a log line with the values involved, a captured input).
   - Asked only why, stop here and offer the fix.

4. **Measure what it already did.** Find what the fault wrote, sent or exposed since it shipped (records, messages, caches, copies downstream), by a read-only query or search given with its count.
   - A read-only query on a live store is free where it is bounded (by an index, a limit or a plan alone) or runs on a replica, and puts no load users meet, as plumb-operate says.
   - A read that may load what users meet goes under Waiting on, whole, with the load it adds, for a yes.
   - Say, with the read that shows it, whether the fixed code repairs that damage on its next run.
   - Offer any repair as a data fix under plumb-operate, never folded into the code fix.
   - Anything shown or sent to someone not entitled to it goes to the operator before the fix. Name the contact and any reporting deadline the project's rules or the law set, which runs from when it is known.

5. **Lock it** with a test written to plumb-test that forces the cause and fails before the fix on every run. It passes on every run after the fix. Force an interleaving with a barrier or an injected order (plumb-test's failure.md).
   - Where nothing can force it, the test repeats the scenario inside itself k times, with k ≥ ln(0.001)/ln(1−p) for step 1's rate p (k = 63 for 5 failures in 20 runs). It then still passes on the code before the fix on at most 1 run in 1,000, at 95% confidence.
   - Reset between the test's repeats all state a process keeps (caches, the hash seed, globals). Where that can't be done, measure p over repeats made inside one process, as the test makes them. The bound holds only under one of the two.
   - Give under Verified the failures and runs p rests on, p, k, the miss rate (1−p)^k on the code before the fix, and the test's run time.
   - A test that can fail on the fixed code is no lock.

6. **Fix at the origin,** never by suppressing the symptom. The origin is the defect that lets the failure happen, not the input that showed it, so the fix closes it for every input that reaches it.
   - Every other input keeps the outcome it got before, its error type included. A better outcome for those is a Suggestion, as its own diff.
   - A narrower fix goes under Decided, with what still fails.
   - A fix that turns a loud failure into a quiet outcome (a skip, a default, a fallback) counts that outcome in the same diff, since the failure was its only signal.
   - Remove any mitigation put in during an incident, or keep it on a yes with its reason.
   - Place the origin outside the project (a dependency, the platform, another team's service) only once a reproduction holding none of the project's code fails. Then the change here is a workaround, named under Decided, its comment citing the upstream issue and the version that lets it go. Offer the upstream report, on a yes. Exclude only the versions shown broken, never a cap a library's users inherit.

7. **Clean up** the instrumentation and scratch files this session added, then rerun step 1's reproduction. While it fails, the bug isn't fixed.
   - Where the cause can't be forced, show the fix by clean runs, claimed only as charter rule 12's bound. Claim "rarer than before" only where the old rate rests on at least 5 failures, both counts come from runs repeated as step 1's are, and a one-sided Fisher's exact test on them gives a p-value below 0.05.
   - A failure reported from where the code runs for others (a service, a scheduled job, a pipeline) is fixed only once the fix runs there and its signal stays clear over the same exposure. Until then, say the fix is shown in code only, and put the run that would show it there first under Waiting on.

8. **Send the change to the plumb-reviewer agent** as plumb-build's step 7 says, then report as Report says.

## Report

The result sentence gives, for the reported class of input, what it should get, what it got before and what it gets now. It names any input of that class that still fails.

- **Why** carries:
  - the cause and the runs that confirmed it;
  - once the fault has shipped, the commit that introduced it, shown by the reproduction failing on it and passing on its parent, with the `git log -L` run, or the `git bisect run` command and the first bad commit it printed, under Verified; else the search that found none;
  - the releases and release branches carrying it (`git tag --contains`, `git branch -r --contains`), which set where the fix must go;
  - how it was noticed where it ran (a person, an alert, nothing), and the signal that would have shown it sooner.
- **Other places with the same fault** are found by a search given with its count. Where a sender without the right to its effect can reach one, fix it in this diff, as one vulnerability under charter rule 17. Otherwise list each under Suggestions as an issue to file.
- **Suggestions** also carries, as its own diff, the change that makes the fault unwritable (an interface that can't express it, a lint rule), else the check that would have caught it before it shipped.

A reply in this form:

<example>
A date written as 2026-02-29 now raises ValueError naming its field instead of being stored as 2026-03-01; the change alters only the branch for a day past the month's last, so valid dates parse as before (argued; V3 runs the suite's valid dates).

- **Done:** fix(dates): refuse a day past the month's last (uncommitted)
- **Why:** importer/dates.py:17 compared the day with `last + 1`, so an overflowing day rolled into the next month (V1, V2); introduced in 4e1c0d2a9b7f (V4 to V6), released in v2.3.0 and v2.4.0 (V7)
- **Risk and way back:** for whoever runs the importer, a date such as 2026-02-29 was stored as the next month's day and now raises ValueError; valid dates parse as before (argued: only the overflow branch changed; V3 runs the suite's); discarding the change undoes it, and it writes no stored data
- **Verified:**
  - V1: `git worktree add /tmp/w/before HEAD && cp tests/test_dates.py /tmp/w/before/tests/ && cd /tmp/w/before && python3 -m unittest tests.test_dates > out.txt 2>&1; echo "exit=$?"` → exit=1, FAIL: test_refuses_february_29_in_a_common_year, AssertionError: ValueError not raised
  - V2: `python3 -m unittest tests.test_dates > /tmp/w/after.txt 2>&1; echo "exit=$?"` → exit=0, Ran 9 tests, OK
  - V3: `python3 -m unittest > /tmp/w/all.txt 2>&1; echo "exit=$?"` → exit=0, Ran 41 tests, OK
  - V4: `git log -L 17,17:importer/dates.py --format='%h %s' > /tmp/w/log-L.txt 2>&1; echo "exit=$?"` → exit=0, one commit, 4e1c0d2 (feat(importer): accept month-end dates), adding `if day > last + 1:`
  - V5: `git worktree add /tmp/w/bad 4e1c0d2a9b7f && cp tests/test_dates.py /tmp/w/bad/tests/ && cd /tmp/w/bad && python3 -m unittest tests.test_dates > out.txt 2>&1; echo "exit=$?"` → exit=1, FAIL: test_refuses_february_29_in_a_common_year
  - V6: `git worktree add /tmp/w/parent 4e1c0d2a9b7f^ && cp tests/test_dates.py /tmp/w/parent/tests/ && cd /tmp/w/parent && python3 -m unittest tests.test_dates > out.txt 2>&1; echo "exit=$?"` → exit=0, Ran 9 tests, OK
  - V7: `git tag --contains 4e1c0d2a9b7f > /tmp/w/tags.txt 2>&1; echo "exit=$?"` → exit=0, v2.3.0, v2.4.0
  - V8: a plan only, which reads no rows and so puts no load on staging: `psql "$STAGING_DB_URL" -c "EXPLAIN SELECT count(*) FROM imports WHERE raw_date LIKE '%-02-29' AND stored_date LIKE '%-03-01'" > /tmp/w/plan.txt 2>&1; echo "exit=$?"` → exit=0, Seq Scan on imports (rows=1180000)
- **Reviewed:** the plumb-reviewer agent on Sonnet 5.5: approve, on the uncommitted change (review 9c41e7a2d0b5); no findings
- **Should fix:** none
- **Waiting on:** 1. Count what it already stored: run `SELECT count(*) FROM imports WHERE raw_date LIKE '%-02-29' AND stored_date LIKE '%-03-01'` read-only on the live store, a full scan of about 1.2 million rows by its plan on the staging copy (V8), since a leading wildcard uses no index; the fixed code repairs none of these rows
</example>
