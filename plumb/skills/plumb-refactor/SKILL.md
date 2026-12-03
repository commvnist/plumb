---
name: plumb-refactor
description: Use for "refactor", "clean up", "simplify", "extract", "rename", "remove dead code", "reduce duplication": restructures code without changing behaviour, in small verified steps. A change to stored data or an outside contract is plumb-plan's.
---

# Plumb: refactor

Load `plumb`, the charter, and `plumb-test` before this skill's first step if they aren't loaded: this skill applies it, cites its rules by number and ends in its Output, else the charter's report.

A refactor changes structure, never behaviour, and only what was pointed at. Copies are merged only where they hold one fact: code that only looks alike can hold two (charter rule 9). Behaviour is whatever a caller, a stored record, a tool or an operator can observe: results, errors and their types, side effects and their order, iteration order, what is logged or measured for something to read, and the work done (queries, calls, allocations). A name is behaviour wherever it leaves the process (stored or serialized, sent, logged for a parser, configured, looked up at run time, exported); changing one is a change to a contract (charter rule 3), not a refactor. A step that changes any of them leaves the refactor, as its own diff or under Decided.

## Steps

1. **Name the goal,** and check the code's history and users.
2. **Pin the behaviour:** for each kind of behaviour above that the code being moved has, see a check go red under a wrong version of that kind (plumb-test); where none does, first add one, to plumb-test, expecting what the code does now, bugs included and marked as plumb-test says (here today's behaviour is the spec); the work done is pinned by plumb-test's bound on work.
3. **Move in small steps,** each kept only once the checks are green after it; a step that turns one red is undone and taken in smaller steps, never fixed forward.
4. **Send the change to the plumb-reviewer agent** before reporting, whatever its size, by plumb-build's step 7; then **report** as Output below says.

A test that reached into internals you moved is re-pointed at the same behaviour through the public surface, not deleted.

## Output

Verified shows the same checks pass before and after.
