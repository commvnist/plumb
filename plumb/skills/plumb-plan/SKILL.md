---
name: plumb-plan
description: |
  Use for "plan this", "design", "design doc", "RFC", "spec", "requirements", "acceptance criteria", "architecture", "which X should we use", "build or buy", "ADR", "decision record", "write up the decision", "threat model", "spike", "deprecate", "breaking change", "version the API", "test strategy", "test plan", "how should we build", "break this down", "break it into tickets", or work too big for one diff: decides what to build and how before any code is written (requirements, a design, a choice between options) and plans it as small, independently mergeable diffs.
---

# Plumb: plan

This skill produces a plan: a document that states the problem, the requirements, the choice made and why, the design and its risks, and the diffs that deliver it.

Load `plumb`, the charter, before the first step if it isn't loaded.

Read a file beside this one whole as soon as the work is known to need it:
- [records.md](records.md): a decision record written, accepted, rejected or superseded.
- [staging.md](staging.md): a change charter rule 3 names, or the removal of something callers outside the repository use.
- [spikes.md](spikes.md): a spike, an experiment or an estimate.
- [tracker.md](tracker.md): a plan put into a tracker as items.

## Steps

1. **State the goal as outcomes.** First map the ground: read the code, its callers, its history, and the issues and decision records it touches.
   - 1.1 State the problem, whom it hurts, and the signal that will show it smaller once shipped, with its reading now or "unknown".
   - 1.2 Write the outcomes as requirements R1, R2, …, each one testable statement citing its source (the request's words, an issue's line, the project's rule, or the engineering reason itself with its published source), else marked proposed. No step delivers a proposed requirement before the operator's yes.
   - 1.3 Give each requirement key examples as acceptance criteria: a starting state, an action, an observable result. Include the edge most likely to be got wrong.
   - 1.4 Give each quality the work could miss a measurable target (speed and capacity at expected load, availability, cost, security, accessibility, retention). Take the project's target, else propose one, else name it unknown.
   - 1.5 List the non-goals. Where sources disagree, cite each, say which the plan follows, and keep it proposed until the other's owner agrees.
2. **Decide only what is expensive to reverse, in the open.** A choice is expensive when stored data, callers or other people's work will come to depend on it. A cheaper choice is one line under Decided.
   - 2.1 Name the drivers: the requirements and qualities the choice must serve.
   - 2.2 List every option that could meet them, doing nothing, the project's own and the platform's included (charter rule 4). Judge each against each driver with evidence, its cost to build and keep included.
   - 2.3 Choose what the evidence favours and write its decision record. Where someone else decides, state each option as its proponent would, confirmed by them, and label the plan's view a recommendation.
   - 2.4 An option that replaces working code keeps, as requirements, each behaviour its tests, fixed bugs and closed issues show. Weigh it against replacing that code part by part behind the same contract.
   - 2.5 Weigh an option someone else runs also on the data it receives and who must approve that, its committed availability, its cost at expected load and the cost of leaving.
3. **Ask what can go wrong** of the chosen design, as deep as what it adds.
   - 3.1 For each part it adds, name how it fails without an attacker (a dependency slow or down, overload, a restart mid-work, a half-landed write) and what users get then. Compute availability from what each dependency commits to.
   - 3.2 Where it adds or widens a trust boundary, a privilege, personal data or a model reading outside text, model the threats. At each crossing, walk STRIDE: spoofing, tampering, repudiation, information disclosure, denial of service, elevation of privilege.
   - 3.3 For each kind of personal data, name the purpose that needs it, within what its subjects were told or agreed to; collect none that no purpose needs. Name who can read it, how long it is kept, and how erasure and correction reach every copy (replicas, caches, exports, backups).
   - 3.4 Each answer becomes a step with its check, or a risk the operator accepts by name. A review the project's rules or the law require names its owner under Waiting on.
   - 3.5 Where none of the above changes, say so in one line, naming what was checked.
4. **Sequence the diffs.**
   - 4.1 Order the diffs, the first the thinnest slice from input to output for one narrow case. It carries the riskiest unknown and the scaffolding it needs, never a setup step before it.
   - 4.2 Each diff merges alone and leaves the default branch releasable: unfinished work is unreachable or behind a flag whose default hides it. Removing the flag is a later step with its tracked issue.
   - 4.3 Then land what users need most first, and mark the step after which the work could stop and still be worth shipping.
   - 4.4 Plan a change charter rule 3 names in stages, by [staging.md](staging.md).
   - 4.5 Every requirement is delivered by a step and proven by a check, else it is an open question.
5. **Have it reviewed** before it is put to the operator. Send the plan, its decision records included, to the plumb-reviewer agent as plumb-build's [review.md](../plumb-build/review.md) says, the plan's file in place of a commit.
6. **Get the yes, then keep the plan current.** A plan changes no code before the operator's yes. Under plumb-auto, the request is that yes once the plan's review allows it. It covers no requirement still marked proposed: no step delivers one, and each waits under Waiting on.
   - 6.1 Its status is draft until put to the operator, in review in the commit the yes names, then approved in the commit after the yes, each change dated. An approved plan of several pull requests marks each landed step where it is kept, by merge commit.
   - 6.2 A step reads its line where the plan is kept, never from a pull request description. A plan kept only in a reply offers, with its first pull request's yes, to move into a tracking issue (plumb-jira).
   - 6.3 When a step disproves an assumption or a requirement changes, revise the plan as a new version for its own yes, kept beside the old.
   - 6.4 A revision marks each requirement added, changed or dropped and why. It judges each landed step against the new requirements, and estimates the rest again.

## The plan document

Write the plan as a Markdown file where the project keeps design documents, else in `docs/design/`, named under Decided. It and its records state each reason itself, for readers without plumb: they never cite plumb's rules, steps or skills. A plan with no Design section and no decision record may stay in the reply under the same headings; for its review, write it to a scratch file outside the repository.

Before asking for the yes, commit the plan file and its decision records as a docs commit of their own, its status in review, on the work's own branch, as plumb-ship's steps 2 and 3 say. Where the checkout isn't on that branch, leave the plan uncommitted and ask for the branch under Waiting on, as plumb-ship's step 2 says. Ask by that commit's hash, since a yes names fixed text; unlike a single diff, this commit is made unasked. Under Done, name the branch.

After the yes, a further commit sets the plan's status and each accepted record's.

It opens with its status, owner, approvers and dated changes. Then these headings, in this order, leaving out any with nothing in it:

1. **Problem:** step 1's problem, signal and non-goals.
2. **Requirements and acceptance criteria:** R1, R2, … with sources, key examples and quality targets.
3. **Options and decision:** the drivers, each option against each, the choice, and a link to its record.
4. **Design:** only where the work adds a component, an outward contract, stored data or a call to something it doesn't run.
   - Context: what exists and where the work fits, with a diagram as code where it helps.
   - Contracts: each one as its callers see it. Give its signature or schema, an example call and response, every error, its limits and what lies past them, its versioning, and what a repeat does. An error a person meets says what they can do next. A contract others consume is agreed before the step that builds it.
   - Stored data: each shape with its keys, constraints and the writer keeping each invariant. Say who may read and change which records, enforced in one place; each read's index; growth at expected load; retention and what removes records.
   - Dependencies: each call out with its timeout, retries and what users get when it fails. Name the signal that shows the component serving users, and its objective.
5. **Risks and threat model:** each failure mode with its trigger, what users get, what contains it and the signal that shows it. Then each threat and its answer, the personal-data answers, and each delivery risk with who accepted it.
6. **Test strategy:** each risk and quality target mapped to what already catches it (the types, a linter, an existing test), else to the lowest test level that can, by plumb-test's step 1, with the environment and data it needs. Then what is left untested and why, and what must pass before shipping.
7. **Rollout and way back:** how the work reaches users and in what order, the signal watched after each step, and the point past which it can't be undone.
8. **Steps:** one line per diff:
   `S<n>. <commit subject> — delivers <requirement ids> — proven by <the check and its level> — after <step ids, or none> — ~<n> lines — way back: <its way back once shipped, or why it has none>`, with ` — worth shipping alone` ending the line of the step after which the work could stop
9. **Open questions:** each question no read settles now, with the read, spike or owner that settles it; one the operator answers carries the recommended answer and why.

## Report

The document carries the plan; the reply reports on it.

- **Done:** <the plan's path, commit, branch and status, its number of steps, and each decision record written; or that the plan is the body above>
- **Why:** <the problem and whom it hurts, in one sentence>
- **Decided:** D1. <title>: <the choice>, over <the strongest alternative>, because <the drivers it wins on>; gives up <what that alternative offered>; record <its path, or none and why>
- **Assumed:** A1. <title>: <the reading, its support, and the requirement or step that changes if it is wrong>
- **Risk and way back:** <each threat, privacy or delivery risk left open, whom it hurts and who accepted it; the plan's point of no return>
- **Verified:** <V1, V2, … in the charter's Evidence form, for what was read and run to map the ground>
- **Reviewed:** <the review of the plan, as plumb-build's review.md reports it>
- **Unchecked:** <each open question a read, spike or step settles, with which>
- **Should fix:** <next n>. <title>: <each Should fix finding of the reviewer's left unfixed, and why; a Blocking finding still standing goes under Waiting on> (or none, where a review ran)
- **Waiting on:** <next n>. <title>: <the yes on the plan's commit by hash and on each proposed record; each open question the operator answers, with the recommended answer and why; each other owner whose agreement it needs (code owners, a changed contract's consumers, a required review)>
- **Suggestions:** <next n>. <title>: <as the charter's>
