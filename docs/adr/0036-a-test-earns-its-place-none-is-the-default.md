---
status: proposed
decision-makers: commvnist
date: 2026-12-09
---

# 36. A test earns its place; none is the default

## Context and problem statement

An operator using plumb 8.2.0 reports pull requests about twice the size they need to be, most of the growth in tests that protect against nothing real. Some tests can't fail in any realistic future. Some restate the implementation or pin behaviour nothing relies on, so a valid change breaks them while a real bug passes. Some repeat what the type checker, a linter, CI or an existing test already checks. Some are there to make the change look thorough.

Plumb's text pushed that way. The charter said "each bug fix and each new outcome a caller would notice gets a test". plumb-test's step 2 listed every stated property with its wrong version, and step 3 said to cover each class of input, each edge and each error. plumb-build's step 3.2 wrote a test for every change that adds or alters behaviour. plumb-review graded a new outcome no test guards as Blocking. Nothing told an agent that a run under Verified already proves the change works today. A committed test is a different thing, kept to catch a later change that breaks it.

Before samples on 8.2.0 (docs/reviews/2026-12-09-tests) show the scale on one request, an order-file validation with four refusals. Haiku 5.5 and Sonnet 5.5 added 10 to 21 test cases and 41 to 78 lines of tests per run.

## Decision drivers

- Every claim rests on evidence a skeptic can repeat (charter rule 12). That evidence is a run, and need not be a test kept in the suite.
- A test is code the project keeps paying for: it is read, run on every push, and edited with the code it pins (Khorikov, chapter 1: "Keep only tests of positive net value in the suite, and get rid of all others").
- Test as little as gives the confidence needed, and skip tests for mistakes that aren't made (Beck's 2008 Stack Overflow answer). Tests should be sensitive to behaviour and insensitive to structure (Beck, "Test Desiderata"). A test that is a transformation of the code under test "should be re-written or deleted" (Google Testing Blog, change-detector tests).
- No regression test is lost where a real bug calls for one.
- The charter sits at its 4,950-token cap.

## Considered options

1. Keep the rules and add a list of tests not to write.
2. Make no new test the default. A test is written only where four conditions all hold: the behaviour is relied on, a realistic later edit would break it, nothing in place would report that edit first, and the defect's harm outweighs the test's upkeep. A fixed bug meets the middle two by having happened, so it keeps its regression test. The cases kept are the fewest that each fail on a wrong version no other case catches.
3. A numeric budget, such as test lines at most a fixed share of the diff.

## Pros and cons of the options

### 1. A deny-list on top

- Good, because it is a small change.
- Bad, because the rules that ask for a test per outcome, per class and per edge still stand, and a list of examples teaches the examples, not the reason.

### 2. Default none, four conditions

- Good, because it states the reason a test exists, so it covers cases no list names. Zero new tests becomes a normal outcome, stated in one line under Decided with the condition that failed.
- Good, because a fix keeps its regression test unless the fix makes the defect impossible to write again, or an existing test already fails on the code before the fix.
- Good, because "otherwise unseen" can be checked by a run: the wrong version is run against the suite, and a test that already fails settles it.
- Bad, because a judgement replaces a count, so two agents can differ on "worth its cost". The review now grades a needless test as Should fix, and a missing one only where the four conditions hold, which bounds the disagreement both ways.

### 3. A numeric budget

- Good, because it is easy to check.
- Bad, because it is blind to risk: a payment rule may need more tests than its code has lines, and a rename none.

## Decision outcome

Option 2. It removes the cause in the rules and keeps the one test a real defect calls for. Option 1 leaves the cause in place, and option 3 measures size, not risk.

The charter's rule 15 states the default and the condition. plumb-test's step 1 holds the four conditions, the rule for fixes and the tests never to write; step 3 holds the fewest-cases rule. Steps 2, 3 and Proof apply only to the tests step 1 keeps. Rule and step titles stay as they were, since they are public API (ADR 22); what changes is the judgement under them. plumb-build, plumb-debug, plumb-auto, plumb-plan, plumb-refactor and plumb-review follow it. plumb-review grades a test that fails step 1 as Should fix, with removal as the fix, and a missing test as a finding only where step 1 would keep one.

### Consequences

- Good, because changes get smaller and their tests easier to trust: each kept test names the defect it catches.
- Good, because in the after samples (same folder, n=2 per scenario and model) Sonnet 5.5 added 19 test cases where main added 39, Haiku 5.5 36 where it added 49 (a measured change only on the bug fix), and every bug-fix run still added a test that fails on the code before the fix.
- Good, because evidence stays whole: each claim still rests on a run, and Verified keeps those runs.
- Bad, because a test that would have caught a defect nobody foresaw is no longer written by default. A defect found later gets its regression test then, as rule 15 says.
