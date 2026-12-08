---
name: plumb-audit
description: |
  Use for "audit this repo", "tech debt", "security check", "what can I delete", "audit the tests", "prune the tests", "find test gaps": a read-only health report on a codebase, an area of it, or its test suite, ranked by what to fix first. A diff, branch or pull request is plumb-review's; a compliance audit's evidence, plumb-docs'.
---

# Plumb: audit

An audit produces a health report on a codebase, an area of it or its test suite, at one commit, with findings ranked by what to fix first.

Load `plumb`, the charter, before the first step if it isn't loaded.

An audit changes nothing it reads. Anything that writes (a build, a deliberate break, a mutation run) runs in a scratch copy of the audit's own, removed after.

## Steps

1. **Set the scope.** Name the commit, the area and the mode: `code`, `tests` or `both`, from the request. Read the project's own standards first: its security standard, severity scale and test conventions outrank the defaults below. Name what the system holds (personal data, money, credentials), since that sets how deep the security pass goes.
2. **Run the project's checks once,** as soon as the charter lets the project's code run. Every later step uses these results instead of running the suite again.
3. **Split what one pass can't hold.** Give each area of a repository too large for one session to its own plumb-auditor agent, with the brief its description lists. Split along the code's own boundaries (a service, a package, shared code as its own area), every file in exactly one area, and list the areas in the reply.
   - 3.1 Give each a scratch directory for its full findings, and read that file only to serve "more on request", follow a trace or repeat a run.
   - 3.2 Start each on the model a `plumb agents:` line sets; with `plumb agents: off`, or where none can start, audit each area here.
   - 3.3 Follow each trace an auditor hands out to its end, here or by the auditor of the area it entered; else list it under Unchecked with where it stopped.
4. **Audit the code,** in modes `code` and `both`. Each item needs a run or a file:line; a control the code needs and lacks is a finding, never an Unchecked area.
   - 4.1 **Security:** against the project's standard, else OWASP ASVS 5.0 at Level 1, or Level 2 where the system holds personal data, money or credentials. Report each chapter the system has a surface for, with the reads and runs behind it. Trace untrusted input from where it enters; use the OWASP Top 10 as a cross-check, not the standard.
   - 4.2 **Secrets:** in the tree and its whole history, by location, never by value. A secret ever pushed is compromised until revoked. Cite the provider's validity check or the operator's word for each one shown revoked or expired, and hand every other to plumb-operate.
   - 4.3 **Dependencies:** each one at the version shipped against its ecosystem's advisory database or the project's scanner, and whether the project's code reaches the vulnerable part.
   - 4.4 **Pipelines:** token scope, outside code run with secrets and anything fetched by a floating reference, as OpenSSF Scorecard's checks read them; and whether a build's output can be traced to its source, by SLSA's build track.
   - 4.5 **Defects:** bugs the system can produce, each shown by a run or a trace from its input.
   - 4.6 **Dead code:** each item with the search that shows it unused and what that search can't see (reflection, outside callers, configuration).
5. **Audit the tests,** in modes `tests` and `both`. Load `plumb-test` and read its [pruning.md](../plumb-test/pruning.md) whole. Classify each test by plumb-test's "Keep, merge, rewrite or delete".
   - 5.1 Find gaps by risk, not coverage: show each, where it can be, by a break the suite survives.
   - 5.2 List each skipped, expected-failure or quarantined test with its issue and age; one without an open issue is a finding.
   - 5.3 Where CI history is reachable, list each test that both passed and failed on one commit, and the slowest tests by their share of the run. Without it, run the suite shuffled a bounded number of times in the scratch copy, the runs and their count under Verified, and list each test that failed in some runs only. Say that these runs find order dependence, not a flake rate.
6. **Price the debt.** Debt is code that makes change costly without being a defect. Price each item by its interest: how often the history shows the code changing, times what each change costs because of it. Read that cost from the history: files that must change together, reverts and fixes that followed a change, time from first commit to merge. Give each item the change that pays it down and what it saves.
7. **Grade, rank and confirm.** Grade each finding by Grades and rank each line by harm times how easily it is reached. Repeat here each Blocking finding's run that an auditor made, or mark it as the auditor's, unrepeated. Reletter all runs into one sequence.

## Grades

A grade says what leaving the code as it is would do. A finding that would fit any repository is no finding.

1. **Blocking.** Left as it is, the code causes, or lets someone cause, a failure users or data can meet now: an exploitable vulnerability, a reachable vulnerable dependency, a pushed secret not shown revoked or expired, a path that loses or exposes data, a pipeline that runs outside code with secrets.
2. **Should fix.** It causes no failure now, but makes failure likelier or change costlier, as the code or its history shows: high-interest debt, risky logic no test would catch breaking, a vulnerable dependency the code doesn't reach, a required ASVS control missing with no reachable exploit, a skipped test with no issue, a flaky test.
3. **Suggestion.** It costs little to leave: low-interest debt, dead code, slow tests, tests to merge, a pushed secret shown revoked or expired (rewriting history to remove it is an option).

4. Rate a vulnerability on the project's severity scale, else CVSS's qualitative rating with its version, beside its grade.
5. Judge how easily a finding is reached, and write it, as plumb-review's Grades and finding form say. Its fix is the change that removes the failure or pays down the debt.

## Report

The first sentence gives the verdict, the scope and the commit. Then a body: the areas and who audited each, the ASVS level and chapters covered, and for tests the counts kept, merged, rewritten, deleted, gaps, skipped and flaky.

- **Verdict:** <act now | fix in the normal course | sound>, on <commit>, <mode>, <scope>
- **Assumed:** A1. <title>: <a reading taken without asking (the scope, the data held, the security level), its support, and what changes if it is wrong>
- **Verified:** <the runs, V1, V2, …, each auditor's relettered and named by agent and model; each search that found nothing>
- **Unchecked:** <each ASVS chapter, area, trace or history the audit did not reach, and why>
- **Blocking:** <findings, or none>
- **Should fix:** <findings, defects first, then debt by interest, or none>
- **Suggestions:** <findings; then what to record for the next session>

Show at most 15 findings in full across the three finding lines, then "<n> more on request". The verdict is act now while a Blocking finding stands, fix in the normal course while only Should fix findings remain, and sound when neither does.
