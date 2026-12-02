# Round 7 triage (testing and QA)

12 findings, all accepted.

1. Accepted: level and doubles in plumb-test (real, fake, stub; never mock what the project doesn't own; fakes that can fail).
2. Accepted: determinism and collection by the project's own command, more than once, shuffled where possible.
3. Accepted: snapshots/golden files are expected values; plumb-build's Generated files points to plumb-test for them (fixes round 6's loophole).
4. Accepted: trust boundaries tested on refusals.
5. Accepted: contracts tested at their serialized form.
6. Accepted: changed-line coverage backs Unchecked where a tool exists.
7. Accepted: merges/deletes shown safe by breaks still failing elsewhere.
8. Accepted: test data rule moved to plumb-test as its home; plumb-plan points to it.
9. Accepted: audit reads skipped, quarantined, flaky, slow; Tests line extended.
10. Accepted: cases from input classes and edges; property-based where the tool exists.
11. Accepted: accessibility regression guard in plumb-build's Qualities.
12. Accepted: plumb-ship reports exit criteria before shipping.

No charter change. Checks: all static checks and scripts/test_*.py pass.
