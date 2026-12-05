---
name: plumb-audit
description: Use for "audit this repo", "tech debt", "security check", "what can I delete", "audit the tests", "prune the tests", "find test gaps": a read-only health report on a codebase, an area of it, or its test suite, ranked by what to fix first. A diff, branch or pull request is plumb-review's; a compliance audit's evidence, plumb-docs'.
---

# Plumb: audit

Load `plumb`, the charter, before this skill's first step if it isn't loaded: this skill applies it, cites its rules by number and ends in its Output, else the charter's report.

An audit changes nothing it reads: a break, a mutation run or anything else that writes is made in a scratch copy of its own (one per auditor), running only the tests that break concerns, and the copy is removed after. Mode: `code`, `tests` or `both`. For a repository too large for one session, run the project's checks once, after the charter's gate for code the operator hasn't vouched for, then one plumb-auditor agent per area (the areas split along the code's own boundaries, a service, a package, shared code as one of its own, every file in exactly one, listed in the reply), sent as that agent's description says, each with a scratch directory for its full findings (or, where none can start or one couldn't load its skills, that area audited here), and merge and re-rank the findings they return, reading an agent's file only to serve "N more on request", follow a trace or repeat a run, each trace an auditor handed out followed to its end here or by the auditor of the area it entered, else listed under Unchecked with where it stopped, their runs relettered into one sequence that each finding's citations follow, each naming the agent and model that made it; each Fix first finding's run is repeated here before it is reported, else marked as the agent's, unrepeated; say which you did, or why it fits one session. Each auditor starts on the model and effort a `plumb agents:` line sets for it; with `plumb agents: off`, each area is audited here.

Code: bugs the system can actually produce, security holes, against the project's security standard, else OWASP ASVS 5.0 at the level the system's data calls for (Level 1; Level 2 where it holds personal data, money or credentials), each chapter the system has a surface for reported with the reads and runs behind it and its findings, or under Unchecked, tracing from where untrusted input enters as one method within it (a control the code needs and lacks is a finding, never an unchecked area), secrets in the tree and its whole history (location, never value; one ever pushed is reported as compromised, for plumb-operate), each dependency at the version shipped with a published advisory (the ecosystem's advisory database or the project's scanner) and whether the project's use reaches it, what the project's pipelines let the code they run reach (token scope, outside code run with secrets, anything fetched by a floating reference), untested logic, dead code. Tests: load plumb-test, classify each test by plumb-test's "Keep, merge, rewrite or delete", and find gaps by risk, not coverage, each shown, where it can be, by a break the suite survives; and read what the suite doesn't run or can't be trusted on: each skipped, expected-failure or quarantined test with its issue and age (one without an open issue is a finding), each test the CI history shows both passing and failing on one commit where that history is reachable, and the slowest tests by their share of the run. Debt (code that makes change costly) is ranked apart from defects, by its interest: how often the history shows the code changing, times what each change costs because of it, each item with the change that pays it down and what that saves.

## Output

- **Tests:** keep <n> · merge <n> · rewrite <n> · delete <n> · gaps <n> · skipped <n> · flaky <n>
- **Verified:** <V1, V2, … in the charter's Evidence form>
- **Unchecked:** <what the audit didn't reach>
- **Fix first:** <findings numbered from 1, at most 15, ranked by impact on users or data times likelihood, both stated on each finding in plumb-review's brackets (`[impact: …; likelihood: …]`) (a vulnerability also by the project's severity scale, else CVSS's qualitative rating, by version), then debt ranked by interest, then "N more on request">
- **Delete:** <items numbered on from Fix first's last, each with the search that shows it unused and what that search can't see>
- **Suggestions:** <numbered on from the last item above>. <title>: <charter rule 20's offers>

No generic advice.
