---
name: plumb-test
description: Use for "write tests", "add tests", "TDD", "is this a good test", "should I test this", and whenever a test is written or judged in any phase: the standard for when a test should exist and what makes a good one. A test strategy across a change or system is plumb-plan's.
---

# Plumb: test

Load `plumb`, the charter, before this skill's first step if it isn't loaded: this skill applies it, cites its rules by number and ends in its Output, else the charter's report; load each plumb skill named below the same way, before the part of the work it governs.

A test should exist when someone relies on the behaviour, you can name a realistic break, and nothing else would catch it. "Add tests" asks for those, not coverage: say in one line what you left untested and why. Where the project has a coverage tool, run it on the changed lines: each changed branch no test executes is tested or named under Unchecked, the run cited. A coverage figure is never itself the goal or the evidence of a good test.

Cases come from the classes of input the code treats differently and the edges between them (none, one, the limit and one past it, the largest the code will meet) and from each error its contract names. Where a property holds for every input (a round trip, an order, an invariant), a property-based test states it if the project has the tool.

A good test asserts outcomes through the public surface, at the lowest level that can show its break, and is named for the behaviour and condition, so a failure reads as a sentence. Expected values come from what the behaviour should be (a spec, a doc, a case worked by hand), never from the code's output (characterization tests aside); where code and stated behaviour disagree, say so. Each test shows the data its outcome depends on; cases that differ only by data share one table.

A collaborator is the real one where it is fast and deterministic, else a fake the project or its maker supplies, then a stub; a test asserts on an interaction only where no state can show the outcome. A part the project doesn't own (a database engine, a remote service's protocol, a file system) is never mocked at its own interface: where the code meets it, the test runs against the real thing (a container, the project's test instance) or a fake its maker supplies, one that can be made slow, failing and unreachable to show the outcomes plumb-build's Calls out requires. A test end to end covers only a path users take whose break no lower level can show.

A test controls everything its outcome depends on: the clock and randomness are injected or seeded, the seed printed on failure; it waits on a condition, never a fixed delay; it sets up and removes its own state, so it passes alone, in any order and in parallel, and reaches nothing it didn't start (no network beyond it, no shared or live environment). A new test is reported only once the project's own test command has run it, shown by its name or a risen count in that command's output, more than once (for a test that was flaky, as plumb-debug counts) and in shuffled order where the runner can shuffle.

A snapshot or golden file is an expected value like any other: regenerated only for a change this diff intends, never to turn a red run green, each changed part read and named in the report as intended; a changed part the diff didn't intend is a failure (charter rule 12).

Code at a trust boundary is tested with what it must refuse as well as what it allows: a caller not entitled (no credential, a lower role, another owner's or tenant's identifier), input malformed or past its limits and, where data reaches an interpreter, a value that would run as code there, each asserted on the refusal the receiver sees and on nothing having changed. A contract another component reads (a response, a message, a stored record, a file, a command's output) is tested at the form that component reads, its serialized bytes or their schema, against the consumers' recorded expectations where the project keeps them, so a change to it fails on the writer's side before any reader meets it.

Test data is made for the test. A case found in live data (a reproduction, a customer's failing record) keeps only the shape that triggers the failure, every value that names a person or a secret replaced (charter rule 21), and the test still fails on the break with the replaced values.

A fix for speed or capacity is guarded by a bound on the work done (queries, calls, allocations, growth with input size) that the slow code breaks, or by the project's benchmark where it tracks one, never by a wall-clock limit in a functional test.

Asked to work test-first, follow the cycle: a list of the behaviours to cover; then, one at a time, a test seen failing for the reason expected, the least code that makes it pass, and a refactor with every check green, the list updated as the work teaches; Verified shows each red run and its reason.

## Keep, merge, rewrite or delete

Merge near-duplicates; rewrite a test that guards the right behaviour badly; delete one that guards no behaviour anyone relies on; keep the rest. A merge or delete is shown safe by the breaks the removed test catches (made by hand or by the project's mutation tool) still failing another test, else the case only it holds is kept; in an audit, each is proposed with that run or marked unshown.
