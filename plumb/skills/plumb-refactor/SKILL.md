---
name: plumb-refactor
description: Use for "refactor", "clean up", "simplify", "extract", "rename", "remove dead code", "reduce duplication": restructures code without changing behaviour, in small verified steps. A change to stored data or an outside contract is plumb-plan's.
---

# Plumb: refactor

Load `plumb`, the charter, and `plumb-test` before this skill's first step if they aren't loaded: this skill applies it, cites its rules by number and ends in its Output, else the charter's report.

A refactor changes structure, never behaviour, and only what was pointed at. Copies are merged only where they hold one fact: code that only looks alike can hold two (charter rule 9). Behaviour is whatever a caller, a stored record, a tool or an operator can observe: results, errors and their types, side effects and their order, iteration order, what is logged or measured for something to read, and the work done (queries, calls, allocations). A name is behaviour wherever it leaves the process (stored or serialized, sent, logged for a parser, configured, looked up at run time, exported); changing one is a change to a contract (charter rule 3), not a refactor. A step that would change any of them is not a refactoring step: it is undone, and that change is offered as its own diff, before or after the refactor, under the skill that owns it (plumb-debug for a bug, plumb-build otherwise).

## Steps

1. **Name the goal,** and check the code's history and users.
2. **Pin the behaviour:** for each kind of behaviour above that the code being moved has, see a check go red under a wrong version of that kind (plumb-test); where none does, first add one, to plumb-test, expecting what the code does now, bugs included and marked as plumb-test says (here today's behaviour is the spec); the work done is pinned by plumb-test's bound on work. The pins land before the first move, as their own `test:` commit where the work is committed, else as step 3's first snapshot; Verified's before run is on that state.
3. **Move in small steps,** each kept only once the checks are green after it; a step that turns one red is undone and taken in smaller steps, never fixed forward. Each green state is kept so it can be returned to exactly: a commit where the operator asked for commits, else a snapshot that moves no branch, index or file (a commit written through a temporary index, as plumb-build's step 7 writes the review commit), its hash in the Record. A red step is undone by restoring the paths it touched from the last green state (`git restore --source=<hash> -- <paths>`, a file that state lacks removed), never by editing back.
4. **Send the change to the plumb-reviewer agent** before reporting, whatever its size, by plumb-build's step 7; then **report** as Output below says.

A change a tool makes (a formatter, a codemod, a rename by the language's tooling, a regeneration) is its command at the version the project pins. Its output lands as a commit holding only that output, its message giving the command, apart from the configuration that sets the tool up and from any hand edit, each its own commit. It is reviewed, whatever its size, by rerunning the command on that commit's parent and comparing the trees, identical showing it holds nothing else. A reformat of code others will blame is listed in the project's blame-ignore file where git reads one. One too large to land at once keeps the old name as an alias of the new until the last caller moves, then removes it.

A test that reached into internals you moved is re-pointed at the same behaviour through the public surface, not deleted.

## Output

Verified shows the pinned checks passing on the state before the first move and on the state after the last, each by its commit or snapshot hash.
