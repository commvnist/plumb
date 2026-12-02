---
name: plumb-test
description: Use for "write tests", "add tests", "TDD", "is this a good test", "should I test this", and whenever a test is written or judged in any phase: the standard for when a test should exist and what makes a good one. A test strategy across a change or system is plumb-plan's.
---

# Plumb: test

Load `plumb`, the charter, before this skill's first step if it isn't loaded: this skill applies it, cites its rules by number and ends in its Output, else the charter's report; load each plumb skill named below the same way, before the part of the work it governs.

A test should exist when someone relies on the behaviour, you can name a realistic break, and nothing else would catch it. "Add tests" asks for those, not coverage: say in one line what you left untested and why.

A good test asserts outcomes through the public surface, with real collaborators where fast and deterministic, and is named for the behaviour and condition, so a failure reads as a sentence. Expected values come from what the behaviour should be (a spec, a doc, a case worked by hand), never from the code's output (characterization tests aside); where code and stated behaviour disagree, say so. Each test shows the data its outcome depends on; cases that differ only by data share one table.

A fix for speed or capacity is guarded by a bound on the work done (queries, calls, allocations, growth with input size) that the slow code breaks, or by the project's benchmark where it tracks one, never by a wall-clock limit in a functional test.

Asked to work test-first, follow the cycle: a list of the behaviours to cover; then, one at a time, a test seen failing for the reason expected, the least code that makes it pass, and a refactor with every check green, the list updated as the work teaches; Verified shows each red run and its reason.

## Keep, merge, rewrite or delete

Merge near-duplicates; rewrite a test that guards the right behaviour badly; delete one that guards no behaviour anyone relies on; keep the rest.
