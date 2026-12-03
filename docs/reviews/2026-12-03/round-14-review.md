# Round 14 review: quality attributes

Lens: quality attributes a principal engineer expects (performance, accessibility, observability, cost, maintainability, data lifecycle): covered, proportionate, not speculative. Branch claude/project-thread-crf3za as batch 4 left it (charter 17,992 characters).

## Verdict

Plumb measures qualities well once someone makes a claim: Qualities, plumb-test's bound on work, plumb-debug's profile and plumb-operate's signals, burn rates and retiring all meet the bar. The gaps are what code gets by default when no one names a quality. A fallback or a missed scheduled run goes unseen. A result set, cache or table has no bound, and rule 7 can be read as forbidding one. A new copy of personal data escapes the erasure questions. Cost chosen in code first shows up at a deploy that plumb may never run. One accessibility mandate goes the other way and asks for tests that catch nothing, against rules 16 and 17. Every fix below lands in plumb-build or plumb-plan, and none adds to the charter.

### 1. Degraded and missing work is invisible: a fallback, a retry or a scheduled run that never happens raises no error and emits no signal
- Where: plumb/skills/plumb-build/SKILL.md:24 (Calls out: "a defined outcome for its users while the dependency is slow or down (a fallback, a queued retry, …)"); plumb/skills/plumb/SKILL.md:38 ("Code that runs where no one watches it shows, through the signals the project already has, whether it is working"); plumb/skills/plumb-operate/SKILL.md:30 (bounded cardinality is said only there); plumb/skills/plumb-plan/SKILL.md:19 (design headings).
- Problem: Calls out requires a fallback, and rule 11 has each error handled once, where something can act on it. A fallback is that handling, so nothing logs or counts it. The charter's one observability sentence asks whether the code "is working". A fallback path is working by every signal the project has.
  - The failure: "serve cached prices when the pricing service times out." The fallback passes plumb-build. The upstream is then down for three days, users see stale prices, and no signal moves.
  - The same holds for a nightly job whose scheduler stops firing. Its absence is no error, so rule 11 never applies.
  - The only text on label cardinality sits in plumb-operate, which a build session doesn't load. A build change that labels a request counter with `user_id` meets no rule.
  - plumb-plan's design headings have no place to say how the component will be seen working. So a plan review never asks.
- Authority: Google SRE book, ch. 22 "Addressing Cascading Failures": graceful degradation should rarely trigger, and you should monitor and alert when too many servers enter these modes. Google SRE book, ch. 6 "Monitoring Distributed Systems": the four golden signals. Prometheus docs, "Instrumentation", batch jobs: the key metric of a batch job is the last time it succeeded. Prometheus docs, "Metric and label naming": do not use labels for high-cardinality dimensions such as user IDs.
- Proposal:
  - Add to plumb-build after Calls out: "**Signals.** What the change adds that runs where no one watches it (a request path, a consumer, a scheduled job, a fallback or retry taken) emits, through the project's existing instrumentation, what its users get: each outcome counted, its latency, a fallback or retry counted as degraded, and for scheduled work the time of its last success, so that a stopped run shows. Every label takes a bounded set of values, never an identifier. A test shows the signal moving on the failure it reports (charter rule 16). Where the project has no instrumentation, that is named under Suggestions, never built speculatively."
  - In plumb-plan's design (:19), append to the Dependencies heading's text: "and, for the component as a whole, the signal that shows it serving users and the objective the project holds it to (plumb-operate)".

