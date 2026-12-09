# Plumb: test, limits, trust boundaries and failure

Part of plumb-test, read whole before testing a limit on work, a refusal, a failure part way, concurrency or a dependency.

## Limits, boundaries and failure

Each test here still passes plumb-test's step 1; these say how to write one that does, and what to run where none is kept.

1. **Bound on work:** guard a speed or capacity fix with a bound the slow code breaks (queries, calls, allocations, growth with input size), or the project's benchmark. Never put a wall-clock limit in a functional test.
2. **A trust boundary:** test what it must refuse. Send a caller not entitled (no credential, a lower role, another tenant's identifier), input malformed or past its limits, and a value that would run as code in an interpreter. Assert the refusal and that nothing changed.
3. **Repeats, partial failure or concurrency:** make each happen on purpose. Repeat the call; inject a failure at each step that can stop part way and assert the work completed or left things as they were. Order concurrent callers with a barrier the test controls, or run the race detector. Name the mechanism that keeps the invariant at its file:line, and see the test fail on a wrong version that removes or weakens only it (the lock dropped, the check moved out of its transaction). A missing guard is the fault this test exists for, so here that edit is the realistic wrong version.
4. **A call to another service:** hang the dependency and show other requests are still served.
