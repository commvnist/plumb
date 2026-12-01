---
name: plumb-refactor
description: Use for "refactor", "clean up", "simplify", "extract", "rename", "remove dead code", "reduce duplication": restructures code without changing behaviour, in small verified steps. A change to stored data or an outside contract is plumb-plan's.
---

# Plumb: refactor

Load `plumb`, the charter, before this skill's first step if it isn't loaded: this skill applies it, cites its rules by number and ends in its Output, else the charter's report; load each plumb skill named below the same way, before the part of the work it governs.

A refactor changes structure, never behaviour, and only what was pointed at.

## Steps

1. **Name the goal,** and check the code's history and users.
2. **Pin the behaviour:** see the tests that cover it go red with the code briefly broken; where none do, first add tests, by plumb-test, expecting what it does now, bugs included (here today's behaviour is the spec).
3. **Move in small steps,** checks green after each.
4. **Report,** Verified showing the same checks pass before and after.

A test that reached into internals you moved is re-pointed at the same behaviour through the public surface, not deleted.