### 2. Nothing bounds what code accumulates or returns, and rule 7 reads as forbidding the bound
- Where: plumb/skills/plumb/SKILL.md:22 (rule 7: "no option, abstraction or optimisation without a present need"); plumb/skills/plumb-build/SKILL.md:22 (Qualities applies only to "a claim about a quality"); plumb/skills/plumb-plan/SKILL.md:19 (Contracts: "signature or schema, an example call and its response, every error, how it is versioned").
- Problem: The charter's real-conditions paragraph names data sizes, but nothing in plumb says that what grows needs a limit. Rule 7 hands an agent a reason to refuse one: "no … optimisation without a present need".
  - The failure: "add an endpoint listing a customer's orders" ships an unpaged query. "Cache user lookups" ships an in-process map with no eviction, which is plumb-debug's leak ticket in six months. A queue is unbounded. A temp file is never removed.
  - Each passes plumb-build. The tests run on ten rows, and no quality was claimed, so Qualities never fires.
  - plumb-plan's Contracts never asks for limits. Paging added later changes what existing callers get, so it is a breaking change that rule 3 must then stage across releases.
- Authority: Nygard, Release It! 2nd ed. (2018). Ch. 4 "Unbounded Result Sets". Ch. 5 "Steady State": for every mechanism that accumulates a resource, some other mechanism must recycle it. Ch. 5 "Back Pressure". Google AIP-158 "Pagination": list methods support pagination from the start, because adding it later breaks existing callers.
- Proposal:
  - Add to plumb-build after Qualities: "**Bounds.** Whatever the code accumulates or returns (a result set, a cache, a queue, a buffer, a file, rows it writes) has a limit at the sizes it will meet and a defined outcome when the limit is reached: paging, eviction, back pressure, refusal or expiry. A test reaches the limit. A bound is the real-conditions paragraph of the charter, never the optimisation charter rule 7 holds back."
  - In plumb-plan's Contracts (:19), replace "every error, how it is versioned" with "every error, its limits (page size, payload size, rate) and what a caller gets past them, how it is versioned".

### 3. A new copy of personal data the project already holds reaches no retention or erasure question
- Where: plumb/skills/plumb-build/SKILL.md:13 (Size it: "a kind of personal data stored or sent to another party"); plumb/skills/plumb-plan/SKILL.md:16 ("for each kind of personal data … how long it is kept and how it is erased").
- Problem: Round 10 widened the trigger to data sent to another party. A copy kept inside the system still triggers nothing, because it is neither a new kind nor sent.
  - The failure: "index user profiles in the search service", "cache account records in Redis" or "export orders nightly to the analytics bucket". None adds a kind of personal data, so plumb-build never loads plumb-plan.
  - The existing deletion and correction path then misses the new copy. A deleted account stays searchable, and the export outlives the retention period.
  - plumb-operate's "an erasure covers every copy" applies only when a system is retired.
- Authority: GDPR Art. 5(1)(e) (storage limitation) and Art. 17(1) (erasure without undue delay, which binds every copy the controller holds). ISO/IEC 27001:2022 Annex A 8.10 "Information deletion". OWASP ASVS 5.0, V14 "Data Protection".
- Proposal:
  - In plumb-build step 2, replace "a kind of personal data stored or sent to another party" with "a kind of personal data stored, or a new place it is copied to (a cache, an index, an export, a log, another party)".
  - In plumb-plan step 3, replace "how long it is kept and how it is erased" with "how long it is kept, and how erasure and correction reach every copy (replicas, caches, indexes, exports, backups), each shown by a run".

### 4. Running cost is decided in code but first stated at a deploy plumb may never run
- Where: plumb/skills/plumb-operate/SKILL.md:14 ("A change that moves cost (a scale, a store, a region, a log or metric volume) states its cost … when asking for its yes"); plumb/skills/plumb-plan/SKILL.md:15 (cost weighed only for "an option someone else runs") and :33 (Goal qualities: speed, availability, security, accessibility, localisation, data kept; no cost); plumb/skills/plumb-build/SKILL.md:22 and :26 (Qualities and Models say nothing of cost).
- Problem: Cost is fixed when the code is written, and plumb first asks about it at the deploy's yes. Most projects deploy on merge from a pipeline, so that yes never comes.
  - The failure: "summarise each support ticket with the model on create". plumb-build's Models section checks trust. Nothing asks the tokens per call times 40,000 tickets a day.
  - The same holds for an info-level log line inside a per-item loop, or a per-tenant metric label. Each multiplies a bill.
  - The report, the pull request and the review all pass without one line on what the change will cost to run.
