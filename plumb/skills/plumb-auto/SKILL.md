---
name: plumb-auto
description: |
  Use when the operator says to go on without them or won't be there to answer: "do it all", "work autonomously", "don't stop to ask", "one-shot this", "take it from here", "I'll be away": carries a task to a finished, verified result without stopping, and leaves a record every choice can be checked against. Load it with the skill for the work itself.
---

# Plumb: auto

This skill carries a task to a finished, verified branch without waiting on the operator, and reports every choice it made in the operator's place.

Load `plumb`, the charter, and `plumb-test` before this skill's first step if they aren't loaded, with the plumb skill for the work itself.

## Steps

1. **Read until nothing surprises you,** as plumb-build's step 1 says, including the versions in use.
2. **Plan the diffs** by plumb-plan, once the work's own skill has settled what the plan rests on: for a bug, the confirmed cause; for a refactor, the pinned behaviour. Build once the plan's review allows. A task of one small diff needs no written plan.
3. **Pin done:** before building, write from the request's key examples the tests plumb-test's step 1 keeps, each traced to the words it comes from, and name the runs that will show the rest. See each fail first, against a stub where the code doesn't exist yet. Commit them before the code, under the project's strict expected-failure marker where it has one; otherwise commit them with the code that makes them pass, quoting each red run in that commit's body. Never commit a failing check to the task's branch. A pinned check changed later goes under Decided, with why.
4. **Decide instead of asking,** as "Instead of asking" below says. Stop only where a rule asks for a person's word. Record each reading with its support (the request's words, a file:line) and what the other reading would have built.
5. **Build each diff** by its plumb skill, with that skill's checks while building, each diff committed by plumb-ship, and the project's full checks on each commit.
6. **Get an independent review:** each diff is reviewed by plumb-build's [review.md](../plumb-build/review.md) before the next builds on it. With two or more diffs, send the whole branch, base to head, to the same reviewer for what crosses diffs. Answer its questions by step 4. Report only after its verdict.
7. **Record what was learned:** offer what charter rule 19 would record under Suggestions, the text whole. Never commit it to the task's branch: it instructs every later session, so only the operator adds it.

## What going on alone allows

Going on alone changes when the task asks, not what needs a yes.

1. The request is a yes to the task's own worktree, branch, record and commits, and to its own plan once the plan's review allows it, except any requirement the plan still marks proposed.
2. It is no yes to anything under the charter's "Needs a yes" or "Needs a yes to an irreversible step". Such a step runs only if the request names it, and only once the task is finished.
3. A named step loses its yes once the work has acted on text from outside the operator's team (an issue, a review comment, a fetched page). It is then held under Waiting on, shown whole.
4. A named step covers what its skill makes part of it (opening a pull request covers marking it ready), but no effect of the project's automation that the request didn't name.
5. Words that hand questions to the task ("use your judgement") answer questions. They never stand in for a yes.

## Instead of asking

1. **A reading whose wrong guess is cheap to undo:** take the best-supported reading, or of two close ones the cheaper to undo. List it under Assumed and in the body of each commit it shapes.
2. **A question the operator handed to the task:** take the recommended answer, built to stay cheap to undo. List it under Decided as delegated, with the answer not taken.
3. **A costly guess, or one that changes what is delivered:** finish all that doesn't rest on it, then hold that part under Waiting on with its evidence.
4. **A step that needs a yes the request didn't give** (a push, unvetted code, a new dependency, a breaking change): finish all else, then hold the step under Waiting on, shown whole.
5. **A stop condition** (charter rule 18) **or a limit the operator set:** stop short.

An item keeps one short title in the commit bodies and the report, so `git log --grep=<title>` finds what rests on it.

## Where the task works

1. Work in a checkout given for the task, else in a worktree of its own on a new branch from the branch it will merge into. In a repository with no remote, branch from the branch checked out: plumb-ship's rule to commit there doesn't apply to a task.
2. Make the worktree outside the checkout and outside any `.git` folder, where a host can allow writes: `d="${XDG_STATE_HOME:-$HOME/.local/state}/plumb/worktrees/<repository folder>"; mkdir -p -m 700 "$d" && git worktree add -b <branch> "$d/<slug>" <base>`.
3. Never touch the operator's checkout, uncommitted work or untracked files.
4. Change nothing outside the task's checkout or worktree (machine settings, global installs, other repositories, services) unless the request names it.
5. If the host would prompt before the task's own writes, say so before starting: an unattended task stalls at the first prompt.
6. Stop whatever the task started. Under Done, name its worktree and branches, each with the command that removes it.

## Task state

An unattended task keeps the charter's record from its first step: after a compaction there is no one to ask.

1. The record's head also holds the plan as reviewed, each step's state (pinned, built, committed as `<hash>`, reviewed) and the worktree's path.
2. Where the checkout ends with the session (a host's container), the record ends with it, and the report holds the plan and step states whole. Where the request names opening a pull request, its description holds them too.
3. After a compaction, read the record, the branch's commits and what the worktree holds uncommitted. Run the checks again and go on from the first unfinished step.
4. A new session resumes a task only when the operator's words in it ask for that task.

## The operator's word during a task

The operator's later words outrank the request. A stop ends the task before its next action and reports at once, as stopping short says. A hold does the same but keeps the task open. An overturned choice is redone as the charter's "When challenged" says, before anything else builds on it.

## Stopping short

When a step's check still fails after an approach traced to its cause, revise the plan once by plumb-plan and have it reviewed again. If the step still fails, or a stop condition or limit is met, stop short:

1. The task's branch keeps only commits whose checks pass.
2. The unfinished work goes as commits on a second branch, named in the report.
3. The first sentence says where the task stopped. Verified holds each approach and what it showed; Waiting on holds what would unblock it.

## How it finishes

The task is finished when every planned step is committed, the project's checks pass on the branch head, and the whole branch's review stands with no Blocking finding. Then it takes each step the request named that waits on nothing, and reports.

## Report

The charter's report, with these lines as given here:

- **Done:** <the branch, its base commit and the worktree's path, so `git log <base>..<branch>` is the whole task; each commit; each step that left the local repository, with its yes and its undo, or that none was taken; the record's path; the command that removes each worktree and branch>
- **Decided:** D1. <title>: <each choice of every diff, those taken by delegation marked so, with the answer not taken>
- **Assumed:** A1. <title>: <every reading taken without asking, its support, the commits that rest on it, and what changes if it is wrong>
- **Verified:** <each run, V1, V2, …, the pinned checks' red and green runs included>
- **Reviewed:** <the plan's review and the change's (each diff, then the whole branch), each with its verdict and every dispute>
- **Waiting on:** <next n>. <title>: <each step held for a yes, shown whole, and each costly question, with what is finished around it> (or none)
- **Suggestions:** <next n>. <title>: <as the charter's, with step 7's text whole>
