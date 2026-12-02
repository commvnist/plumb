# Round 5 triage (requirements, design and planning)

12 findings, all accepted.

1. Accepted: round 1's "every reader changes in the same diff and deploy" exception was wrong under rolling deploys, canaries and rollbacks. Rule 3 now: not breaking only if it restores documented behaviour or no reader can meet both forms (nothing written outlives the deploy, no old copy runs beside the new, a rollback's version reads what the new writes). Rule 5's Moving pointer cut for room (plumb-build's Upgrades holds it).
2. Accepted: Goal names the success signal, its reading now and when it is read again.
3. Accepted: each step says how it reaches users and the signal that shows its own failure; flags proven and watched in each state.
4. Accepted: outcomes cite their source or are marked proposed until a yes.
5. Accepted: design parts are headings (Context, Contracts, Stored data, Dependencies, Test strategy); test strategy has headings; step levels come from the strategy.
6. Accepted: Dependencies part (timeouts, bounded retries with backoff and jitter where a repeat is safe, behaviour while down).
7. Accepted: hosted options weighed on data sent and approval, committed availability, cost at load, exit.
8. Accepted: plan's Decided and Verified follow the charter (strongest alternative, citation or judgment, V letters).
9. Accepted: data minimisation and legally required assessments.
10. Accepted: dates only from delivery history via plumb-docs' Forecast.
11. Accepted: deprecation removal not tied to a major version except for versioned packages.
12. Accepted: value order after the first slice and a marked stopping point.

Charter trims for the bound: "(stored, queued, cached)" and the issue-form example dropped. gf-large-platform's guard moved to the new estimate sentence.
Checks: all static checks and scripts/test_*.py pass.
