# Plumb: debug, kinds of failure

Part of plumb-debug, read whole once the failure is known to be one of the four kinds below.

## Kinds of failure

- **A flaky test,** one that passes and fails on the same code, is a defect in the test or the code, never a pass. A rerun that goes green is reported as the failure it hid. Force its cause before any fix: ordering, timing, shared state, the clock, the network, concurrency. Quarantine needs a yes and a tracked issue, and the test keeps running where its result is seen.
- **A slowdown, hang or leak** is reproduced as a measurement at the size, data and load where it is seen, or as a rate per unit of work (memory retained per request, rows read per call). Trace it with a profile, a thread dump, a heap comparison after equal work, or a query plan on data of matching size, never by reading code. Lock it with plumb-test's bound on work.
- **A rise in cost** is read from billing data: the same window before and after, grouped by service and usage type, ranked by change. Split each change into usage and unit price, and trace it to what changed at its onset. Put the query under Verified.
- **A failure only on one machine** that passes on a machine matching the project's pins (toolchain, lockfile, variables, local services) is the machine's, and needs no test. Bring the machine to the pins by the project's own clean install, never a command that rewrites the lockfile, on a yes. Where nothing pinned would have named the mismatch, offer the check that would, as its own diff.
