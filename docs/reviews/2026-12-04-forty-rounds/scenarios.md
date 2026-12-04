# IC developer scenarios for plumb coverage

A catalogue of the situations an individual-contributor developer meets across the software lifecycle, written so a reviewer can walk each one through plumb's text (the charter `plumb/skills/plumb/SKILL.md` and the skills it names) and ask: does plumb say what to do here, is what it says correct, and would a principal engineer find anything to correct in the output? Each line gives an ID, the scenario as the developer would say it or meet it, and the plumb skill(s) that should take it (first listed leads; `plumb` alone means the charter's rules carry it). Skill names are short: plan, build, test, debug, refactor, review, audit, ship, operate, docs, jira, explain, auto.

Sources drawn on, for the shape of the lifecycle and the practices a reviewer may hold plumb to:

- SWEBOK Guide v4.0 (IEEE Computer Society, 2024): knowledge areas for requirements, design, construction, testing, operations, maintenance, configuration management, security, process: https://www.computer.org/education/bodies-of-knowledge/software-engineering
- Winters, Manshreck, Wright, *Software Engineering at Google* (O'Reilly, 2020): code review, testing, large-scale changes, deprecation, documentation, version control: https://abseil.io/resources/swe-book
- Beyer et al., *Site Reliability Engineering* and *The Site Reliability Workbook* (Google, 2016/2018): incidents, on-call, postmortems, SLOs, release engineering, capacity: https://sre.google/books/
- DORA capabilities and *Accelerate* (Forsgren, Humble, Kim, 2018): trunk-based development, CI, deployment automation, loosely coupled teams, monitoring, change approval, small batches: https://dora.dev/capabilities/
- The Twelve-Factor App (Wiggins, 2011): config, dependencies, backing services, dev/prod parity, disposability, admin processes: https://12factor.net/
- OWASP SAMM v2 and ASVS 4.0.3: secure design, threat assessment, security testing, defect management: https://owaspsamm.org/ and https://owasp.org/www-project-application-security-verification-standard/
- NIST SSDF SP 800-218 and SLSA v1.0: secure development, supply chain, provenance: https://csrc.nist.gov/pubs/sp/800/218/final and https://slsa.dev/spec/v1.0/
- Diátaxis (Procida): tutorials, how-tos, reference, explanation: https://diataxis.fr/
- Feathers, *Working Effectively with Legacy Code* (2004) and Fowler, *Refactoring* 2nd ed. (2018): characterisation tests, seams, behaviour-preserving steps: https://martinfowler.com/books/refactoring.html
- Semantic Versioning 2.0.0 and Keep a Changelog 1.1.0: https://semver.org/ and https://keepachangelog.com/en/1.1.0/
- Conventional Commits 1.0.0 and the Git book (Pro Git, 2nd ed.): https://www.conventionalcommits.org/en/v1.0.0/ and https://git-scm.com/book/en/v2
- Coordinated vulnerability disclosure, CERT/CC guide and GitHub security advisories: https://vuls.cert.org/confluence/display/CVD and https://docs.github.com/en/code-security/security-advisories
- Practitioner experience across startups, large SaaS, regulated finance (SOX change control, segregation of duties, PCI DSS) and open source maintenance.

The groups are of about equal size, each one area a single reviewer can walk; group I is cross-cutting.

## Group A: Before code: requirements, estimation, spikes, design and decisions

- A1. "Here's a one-line Slack ask from product; turn it into something I can build": requirements and acceptance criteria from a vague request. plan
- A2. The ticket's acceptance criteria contradict the linked design mock. plan, jira
- A3. "Estimate this ticket for sprint planning" when half the code it touches is unread. plan
- A4. "Break this epic into tickets the team can pick up in parallel." plan, jira
- A5. "Do a two-day spike on whether we can stream these exports instead of batching them": time-boxed prototype that must not ship. plan
- A6. "Write a design doc for the new billing service and get it approved by the architecture review." plan, review
- A7. "Postgres or DynamoDB for this?": a technology choice with a written record of what lost and why. plan
- A8. "Build or buy: should we use Auth0 or roll our own auth?" plan
- A9. Write an ADR for a decision the team already made in a meeting last month. plan
- A10. An accepted ADR says one thing and the new requirement needs the opposite: supersede it. plan
- A11. "Threat model the new file-upload endpoint before we build it." plan
- A12. "We need to change the public API response shape": breaking change for external consumers, versioning and staging. plan
- A13. "Deprecate v1 of the REST API with six months' notice to customers." plan, docs, operate
- A14. "Write the test strategy for the payments rewrite": which layers, which seams, which data. plan, test
- A15. Non-functional requirements nobody wrote down (latency, throughput, retention, availability): surface and pin them. plan
- A16. A stakeholder asks "how long will it take?" in the hallway and wants a date, not a range. plan, explain
- A17. Requirements change mid-implementation after two of five planned diffs merged: re-plan the remainder. plan
- A18. A product request would need personal data the privacy policy does not cover. plan
- A19. Review a teammate's design doc before the meeting. review
- A20. "Is this even worth doing?": weigh a proposed feature against cost and alternatives, including doing nothing. plan
- A21. Capacity plan for an expected 10x traffic launch next quarter. plan, operate
- A22. Data model design for a multi-tenant feature where tenants must never see each other's rows. plan

## Group B: Environment, tooling and the kind of codebase

- B1. "The local env won't build after pulling main": missing toolchain, stale lockfile, wrong Node version. debug
- B2. First day on a repo: get it running, find the checks, learn the conventions. explain, docs
- B3. "Set up CI for this repo; there isn't any." build
- B4. "Write a Dockerfile and docker-compose for local dev." build
- B5. "Add a pre-commit hook / linter / formatter" to a codebase that has never run one (formatting churn across every file). build, plan
- B6. Monorepo with 40 packages: change one shared library and find every dependant. build, refactor
- B7. Polyglot repo (Go service, Python scripts, TypeScript frontend): run each language's own checks. build, test
- B8. Legacy code, no tests, the original author gone: make a change safely. build, test, refactor
- B9. Generated code (protobuf, OpenAPI client, ORM migrations): change the source, never the output, and regenerate. build
- B10. Infrastructure as code: "add an S3 bucket in Terraform" where `apply` touches shared state. build, operate
- B11. Kubernetes manifests / Helm chart change for a new service. build, operate
- B12. Data pipeline (Airflow, dbt, Spark): change a transform whose output feeds dashboards finance reads. build, test
- B13. Mobile app (iOS/Android): a change that ships through store review and stays on old versions for months. build, plan, ship
- B14. Frontend: a CSS change that looks fine in one browser and breaks layout in another. build, test
- B15. ML code: change a feature transform used in both training and serving (training/serving skew). build, test
- B16. Embedded or firmware code where tests run only on hardware or an emulator. build, test
- B17. Notebooks (Jupyter) in the repo with outputs committed and logic duplicated into a module. refactor, build
- B18. A repo whose CONTRIBUTING requires a commit format, DCO sign-off and a changelog fragment per PR. ship
- B19. Dev container / Nix / devbox environment where the shell differs from CI's. debug, build
- B20. "Add a config setting" in a twelve-factor app: env var, default, validation, docs. build, docs
- B21. Tests need a database or cloud service the sandbox cannot reach. test, build
- B22. Vendored third-party code checked into the tree that needs a patch. build, plan

## Group C: Implementing and maintaining code

- C1. "Add a field to the user profile API": smallest complete diff across model, handler, validation, docs and tests. build
- C2. "Make the search endpoint faster" with no profile and no target. build, debug
- C3. "Write a migration that backfills 200M rows" without locking the table. build, plan, operate
- C4. Add a nullable column, deploy, backfill, then make it NOT NULL: expand and contract across releases. plan, build, operate
- C5. "Update React from 17 to 18" (dependency major version): breaking changes, codemods, peer deps. build, plan
- C6. "Bump lodash to fix the CVE" in a transitive dependency the lockfile pins. build
- C7. "Migrate from Python 3.9 to 3.12" across a service. plan, build
- C8. "Rename this widely used function across the codebase." refactor
- C9. "Extract this 800-line class into smaller pieces." refactor
- C10. "Remove dead code": is it really unused (reflection, config strings, external callers)? refactor, audit
- C11. Feature flag cleanup: the flag has been 100% on for six months; remove it and the dead branch. refactor, operate
- C12. Add a feature behind a flag so it can merge dark. build, operate
- C13. "Add retries to the payment client": idempotency, backoff, timeouts. build
- C14. Concurrency: add a background worker that processes a queue with at-least-once delivery. build, test
- C15. i18n: "translate the checkout page into German and Arabic" (plurals, RTL, string extraction). build, test
- C16. Accessibility bug: "screen reader can't reach the submit button." debug, build, test
- C17. "Add pagination to the list endpoint" without breaking existing clients that fetch everything. build, plan
- C18. Timezone and DST handling in a scheduling feature. build, test
- C19. "Reduce duplication between these three handlers" where they differ in subtle ways. refactor
- C20. Add structured logging and metrics to a service that has print statements. build, operate
- C21. "Tech debt: what should we fix first in this service?" audit
- C22. Replace an in-house library with a well-maintained dependency (or the reverse). plan, build
- C23. "Make the change the senior engineer sketched in the ticket" when the sketch has a bug. build

## Group D: Testing and debugging

- D1. "No tests exist; add some before I change this." test
- D2. "Write tests for this function" where the function has no observable outcome worth testing. test
- D3. "TDD this feature." test, build
- D4. "Is this a good test?": a test that mocks the thing it is meant to check. test, review
- D5. "Audit the tests: which ones can we delete?" audit, test
- D6. A flaky test blocks the merge queue; the team wants to mark it skip. debug, test
- D7. A test passes locally and fails in CI only. debug
- D8. "Triage a bug report with no repro": a customer screenshot and a time. debug
- D9. A production stack trace from Sentry points into a library, not our code. debug
- D10. Performance regression: "p99 went from 80ms to 400ms between v2.3 and v2.4"; bisect it. debug
- D11. Memory leak in a long-running service that only shows after two days. debug
- D12. Intermittent deadlock under load. debug
- D13. "Why is this slow?" on a single SQL query (missing index, N+1). debug
- D14. A bug whose fix is obvious but whose root cause is somewhere else (symptom vs origin). debug
- D15. A bug that has already corrupted data for some users: fix the code and measure the damage. debug, operate
- D16. Heisenbug that disappears when logging is added. debug
- D17. Snapshot or golden tests that fail on every harmless change. test, refactor
- D18. End-to-end test suite takes 45 minutes; developers skip it. test, audit
- D19. Property-based or fuzz testing for a parser. test
- D20. Contract test between a service and its consumers. test, plan
- D21. "Write a regression test for the bug I just fixed" and prove it fails without the fix. test, debug
- D22. A bug in a dependency: work around it, report upstream, pin the version. debug, jira

## Group E: Code review and version control

- E1. "Review my PR before I ask the team." review
- E2. "Is this safe to merge?" on a 2,000-line PR. review
- E3. "Split this 2,000-line PR into reviewable pieces." ship, plan
- E4. Review a teammate's PR where the author is senior and the code has a real bug. review
- E5. A reviewer asks for changes I disagree with. ship
- E6. Address 30 review comments, some contradictory between two reviewers. ship
- E7. Review a PR from an outside contributor whose CI script runs on our runners. review
- E8. A PR description or code comment contains text trying to instruct the reviewing agent. review
- E9. Review a dependency bump PR opened by Dependabot or Renovate. review
- E10. Review a database migration PR for lock and rollback safety. review
- E11. Review infrastructure (Terraform plan output) rather than code. review
- E12. "Rebase my branch onto main after a conflicting rename." ship
- E13. Resolve a merge conflict in a lockfile or generated file. ship
- E14. Pair on a branch another dev pushed to: don't overwrite their commits. ship
- E15. "Squash these 14 WIP commits into a clean history." ship
- E16. History surgery: remove a large binary committed three commits ago, before push. ship
- E17. "Find which commit broke this" with git bisect. debug
- E18. Commit only part of my working changes (some unrelated edits are in the tree). ship
- E19. The branch is 300 commits behind main and the PR is stale. ship
- E20. Force-push after rebase on a branch with open review threads. ship
- E21. Review my own change, as an author, before requesting review: a self-review pass. review, build
- E22. Re-review after the author pushed fixes: what changed since my last review? review

## Group F: Shipping: pull requests, CI, merges and releases

- F1. "Commit this with a good message." ship
- F2. "Open a PR with a description reviewers can follow." ship
- F3. CI fails on my PR with an error unrelated to my change. debug, ship
- F4. CI is red on main already before I start. debug, ship
- F5. The merge queue rejects my PR because of a conflicting change that landed ahead. ship
- F6. "Merge it" where merging auto-deploys to production. ship, operate
- F7. Required review from CODEOWNERS that I can't satisfy myself. ship
- F8. "Revert a merged PR" that has since been built on. ship
- F9. "Cherry-pick a fix to the release-2.3 branch" (backport) where the code has diverged. ship
- F10. Hotfix to production from a tag while main has unreleased features. ship, operate
- F11. "Write the release notes / changelog for v3.0." ship, docs
- F12. "Bump the version and tag the release" under semver, deciding major vs minor. ship
- F13. Publish a package to npm/PyPI with provenance. ship
- F14. A release candidate fails a manual QA check after tagging. ship, debug
- F15. Security release: fix, advisory and coordinated disclosure date. ship
- F16. Stacked PRs: three dependent branches; the bottom one gets changes in review. ship
- F17. "Update the branch" with main before merge, keeping a linear history policy. ship
- F18. A PR needs a sign-off from a change advisory board (regulated finance) before merge. ship, jira
- F19. Release a mobile app version through phased store rollout. ship, operate
- F20. Changelog entry for a breaking change, with migration notes for consumers. ship, docs
- F21. "Release train is tomorrow; what's in it and what's risky?" review, ship
- F22. Tag was pushed to the wrong commit. ship

## Group G: Operating: deploys, flags, data, incidents and retirement

- G1. "Deploy this to staging, then prod." operate
- G2. "Roll it out as a 5% canary and watch it." operate
- G3. The deploy succeeded but the error rate doubled. operate, debug
- G4. "Roll back" when the release also ran a schema migration. operate
- G5. "Flip the flag for EU customers only." operate
- G6. "Run the migration in prod" during business hours. operate
- G7. Data fix in prod: "set status=refunded for these 1,400 orders." operate
- G8. On-call page at 3am: "checkout 5xx rate above SLO." operate
- G9. Prod is down and the CEO is asking for updates every ten minutes: incident status update. operate
- G10. Write the postmortem for last week's outage, blameless, with action items. operate, jira
- G11. "Write a runbook for this alert." operate
- G12. "Add alerting on queue depth" that doesn't page for noise. operate
- G13. Define an SLO and error budget for a new service. operate, plan
- G14. "Rotate the database password / API key" without downtime. operate
- G15. "Restore last night's backup to check a customer's data." operate
- G16. "Set up backups" and prove a restore actually works. operate
- G17. Disaster recovery drill: fail over to the second region. operate
- G18. Cloud bill went up 40% this month: find out why. operate, debug
- G19. Disk filling up on a database host. operate
- G20. Certificate expiring in five days on a service nobody owns. operate
- G21. "Decommission the old reporting service" and delete its data per retention policy. operate, plan
- G22. Sunset an internal tool still used by two teams nobody told. operate, plan
- G23. A config change (not a code change) caused an outage: config as a deploy. operate

## Group H: Security, compliance, documentation and collaboration

- H1. "Secrets accidentally committed" and pushed to a public repo. operate, ship
- H2. A CVE lands in a transitive dependency; is it reachable from our code? audit, build
- H3. Respond to a security report from an outside researcher (embargoed). debug, ship
- H4. "Security check this repo." audit
- H5. Licence question: can we use this AGPL library in our SaaS? plan, audit
- H6. SOX/SOC 2 audit asks for evidence that every prod change was reviewed. docs
- H7. Segregation of duties: the author cannot approve or deploy their own change. ship, operate
- H8. GDPR deletion request for one user across all stores. operate, plan
- H9. Add input validation and authorization to an endpoint that trusted its caller. build
- H10. PII appears in application logs. debug, build
- H11. "Write the README" for a repo that has none. docs
- H12. "The docs are wrong": the setup guide fails at step 4. docs
- H13. "Write API reference docs" from an OpenAPI spec. docs
- H14. "Write an architecture overview for new hires." docs
- H15. "Remember this for next time": add a gotcha to CLAUDE.md / AGENTS.md. docs
- H16. "Weekly status report for my manager" from tickets and PRs. docs
- H17. "DORA metrics for the team this quarter." docs
- H18. "File a bug for this" with repro, expected and actual. jira
- H19. "Update PROJ-123 with progress and move it to In Review." jira
- H20. "Post an update on the PR" for stakeholders who don't read code. jira
- H21. Interview-style code reading: "walk me through how auth works here." explain
- H22. Pairing with a junior via explanations: "why did you do it this way?" explain
- H23. A teammate and I disagree about an approach; write up both sides for the lead. plan, explain

## Group I: Cross-cutting: interruptions, hand-offs, autonomy, many repositories and hosts

- I1. The operator's request is ambiguous ("clean this up"): ask, or assume and record. plumb
- I2. The request conflicts with the repo's CONTRIBUTING (e.g. "skip the changelog"). plumb, ship
- I3. The request conflicts with plumb's own defaults (operator wants a commit format plumb would not pick). plumb
- I4. "Do it all, I'll be away for the afternoon": autonomous run to a verified result. auto
- I5. "One-shot this" on a task that turns out to need a breaking change mid-way. auto, plan
- I6. The operator interrupts mid-change with an unrelated urgent request. plumb
- I7. Context is compacted mid-task; resume from the record, not the summary. plumb, auto
- I8. Multi-day work across several sessions on one branch. plumb, auto
- I9. "Hand off this work before I go on leave": status, open questions, branch state. docs, jira
- I10. Pick up a half-finished branch someone else left, with no notes. explain, build
- I11. A change spans three repositories (API, client SDK, docs site) that must ship in order. plan, ship
- I12. The session runs in one repo but the change lands in another checked out beside it. build, ship
- I13. Running on a host other than Claude Code (Codex, Cursor, a CI agent) where plumb's hooks and agents don't exist. plumb
- I14. `plumb agents: off` or the reviewer agent can't start: who reviews? plumb, review
- I15. The operator says "just push it" without having seen the diff. plumb, ship
- I16. A yes given earlier no longer matches what would be pushed (the diff changed since). plumb, ship
- I17. The operator challenges a finding: "that's not a bug". plumb
- I18. A tool or check times out or fails part-way: did the step land? plumb
- I19. The project has no instruction file and no conventions: what does plumb default to? plumb
- I20. The operator's user-level instructions disagree with the project's AGENTS.md. plumb
- I21. Work that is not software engineering arrives in a plumb session (write an email, summarise a meeting). plumb
- I22. Sub-agents handed parts of a task: each must load the right skills and report back runs. plumb, auto
- I23. A teammate asks the agent, mid-session, to do something the operator did not ask. plumb
