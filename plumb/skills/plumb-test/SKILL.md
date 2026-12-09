---
name: plumb-test
description: |
  Use for "write tests", "add tests", "TDD", "is this a good test", "should I test this", and with any skill that writes or judges code: the standard for when a test should exist and what makes a good one. A test strategy across a change or system is plumb-plan's.
---

# Plumb: test

This skill decides whether a change needs a new test, usually not, and writes only the fewest that would fail on a defect someone would otherwise ship.

Load `plumb`, the charter, before the first step if it isn't loaded.

Read a file beside this one whole as soon as the work is known to need it:
- [failure.md](failure.md): code with a speed or capacity bound, a trust boundary, repeats, partial failure or concurrency, or a call to another service.
- [data.md](data.md): code whose output another component reads, a test built from live data, or a change that meets tests already in the suite.
- [approaches.md](approaches.md): code not testable as it stands, an interface people reach by keyboard or assistive technology, a claim about inputs no run covers ("everything else as before" is one), or test-first work.
- [pruning.md](pruning.md): merging, rewriting or deleting tests already in the suite, or auditing a suite.
- [review.md](../plumb-build/review.md): each diff of tests or code, before the report.

## Steps

1. **Decide whether a test should exist.** By default none does. A committed test is code the project keeps paying for: read, run on every push, and edited with the code it pins. It pays back only on the day a later change breaks something someone relies on and this test is what reports it. Showing that this change works is a different job: runs under Verified (the suite, a command by hand, a wrong version), which stay out of the suite. Write a test only where all four hold:
   - 1.1 **Relied on:** a caller, a user, stored data or a stated contract depends on the behaviour. Wording, order, layout and internals that nothing reads are not relied on.
   - 1.2 **Breakable:** a realistic later edit would break it; name that edit, the wrong version. A constant, a value passed through, a guarantee of the language or a framework, or a line that decides nothing has none.
   - 1.3 **Otherwise unseen:** nothing already in place would report that edit first: the type checker or compiler, a linter, a schema, a failure on every run or at start, or an existing test. Run the wrong version against the suite; a failing test there settles it.
   - 1.4 **Worth its cost:** the harm of that defect reaching people outweighs the test's lines, its run time and the valid changes it would make someone edit.
   - 1.5 A fixed defect meets 1.2 and 1.3 by having happened, so a fix gets one regression test, unless the fix makes the defect impossible to write again (a type, a constraint, the path removed) or an existing test already fails on the code before the fix.
   - 1.6 Never write a test that can't fail (on a constant, a mock's own return value, that a name, file or key exists), that restates the code (its formula recomputed, the calls it makes, its private structure), that pins what nothing relies on, that repeats what the types, a linter, a schema, a dependency or another test already checks, or that exists to raise coverage or look thorough.
   - 1.7 Name each test added with the defect it catches. Where none is added, say under Decided which of 1.1 to 1.4 failed, in one line: zero is a normal outcome. "Add tests" asks for the tests that pass this step, never for coverage.
   - 1.8 A coverage figure is never the goal, nor evidence that a test is good; an uncovered line is no reason for a test.

2. **Settle the behaviour before the code.** Write the expected outcome for each class of input the code treats differently. Include the classes the domain's rules make, and each property the request, docs or contract state (a rounding mode, which side of a limit is inclusive, a refusal). This settles what the code must do; step 1 decides which of these a test keeps.
   - 2.1 Take the domain's classes from the rule that governs it (a skipped local hour, a locale's plural forms, a currency's minor unit), not from an example.
   - 2.2 Settle each class those leave open (an empty list, a value at a limit) now. Existing code keeps its current outcome, error type included, unless the request changes it. In new code, record the choice under Decided or Assumed.
   - 2.3 Expected values come from what the behaviour should be (a spec, a doc, a case worked by hand), never from the code's output, except in a characterization test (data.md).
   - 2.4 Where the code and its stated behaviour disagree, say so. Change the statement only by a choice under Decided or a yes.

3. **Choose the cases:** the fewest, for each test step 1 keeps. A wrong version is the code with one realistic fault: a boundary off by one, a condition dropped, inverted or made too broad, another rounding mode. Pick inputs where the intended behaviour and its nearest wrong versions differ; replace a case they all pass.
   - 3.1 Draw candidates from the classes and their edges (none, one, the limit, one past it, the largest the code will meet) and the errors the contract names. Keep a case only where some realistic wrong version fails it and every other case, the existing suite's included, passes that version. A table's rows each earn their place the same way.
   - 3.2 Where a property holds for every input (a round trip, a parser that never crashes) and the project has a property-based or fuzz tool, state it with that tool. Explore apart from the gating suite, reporting budget and seed. The gating suite replays fixed seeds plus each failing input found, reduced to a named case.

