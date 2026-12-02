---
name: plumb-plan
description: Use for "plan this", "design", "design doc", "RFC", "spec", "requirements", "acceptance criteria", "architecture", "which X should we use", "build or buy", "ADR", "decision record", "write up the decision", "threat model", "spike", "deprecate", "breaking change", "version the API", "test strategy", "test plan", "how should we build", "break this down", "break it into tickets", or work too big for one diff: decides what to build and how before any code is written (requirements, a design, a choice between options) and plans it as small, independently mergeable diffs.
---

# Plumb: plan

Load `plumb`, the charter, before this skill's first step if it isn't loaded: this skill applies it, cites its rules by number and ends in its Output, else the charter's report; load each plumb skill named below the same way, before the part of the work it governs.

A plan is a proposal in the reply. It changes no code and waits for a yes; a step that disproves what it assumed ends with the revised plan.

## Steps

1. **State the goal as outcomes,** and map the ground.
2. **Find the thinnest end-to-end slice:** the first step works from input to output for one narrow case, and what it needs (scaffolding, schema, auth) lands in its diff, never as a setup step before it.
3. **Ask what can go wrong** wherever the work adds or widens a trust boundary, a privilege or the personal data it keeps: how each could be spoofed, tampered with, denied, read, flooded or used to gain more access; and for each kind of personal data, its purpose, who can read it, how long it is kept and how it is erased. Each answer becomes part of a step or a risk the operator accepts by name; a review the project's rules require names its owner under Waiting on.
4. **Decide only what is expensive to reverse, in the open:** first the drivers (the outcomes and qualities from the Goal the choice must serve), then every option that could meet them, the project's own, the platform's and doing nothing included (charter rule 5), then each option against each driver with its evidence; choose the option the evidence favours, and land its record in the diff that makes the choice.
5. **Sequence the diffs,** each mergeable on its own with main releasable (unfinished work unlinked, or behind a flag that defaults to the state that hides it, proven in each state it will run in, whose removal is a later step with a tracked issue (charter rule 10)), the riskiest unknown in the first slice. Stage a change charter rule 3 names: add the new form, migrate, stop using the old, then remove it once shown nothing reads it, each step correct while the one before it still runs on the same data. Where callers outside the repository use the old form, removing it is a deprecation: announce it where those callers will see it as they use it (the language's deprecation marker, a warning, the protocol's deprecation and sunset signals) and in the changelog, with the replacement, how to move and the earliest removal date; measure who still uses it; remove it only in the next major version after a release that carried the notice, once that use is gone or the published date has passed with its owners told. A contract's version states what it promises callers and for how long.

Where the work adds a component, an outward contract or stored data, the plan's body is its design: what exists and where the work fits (in prose, or a diagram as code the host renders); each new or changed contract written out as its callers will see it (signature or schema, an example call and its response, every error, how it is versioned and, for a call that can be repeated, what a repeat does); each new or changed stored shape with its keys and constraints and what writes and reads it. A contract others consume is agreed before the step that implements it.

**Decision records.** A choice the charter gives a decision record has it written here, in the format the project's latest records use, else MADR's (context, decision drivers, each option's pros and cons against them, outcome, consequences, including what reversing it would take, how conformance is confirmed, and the assumptions whose failure reopens it) at `docs/adr/NNNN-<the-decision-as-a-title>.md`, dated. It is written proposed, and reads accepted only once its owner (the operator, unless the project names another) says yes after reading it, changed in the diff that lands it; under plumb-auto it lands proposed and Waiting on asks for that yes. A merge that carries a record still proposed asks its owner to accept or reject it in the same yes; a rejected record is kept, marked rejected with the owner's reason, never deleted. Where the project keeps no records, ask before starting the folder; if that is declined, or under plumb-auto, which doesn't stop to ask, the record goes in the commit body and the report instead. An accepted record is never edited except to name the record that supersedes it. A record holds the decision and its reasons, never detail that will change.

A test strategy, for a change or a system, maps each risk and quality target in the Goal to the lowest level of test that can catch it (unit, integration, contract, end to end, or a run measuring the quality), names the environment and data each needs (data made for the test, never personal data copied from a live system, charter rule 21), says what is deliberately left untested and why, and what must pass before the work ships; each step's check then takes its level from it.

A spike answers one Unknown within the effort the operator allows: on a scratch branch never merged, with as little code as answers the question, exempt from the test floor but not from charter rule 13. It ends with the answer, its evidence and the revised plan; code it proved is rebuilt in a step, never promoted.

An experiment is designed before it starts, and the design fixes the hypothesis, the one metric that decides it, the guardrails it must not harm, the unit randomised and the sample or duration that can detect the effect sought; checks that the split matches its design before reading anything; and reports the effect with its interval, read only at the planned end unless the method allows looking earlier.

On an instruction to put the plan in a tracker (plumb-jira): the Goal is the container; each slice its users can use is a need under it, its key examples as acceptance criteria; a step no user sees is a work item under the need it serves, never a need of its own; each step's "after" becomes the tracker's blocking link; each step's pull request carries its item's key (plumb-ship); each risk the plan leaves open becomes a risk item linked to the container.

## Output

- **Goal:** <the problem and whom it hurts; the outcomes, as O1, O2, …, each as key examples (a starting state, an action and its observable result, including the edge or failure most likely to be got wrong); each quality the work could miss (speed and capacity at the load it will meet, availability, security, accessibility, localisation, data kept and for how long) as a measurable target, the project's where it has one, else proposed for a yes, else named unknown; and what is explicitly not a goal>
- **Steps:** one line per diff, S1, S2, …: <commit subject> — delivers <outcome ids> — proven by <the check, and its level: unit, integration or end to end> — after <step ids, or none> — ~<n> lines — <its way back once shipped, or why it has none>. Every outcome is delivered by a step and proven by a check; one that isn't goes under Unknowns.
- **Waiting on:** <a yes, any questions, and each owner outside the operator whose agreement the plan needs (code owners of what it changes, consumers of a contract it alters, a review the project's rules require)>
- **Decided:** one line each: <decision>: <choice>, because <the drivers it wins on and the evidence, or the operator's where the request chose; an open question goes under Waiting on>; gives up <what the alternative offered>; record: <its decision record>
- **Assumed:** <each reading of the request or the ground taken without asking, costliest to be wrong first: the reading, its support, and which outcome or step changes if it is wrong>
- **Risk and way back:** <each threat, privacy or delivery risk left open, whom it hurts, and who accepted it>
- **Verified:** <what was read and run to map the ground, by file:line, and what it showed>
- **Reviewed:** as the charter's
- **Unknowns:** <each no read settles now, and the step or spike that settles it>

No time estimates.
