---
name: plumb-auto
description: Use when the operator says to go on without them or won't be there to answer: "do it all", "work autonomously", "don't stop to ask", "one-shot this", "take it from here", "I'll be away": carries a task to a finished, verified result without stopping, and leaves a record every choice can be checked against. Load it with the skill for the work itself.
---

# Plumb: auto

Load `plumb`, the charter, before this skill's first step if it isn't loaded: this skill applies it, cites its rules by number and ends in its Output, else the charter's report; load each plumb skill named below the same way, before the part of the work it governs.

The operator's request to go on without them is their yes to every step of the task that stays on the run's own branch (its edits, its checks, each diff committed by plumb-ship), with charter rule 4's stops folded into one final report. It is a yes to nothing else charter rule 2 names unless the request names that step itself, and every other rule holds.

The run works in a worktree of its own (`git worktree add`), on a new branch from the one it will merge into, so the operator's checkout, uncommitted work and untracked files are never touched. Nothing outside that worktree changes (the machine's configuration, global installs, shared caches, other repositories, services) unless the request names it, and what the run starts, it stops.

## Steps

1. **Read until nothing surprises you:** the code, tests, callers, versions in use; the plumb-scout agent in a large or unfamiliar codebase.
2. **Plan the diffs** by plumb-plan, loaded, and send the plan, with the operator's words, to the plumb-reviewer agent before building; build once its verdict allows, by step 6's protocol.
3. **Pin done:** before building, write checks by plumb-test from the plan's key examples, each traced to the words of the request it comes from, and see each fail as charter rule 16 says, against a stub where the code doesn't exist yet (for behaviour the request keeps, with it briefly broken). Commit the pinned checks before the code that makes them pass, under the project's mechanism for an expected failure where it has one (a strict expected-failure marker), so every commit stays green and the branch shows each check as pinned; the commit that makes one pass removes only its marker. Where there is no such mechanism, quote each check's red run in the body of the commit that makes it pass. A pinned check changed after it was pinned (what it asserts, its inputs, where it runs) goes under Decided with why.
4. **Decide instead of asking** where a wrong guess is cheap to undo: take the reading the code and request best support and, where two are close, the one cheaper to undo. Record it with its support (the request's words, the file:line) and what the other reading would have built, in the body of the first commit it shapes. A reading whose wrong guess would be expensive to undo, or would change what the request delivers, is a question for the operator. Stop only where a rule asks for a person's word, which no reading of the run's own can stand in for: such a question, a yes under charter rule 2, a breaking change rule 3 names, a new dependency (rule 5), agreement from an owner outside the operator or the acceptance of a risk by name (plumb-plan), or a premise of the request the code shows false (rule 14). Finish what doesn't depend on it first, then put each under Waiting on with the line or evidence that raised it.
5. **Build each diff** by the matching plumb skill, loaded, and running the checks after every step.
6. **Get an independent review:** send the branch's commits, base to head, to the plumb-reviewer agent as its description says, since an author can't see past their own assumptions. Fix each Blocking finding or answer it with evidence (a run, a line), then send the change back with those answers; a finding stands until the reviewer withdraws it on seeing the fix or evidence; a question the reviewer puts to the author is answered by the run as an assumption, sent back with the rest and listed under Assumed; report only after its verdict. Review again until none stands; one still standing after a second round goes under Waiting on, the run reported as stopped short. With `plumb agents: off`, re-read the request, then the diff, as a stranger's, and say under Reviewed that no independent review ran.
7. **Record what was learned:** make what charter rule 20 would offer the branch's last commit, on its own, which Reviewed names as unreviewed.

**Run state.** Keep the run's state where a fresh session finds it without this conversation, updated as each step ends: the operator's words as given, the plan as reviewed, each step's state (pinned, built, committed as <hash>, reviewed) and each assumption. What landed is in the commit bodies; the rest goes in one file outside the diff, inside git's own directory for the worktree (`git rev-parse --git-path plumb-auto`), naming no secret's value. A run that begins on a branch with such state, or after a compaction, reads it and the branch's commits, runs the checks again and goes on from the first step not shown done, never from memory.

**Stopping short.** A step whose check still fails after an approach traced to its cause (charter rule 14) has disproved the plan: revise the plan once by plumb-plan and send it to review as in step 2. A step that then still fails, or a run that reaches a limit the operator set (time, spend, diffs), stops short. The run's branch then holds only commits whose checks pass; the unfinished step's work is kept as commits on a second branch the report names, never discarded and never mixed in. The report opens with where the run stopped, each approach tried and what it showed, and what would unblock it.

## Output

The charter's report, with every commit under Done, after the branch, its base commit and the worktree's path (so `git log <base>..<branch>` is the whole run), every diff's choices under Decided, and under Risk and way back anything changed outside the branch, or that nothing was; plus, in their places in the charter's order:

- **Assumed:** <each reading taken without asking, costliest to be wrong first: the reading, its support, and what changes if it is wrong>
- **Reviewed:** <verdict, reviewer model, what was fixed, each dispute and the reviewer's answer>; it stays in the reply and isn't carried into a pull request