4. **Choose the level and the collaborators.** Test through the public surface, at the lowest level that can show the fault.
   - 4.1 Use the real collaborator where it is fast and deterministic, else a fake its maker or the project supplies, else a stub of a unit the project owns.
   - 4.2 Assert on an interaction only where no state can show the outcome.
   - 4.3 Never mock a part the project doesn't own (a database engine, a remote protocol) at its own interface. Use the real thing, started and removed by the test, its maker's fake, or a stand-in that speaks its protocol. A stand-in a failure-path test uses must go slow, fail and become unreachable on demand.
   - 4.4 Check a fake the project writes against the real thing: run the fake's own tests against the real implementation too. Where the real side is another team's service, use a consumer contract that its provider verifies in its own pipeline.
   - 4.5 Write an end-to-end test only for a path users take whose fault no lower level can show.

5. **Write it so it controls its outcome.** A test is named for the behaviour and condition, so a failure reads as a sentence. Show in the test the data its outcome depends on.
   - 5.1 Cases that differ only by data share one table, each row reported as its own case.
   - 5.2 Inject or seed the clock and randomness, and print the seed on failure.
   - 5.3 Wait on a condition with a bound, never a fixed delay.
   - 5.4 Assert only what the contract fixes. Compare an unordered result as unordered, a number within the contract's tolerance, and an error by its type unless its wording is the contract.
   - 5.5 The test sets up and removes its own state. It passes alone, in any order and in parallel, and reaches nothing it didn't start.

6. **See it fail, then pass.** Prove the test against each property it is said to cover, as Proof below says.

7. **Run it where it will run.** Run the test with the project's own test command on the state that goes to review, and show it ran by its name or a risen count.
   - 7.1 A test whose outcome can depend on time, order or shared state also runs alone and shuffled, repeated by its id. Take the target flake rate from the suite's flake budget divided by its test count, else name the target chosen under Decided. Run N = 3/target times, capped at a run budget named under Decided (what fits the host's command time limit, say). Report the bound reached: zero failures in N runs put the rate below 3/N at 95% confidence. Put any gap between 3/N and the target under Unchecked. The same bound holds for any failure seen once in n runs, in a test, a deploy or a probe: it is never called gone, since 3n clean runs only bound its rate below 1 in n.
   - 7.2 Until a test has failed as step 6 says and passed here, it is unfinished. Make it fail or remove it; never list it under Unchecked.

## Proof

**Red before green is the default.** See the test fail on its own assertion for the reason the fault gives, then pass with the change.
1. For a fix, the wrong version is the code before the fix, run in a scratch copy.
2. For new behaviour, run the test against the final signature with a stub body, or against the code before the change. A red run on a stub shows only that the test calls the code, never which property it checks.
3. The failure must be the fault: an assertion showing expected and actual values, or the fault's own error raised by the call under test. An import error or a broken fixture shows only that the test calls the code.

**Make one wrong version by hand for each property a kept test is said to cover** that the red run can't tell apart from the right one:
4. the red run was on a stub, which lacks every property at once;
5. the code before the change already passes (a guard against a fix too broad, a refusal kept, behaviour pinned before a refactor);
6. the test is said to cover a property the red run didn't break (the inclusive side of a limit, an order);
7. the test guards a refusal at a trust boundary, or an invariant under concurrency.

Make each the smallest realistic edit that lacks only that property, never code deleted or bypassed, except a concurrency mechanism as failure.md says. A test is said to cover a property only where that property's wrong version failed it on that property's assertion, never by an incidental error. A fix whose code before the fix lacks only the one property it restores needs no other wrong version.

**Where the project has a mutation tool, run it on the changed lines only;** its killed mutants can stand for the hand-made versions. Kill each surviving mutant with a test, or name it under Decided as equivalent or not worth a test.

Make every wrong version in a scratch copy outside the checkout, because restoring an edit there can discard uncommitted work. Report each under Verified as a run on another state: the exact edit, the command, and the failing test with expected and actual values. If the test changes after its red run, see it fail again.

## Report

A reply whose main work is tests ends with these lines, in this order:

- **Done:** <the commit subject, or (uncommitted) as plumb-build's Beyond the diff says>; each test added, changed or removed, by name, with the fault it catches, or that none was added
- **Decided:** D1. <title>: <each test not written and which of step 1's conditions it failed; each outcome chosen where nothing set it, each expected value changed, each surviving mutant left, with the strongest alternative>
- **Assumed:** A1. <title>: <each reading of intended behaviour taken without asking, its support, and what changes if it is wrong>
- **Verified:** <each red run with its wrong version, then each green run, lettered V1, V2, …>
- **Reviewed:** <the independent review, else why none ran>
- **Unchecked:** <what the change touches that no test runs, and why it was left>
- **Should fix:** <next n>. <title>: <each Should fix finding of the reviewer's left unfixed, and why; a Blocking finding still standing goes under Waiting on> (or none, where a review ran)
- **Waiting on:** <next n>. <title>: <a question about intended behaviour that a wrong guess would ship> (or none)
- **Suggestions:** <next n>. <title>: <tests in the suite that fail step 1, to remove, and any a real defect beyond the request still needs, each with the fault it would catch>
