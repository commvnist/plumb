# Rounds 16 to 18: triage

Three reviewers found the same gap from three lenses: plumb-build's standards never load in a bug fix (round 16 finding 6, round 17 finding 1, round 18 finding 3). It is taken once, by round 18's form, as noted under round 17.

## Round 16 (token budget)

1. Accepted. A later review round continues the same reviewer agent where the host can, and a fresh one gets the findings, the commit judged and the evidence only where none can be continued (plumb-reviewer's description, plumb-build step 7).
2. Accepted. The reviewer loads plumb-docs only for a doc, report, skill or instruction file the change writes.
3. Adapted. The lint's docstring now says the bound is an estimate, gives the inferred 3.3 to 3.6 characters a token and the observed full re-attach, and CONTRIBUTING says a skill's last part is the one a cut copy loses first. Declined: recording real token counts from the provider's counting endpoint. It needs an API key in CI and on every contributor's machine, which the free static checks are built to avoid; the owed `/compact` case (round 17 finding 4) measures what matters, whether the tail survives.
4. Accepted. `lint_skills.py` pins each set a session loads (the charter, a skill and what its preamble loads, and the reviewer's round on a code change) beside each file; CONTRIBUTING asks a change that grows one to state the growth and what it buys.
5. Accepted. The no-agent wording in plumb-build step 7 and plumb-auto step 6 is cut, leaving the charter's agents paragraph and plumb-review's Reviewed line; plumb-review sends the reviewer what its description lists.
6. Accepted as round 18 finding 3 (below).
7. Accepted. Every skill's opening drops the restated load clause and the "since" clause; plumb-test's duplicate sentence is merged; plumb-build and plumb-ship lose their justification clauses.
8. Adapted. The per-request reminder is the proposed 37-word sentence. Declined: dropping the charter's opening from the compaction note on Claude Code. The charter gate holds only edits, commits and pushes, so an answer-only turn after a compaction would run with neither the opening nor the charter.

## Round 17 (context)

1. Adapted. The gap is closed by a preamble load (round 18 finding 3), not by moving plumb-build's sections into separate files read at each step. The samples show the difference: plumb-test, named in a step on main, loaded in 4 of 8 fix sessions, and the charter, which plumb-debug's preamble names, loaded in 8 of 8. A split depends on step-level reads, the pattern that failed. The cost, plumb-build's text in every fix, is paid where the standards apply and is pinned by round 16 finding 4.
2. Adapted. A charter Output bullet, Record: each run for a claim with its result, each choice, assumption and yes with what it showed, kept as made in `$(git rev-parse --git-common-dir)/plumb/<branch>`; the report is written from it and it is read back after a compaction. The Findings bullet moved to plumb-review's Output for room. plumb-auto's Task state is that record, extended. The proposed fallback outside a repository was cut for the charter's bound.
3. Accepted. A yes lapses if what it approves changes, or leaves the context, first.
4. Adapted. The compaction note reloads the charter last, so a host's re-attach budget drops it last. The `/compact` case is listed as owed.

## Round 18 (routing)

1. Accepted. `debug-flaky` and `debug-redtest` expect plumb-test; routing probes now run when a load preamble, the charter's loading paragraph or its Owners line changes, not only a description or hook (`_fast/affected.py`, evals README); a test fails on the old rule.
2. Accepted. Each case's loads close over the skills' preambles (89 cases now count plumb-test, against 2), with a test.
3. Accepted. plumb-debug's preamble loads plumb-build before the first edit to code; `debug-crash`, `debug-wrong` and `debug-redtest` no longer forbid it, and `debug-why` still does. CONTRIBUTING: a load sits where the work reaches it.
4. Accepted. plumb-review's description gives existing code that isn't a change to plumb-audit; probe `audit-review-file` added. Recorded as Breaking.
5. Accepted. The public API names each skill's claimed work, not its example trigger phrases (CONTRIBUTING, ADR 22 option 3, still proposed).
6. Accepted. The index sends a spike to plumb-plan and only updates outside review threads to plumb-jira; `ship-feedback` forbids jira and `pr-update` forbids ship.
7. Accepted. The duplicate-phrase lint is replaced by a coverage rule: each handoff a description declares needs a probe expecting its target and forbidding its source ("first" and "also" handoffs share a request and need none). It found three uncovered handoffs; probes added for those and the five the review named.
