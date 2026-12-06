---
name: plumb-test
description: Use for "write tests", "add tests", "TDD", "is this a good test", "should I test this", and with any skill that writes or judges code: the standard for when a test should exist and what makes a good one. A test strategy across a change or system is plumb-plan's.
---

# Plumb: test

This skill produces tests that each catch a realistic fault, and the runs that show they do.

Load `plumb`, the charter, before the first step if it isn't loaded.

Read a file beside this one whole as soon as the work is known to need it:
- [failure.md](failure.md): code with a speed or capacity bound, a trust boundary, repeats, partial failure or concurrency, or a call to another service.
- [data.md](data.md): code whose output another component reads, a test built from live data, or a change that meets tests already in the suite.
- [approaches.md](approaches.md): code not testable as it stands, an interface people reach by keyboard or assistive technology, a claim about inputs no run covers, or test-first work.

## Steps

1. **Decide whether a test should exist.** Write one where someone relies on the behaviour, a realistic fault in it can be named, and nothing else would catch that fault. "Add tests" asks for those tests, not for coverage, so say in one line what you left untested and why.
   - Where the project has a coverage tool, run it on the changed lines. Test each changed branch no test executes, or list it under Unchecked.
   - A coverage figure is never the goal, nor evidence that a test is good.

2. **Settle the behaviour before the code.** Write the expected outcome for each class of input the code treats differently. Include the classes the domain's rules make, and each property the request, docs or contract state (a rounding mode, which side of a limit is inclusive, a refusal), each listed with the wrong version that lacks only it.
   - Take the domain's classes from the rule that governs it (a skipped local hour, a locale's plural forms, a currency's minor unit), not from an example.
   - Settle each class those leave open (an empty list, a value at a limit) now. Existing code keeps its current outcome, error type included, unless the request changes it. In new code, record the choice under Decided or Assumed.
   - Expected values come from what the behaviour should be (a spec, a doc, a case worked by hand), never from the code's output.
   - Where the code and its stated behaviour disagree, say so. Change the statement only by a choice under Decided or a yes.

3. **Choose the cases.** A wrong version is the code with one realistic fault: a boundary off by one, a condition dropped, inverted or made too broad, another rounding mode. Pick inputs where the intended behaviour and its nearest wrong versions differ; replace a case they all pass.
   - Cover each class and the edges between them: none, one, the limit, one past it, the largest the code will meet. Cover each error the contract names.
   - Where a property holds for every input (a round trip, a parser that never crashes) and the project has a property-based or fuzz tool, state it with that tool. Explore apart from the gating suite, reporting budget and seed. The gating suite replays fixed seeds plus each failing input found, reduced to a named case.

4. **Choose the level and the collaborators.** Test through the public surface, at the lowest level that can show the fault.
   - Use the real collaborator where it is fast and deterministic, else a fake its maker or the project supplies, else a stub of a unit the project owns.
   - Assert on an interaction only where no state can show the outcome.
   - Never mock a part the project doesn't own (a database engine, a remote protocol) at its own interface. Use the real thing, started and removed by the test, its maker's fake, or a stand-in that speaks its protocol. Each must be able to go slow, fail and become unreachable.
   - Write an end-to-end test only for a path users take whose fault no lower level can show.

5. **Write it so it controls its outcome.** A test is named for the behaviour and condition, so a failure reads as a sentence. Show in the test the data its outcome depends on.
   - Cases that differ only by data share one table, each row reported as its own case.
   - Inject or seed the clock and randomness, and print the seed on failure.
   - Wait on a condition with a bound, never a fixed delay.
   - The test sets up and removes its own state. It passes alone, in any order and in parallel, and reaches nothing it didn't start.

6. **See it fail, then pass.** Scale the proof charter rule 15 asks for to what the test is said to cover, as Proof below says.

7. **Run it where it will run.** Run the test with the project's own test command on the state that goes to review, and show it ran by its name or a risen count.
   - A test whose outcome can depend on time, order or shared state also runs alone and shuffled, repeated by its id. Zero failures in N runs bounds the rate below 3/N, so 100 runs bound it below 3%.
   - Until a test has failed as step 6 says and passed here, it is unfinished. Make it fail or remove it; never list it under Unchecked.

## Proof

**Red before green is the default.** See the test fail on its own assertion for the reason the fault gives, then pass with the change.
- For a fix, the wrong version is the code before the fix, run in a scratch copy.
- For new behaviour, run the test against the final signature with a stub body, or against the code before the change.
- The failure must be the fault: an assertion showing expected and actual values, or the fault's own error raised by the call under test. An import error or a broken fixture shows only that the test calls the code.

**Make one wrong version by hand as well** where the red run can't show what the test is said to cover:
- the code before the change already passes (a guard against a fix too broad, a refusal kept, behaviour pinned before a refactor);
- the test is said to cover a property the red run didn't break (the inclusive side of a limit, an order);
- the test guards a refusal at a trust boundary, or an invariant under concurrency.

Make it the smallest realistic edit that lacks only that property, never code deleted or bypassed. A test is said to cover a property only where that property's wrong version failed it.

**Where the project has a mutation tool, run it on the changed lines only.** Kill each surviving mutant with a test, or name it under Decided as equivalent or not worth a test.

Make every wrong version in a scratch copy outside the checkout, because restoring an edit there can discard uncommitted work. Report each under Verified as a run on another state: the exact edit, the command, and the failing test with expected and actual values. If the test changes after its red run, see it fail again.

## Keep, merge, rewrite or delete

Merge near-duplicates. Rewrite a test that guards the right behaviour badly. Delete one that guards nothing anyone relies on. Keep the rest. Show a merge or delete safe by seeing another test fail on the removed test's wrong version; otherwise keep the case only it holds. In an audit, propose each with that run, or mark it unshown.

## Output

A reply whose main work is tests ends with these lines, in this order:

- **Done:** <the commit subject, or uncommitted>; each test added or changed, by name, with the fault it catches
- **Decided:** D1. <title>: <each outcome chosen where nothing set it, each expected value changed, each surviving mutant left, with the strongest alternative>
- **Assumed:** A1. <title>: <each reading of intended behaviour taken without asking, its support, and what changes if it is wrong>
- **Verified:** <each red run with its wrong version, then each green run, lettered V1, V2, …>
- **Reviewed:** <the independent review, else why none ran>
- **Unchecked:** <what the change touches that no test runs, and why it was left>
- **Waiting on:** <n>. <title>: <a question about intended behaviour that a wrong guess would ship> (or none)
- **Suggestions:** <n>. <title>: <tests worth adding beyond the request, each with the fault it would catch>
