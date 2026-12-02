# Round 8 triage (debugging)

11 findings, all accepted.

1. Accepted: operate restores by way back or the smallest harm-stopping change via the hotfix path, a mitigation removed in the fix (debug step 6).
2. Accepted: new debug step 4, measure what the fault already did; exposure reported first; repair as an operate data fix.
3. Accepted: cause confirmed by runs differing only in it, both directions.
4. Accepted: environment-only failures: read what actually ran, halve over environment differences, reproduce off live; live steps are operate changes.
5. Accepted: intermittent failures as a rate; rule-of-three count for fixes not forceable; plumb-test points to it for once-flaky tests.
6. Accepted: live failures fixed only once the fix runs there and the signal stays clear; mitigation lifted.
7. Accepted: capture state before destroying it during incidents; evidence preservation not only for compromises.
8. Accepted: slowdowns/hangs/leaks in debug's description, method paragraph; build's "make it faster" points regressions to debug; session-start index updated.
9. Accepted: report names the introducing commit and releases carrying it.
10. Accepted: causes outside the project: named workaround, upstream report, dependency moved by plumb-build's Dependencies.
11. Accepted: no-reproduction outcome offers the smallest observation; cleanup removes only session-added instrumentation.

Steps renumbered (4 new); bf-small-flaky's guard narrowed to "an intermittent one" so scripts/test_fast_select.py's pinned replays still map to it.
Checks: all static checks and scripts/test_*.py pass.
