# Plumb: debug, kinds of failure

Part of plumb-debug, read whole once the failure is known to be one of the kinds below.

## Kinds of failure

1. **An intermittent failure** is measured as a rate p, which steps 2, 5 and 7 of the skill use.
   - Repeat until at least 5 failures are seen, capped at a run budget named under Decided, as plumb-test's step 7 caps a flaky test's runs.
   - Take p as the lowest rate at which f failures or more in n runs still has a 5% chance (the one-sided 95% Clopper-Pearson lower bound). For 5 failures in 20 runs, p is 0.104, not 0.25.
   - This prints it for f failures in n runs, to about 12 digits and at once for any n:
     ```
     python3 -c "from math import exp, log, log1p; from itertools import accumulate; from functools import reduce; f, n = 5, 20; c = list(accumulate((log((n - j) / (j + 1)) for j in range(f - 1)), initial=0.0)); tail = lambda p: 1 - sum(exp(c[i] + i * log(p) + (n - i) * log1p(-p)) for i in range(f)); print(reduce(lambda b, _: (b[0], sum(b) / 2) if tail(sum(b) / 2) >= 0.05 else (sum(b) / 2, b[1]), range(60), (0.0, 1.0))[0])"
     ```
   - Where the budget ends with 1 to 4 failures, take the bound at that f and report it. The runs a lock or a bisect needs then grow sharply: 1 failure in 10 runs gives step 5's k = 1347, against 63 for 5 in 20.
   - With no failure in N runs, report only that the rate is below 3/N at 95% confidence. The failure is not reproduced, and no lock or bisect can be sized from a rate.
2. **A flaky test,** one that passes and fails on the same code, is a defect in the test or the code, never a pass. A rerun that goes green is reported as the failure it hid. Force its cause before any fix: ordering, timing, shared state, the clock, the network, concurrency. Quarantine needs a yes and a tracked issue, and the test keeps running where its result is seen.
3. **A slowdown, hang or leak** is reproduced as a measurement at the size, data and load where it is seen, or as a rate per unit of work (memory retained per request, rows read per call). Trace it with a profile, a thread dump, a heap comparison after equal work, or a query plan on data of matching size, never by reading code. Lock it with plumb-test's bound on work.
4. **A rise in cost** is read from billing data: the same window before and after, grouped by service and usage type, ranked by change. Split each change into usage and unit price, and trace it to what changed at its onset. Put the query under Verified.
5. **A failure only on one machine** that passes on a machine matching the project's pins (toolchain, lockfile, variables, local services) is the machine's, and needs no test. Bring the machine to the pins by the project's own clean install, never a command that rewrites the lockfile, on a yes. Where nothing pinned would have named the mismatch, offer the check that would, as its own diff.
