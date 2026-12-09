---
name: plumb-refactor
description: |
  Use for "refactor", "clean up", "simplify", "extract", "rename", "remove dead code", "reduce duplication": restructures code without changing behaviour, in small verified steps. A change to stored data or an outside contract is plumb-plan's.
---

# Plumb: refactor

This skill restructures the code the operator pointed at, keeping every behaviour its callers rely on, in small steps each seen green.

Load `plumb`, the charter, and `plumb-test` before this skill's first step if they aren't loaded.

Step 4 sends the change for review by plumb-build's [review.md](../plumb-build/review.md); read it whole before that step. Step 2 points to three files beside plumb-test; read each whole before the part of step 2 that names it.

## Steps

1. **Name the goal,** and check the code's history and users.
   - 1.1 Read the code's history for why it has its shape; a shape that looks wrong may hold a fix.
   - 1.2 Find every user: callers by the build tool's reverse-dependency query, then by search, including uses a compiler can't see (reflection, strings, configuration, templates).

2. **Pin the behaviour:** for each kind of behaviour the moved code has (What counts as behaviour, below), see a check fail on a wrong version of that kind (plumb-test, Proof).
   - 2.1 Where no check does, first add one that expects what the code does now, bugs included. Mark each pinned bug as plumb-test's [data.md](../plumb-test/data.md) says under "Tests ahead of a change". Here today's behaviour is the spec.
   - 2.2 Pin the work done by a bound on work, as "Bound on work" in plumb-test's [failure.md](../plumb-test/failure.md) says.
   - 2.3 Where the code can't be put under test as it stands, make a seam first, as plumb-test's [approaches.md](../plumb-test/approaches.md) says.
   - 2.4 Land the pins before the first move: as their own `test:` commit where the operator asked for commits (plumb-ship, step 2), else as step 3's first snapshot. Verified's run before the refactor is on that state. After the last move, remove each pin plumb-test's step 1 wouldn't keep, as its data.md says for tests ahead of a change.
   - 2.5 A change made wholly by a tool (below) needs no new pins where the existing suite passes before and after, and step 1's search found no use the tool can't see.

3. **Move in small steps,** each kept only once the checks are green after it.
   - 3.1 Take each step as one named refactoring, by the language's refactoring tool where it has one.
   - 3.2 After each step, run the pins and the tests of the code moved; run the project's CI checks once, on the final state.
   - 3.3 Keep each green state so you can return to it exactly: a commit of the changed paths, made as plumb-ship's step 2 says, where the operator asked for commits, else a snapshot that moves no branch, index or file, made by review.md's review-state.sh given every path changed since the base, not only the step's. Note the commit or patch it prints.
   - 3.4 Undo a step that turns a check red, by restoring the paths it touched from the last green state (`git restore --source=<hash> -- <paths>`, removing a file that state lacks). Where the script printed a patch, since git can't write there, that patch is the green state: save `git diff --binary HEAD -- <every changed path>` to a file, `git apply -R` it, remove each file HEAD lacks, then `git apply` the green patch. Never edit back or fix forward. Retake it in smaller steps.
   - 3.5 Re-point a test that reached into internals you moved at the same behaviour through the public surface. Don't delete it; where it pinned only those internals, offer its removal under Suggestions (plumb-test's pruning.md).

4. **Send the change to the plumb-reviewer agent** before reporting, whatever its size, as plumb-build's step 7 says.

## What counts as behaviour

Behaviour is what a caller, a stored record, a tool or an operator relies on, or the docs state:
1. results, errors and their types;
2. side effects, and their order where a caller can see it;
3. iteration order where the docs state it or step 1's search finds a user that depends on it;
4. what is logged or measured for something to read;
5. the work done, pinned as a bound on its growth, never as exact counts of queries, calls or allocations.

Where step 1's search can't rule out a user relying on something observable, pin it.

A name is behaviour wherever it leaves the process: stored or serialised, sent, logged for a parser, configured, looked up at run time, exported. Changing such a name is a contract change (charter rule 3), not a refactor.

A step that would change any behaviour is not a refactoring step. Undo it, and offer that change as its own diff, before or after the refactor, under the skill that owns it: plumb-debug for a bug, plumb-build otherwise.

Merge copies only where they hold one fact. Code that only looks alike can hold two, and merging it couples what will change apart.

## Tool-made changes

1. A change a tool makes (a formatter, a codemod, a rename by the language's tooling, a regeneration) is its command, at the version the project pins.
2. Land its output as a commit holding only that output, with the command in its message. The tool's configuration and any hand edit land as commits of their own.
3. It is reviewed by rerunning the command on that commit's parent and comparing the trees; identical shows the commit holds nothing else.
4. List a reformat of code others will blame in the project's blame-ignore file, where its host or git's `blame.ignoreRevsFile` setting reads one.
5. A rename too large to land at once keeps the old name as an alias of the new one until the last caller moves, then removes it.

## Report

Fill these lines of the charter's report, which ends the reply, as follows:

- **Done:** the structure before and after, one line each, after the commit subjects.
- **Verified:** each pin's red run on its wrong version, then the pins passing on the state before the first move and on the state after the last, each state by its commit or snapshot hash.
- **Unchecked:** each kind of behaviour the moved code has that no pin covers, and each use step 1's search could not see.
- **Suggestions:** each behaviour change found and left out, as its own diff.