- Authority: AWS Well-Architected Framework, Cost Optimization Pillar, design principle "Measure overall efficiency" (cost per unit of business output). FinOps Foundation, FinOps Framework, capability "Unit Economics". Google Cloud Architecture Framework, cost optimization: cost is a design constraint alongside reliability and performance.
- Proposal:
  - In plumb-build Qualities, append: "A change that moves what the system spends per unit of load (calls to a metered service or model, bytes stored, logged or sent, compute per request, metric series) states that cost at the load it will meet under Risk and way back. The figure comes from the provider's price, cited with its date, and is marked (inferred) where the load is unmeasured. Where an option at the same correctness costs materially less, it is named under Decided."
  - In plumb-plan's Goal (:33), insert "running cost at that load," after "availability,".
  - plumb-operate's sentence then covers what only the deploy changes (scale, region) and stays as it is.

### 5. The design's Stored data omits growth, retention and the read path's index for all data, not only personal data
- Where: plumb/skills/plumb-plan/SKILL.md:19 ("**Stored data** (each new or changed stored shape with its keys and constraints and what writes and reads it)").
- Problem: plumb-plan step 3 asks how long data is kept only for personal data. The design heading every new store passes through asks neither size nor lifetime.
  - The failure: a plan adds an `audit_events` or `webhook_deliveries` table, and plumb-review judges it "by plumb-plan in full" without a finding.
  - Eighteen months later the table holds two terabytes. Its main read scans, its backups miss plumb-operate's recovery time, and a deletion job becomes a migration that needs batching under load.
- Authority: Kleppmann, Designing Data-Intensive Applications (2017), ch. 1 "Describing Load" and ch. 3 (indexes trade write cost for read paths). ISO/IEC 27001:2022 Annex A 8.10 (information deleted when no longer required). Google SRE book, ch. 26 "Data Integrity" (retention as a designed property of each store).
- Proposal: Replace the heading's text with "**Stored data** (each new or changed stored shape with its keys and constraints, what writes and reads it and the index each read uses, its size and growth at the Goal's load, and how long each record is kept and what removes it)". This also lets finding 2's bound on "rows it writes" point to it.

### 6. The accessibility test mandate covers every changed component, against rules 16 and 17
- Where: plumb/skills/plumb-build/SKILL.md:22 ("where the project's tests can drive the interface, a changed component keeps a test that runs the automated check and walks its keyboard path").
- Problem: The trigger is "a changed component", whatever the change. Rule 16 admits a guard only for a realistic fault it is seen to catch. Rule 17 says "none for code that decides nothing".
  - The failure: a copy fix or a spacing token on a button obliges an end-to-end keyboard walk that no wrong version of that change can fail. That is the test rule 16 forbids, and it slows the suite.
  - An agent faced with the contradiction picks one rule at random. A sample that writes the test and one that skips it are both compliant.
  - Meanwhile a change to contrast or to a control's state, which an automated check does catch, is treated no differently.
- Authority: plumb's own charter rules 16 and 17. W3C WAI, "Evaluating Web Accessibility Overview" and WCAG 2.2 Understanding docs: each success criterion concerns a specific property (focus order 2.4.3, name, role, value 4.1.2, contrast 1.4.3), so a test is chosen by the property a change can break. Google, Software Engineering at Google (2020), ch. 11: a test's cost is justified by the failure it can catch.
- Proposal: Replace "a changed component keeps a test that runs the automated check and walks its keyboard path (focus order, operation, each control's accessible name)" with "a change that can alter what a keyboard or assistive technology meets (structure, focus, a control's name, role or state, contrast) keeps a test that runs the automated check and walks that keyboard path, seen failing as charter rule 16 says".
