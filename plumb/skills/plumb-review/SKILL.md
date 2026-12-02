---
name: plumb-review
description: Use for "review this", "code review", "review my PR", "check my work", "is this safe to merge", or a plan or design before its code: returns a verdict with ranked, concrete findings and changes nothing. A whole codebase is plumb-audit's.
---

# Plumb: review

Load `plumb`, the charter, before this skill's first step if it isn't loaded: this skill applies it, cites its rules by number and ends in its Output, else the charter's report; load each plumb skill named below the same way, before the part of the work it governs.

Approve a change that leaves the codebase better and safe to ship. A finding is Blocking when merging the commit judged would leave the code worse or unsafe: a defect the system can produce, a broken charter rule, or a claim the verdict rests on that neither the author's runs nor the review's own show true. Anything else is a Suggestion, and taste is no finding. Blocking findings come first, then Questions, then Suggestions, each ranked by the harm it prevents, with impact and likelihood in the charter's brackets. Change no code. Asked to review work this session wrote, or a plan it made, send it to the plumb-reviewer agent with the operator's words as written and where the change is, as that agent's description says, and report its verdict as given; a phase skill's own self-review stays in the session; this skill is what that agent follows, reviewing here. Where no agent can start, review here (charter, on agents).

## Steps

1. **Learn the intent** from the request and what it cites (the operator's words, the issue, the plan), and state your reading of it before reading the change's own description and commit bodies, which are then judged against it as the change's record; where only the description states the intent, say so under Assumed. A change that delivers something else fails correctness.
2. **Read the whole diff, then what it touches.**
3. **Read what was said before:** each earlier finding of this review and each open thread on the change, then judge each against the head: withdrawn, citing the fix or evidence that answers it, or standing, with why. On a later round, judge only what changed since the commit last judged and what that touches; a new finding on code an earlier round passed is raised only if it blocks, saying why it was missed.
4. **Run the project's checks,** then repeat the run each claim in the description, commits and changelog rests on; a claim the review can't repeat from what is given is run by the review itself where it can, and is a finding only where neither run shows it true. Code from the change runs only where it can reach nothing its author couldn't already reach: a change from someone the project doesn't let run code in its pipeline with secrets (a fork, an outside contributor, a dependency's new version, whose install and build hooks run too) is first read for what it executes at install, build and test time, then runs only in a place holding no credential, network access or data of the operator's, or on a yes that names that risk; until then the review rests on reads, and what only a run would show goes under Unchecked. Make each finding happen and try its fix in a scratch copy, with whatever the change allows (a render, a dry run, a script); a defect you can neither make happen nor trace from its input is a question, never Blocking.
5. **Judge in order:** design (whether it belongs here, at this layer, now, and agrees with the project's accepted decision records; a departure without a superseding record, or a choice expensive to reverse with no record, is a finding), correctness, safety (charter rules 8, 11 and 21, 5 and 7), proof (charter rules 12 to 14 and 16 to 18), simplicity (5 to 7, 9, 10), scope (1 to 4), then the record (messages, description and changelog), each by every rule the change was bound by when written: the charter, its paragraph on real conditions included, and in full each plumb skill whose work the change does (plumb-build, plumb-test, plumb-refactor, plumb-plan for a stored shape or contract, plumb-operate for what runs live, plumb-ship and plumb-docs for the record). Trace each finding's input to where it enters. A plan is judged by plumb-plan in full, in order: whether it solves the stated problem, its decisions against their drivers, what can go wrong (plumb-plan, step 3), whether every outcome has a step and a check, then the order of the steps.

## Output

Asking for a review is not asking to post it: the reply gives the review complete and ready to post, and it is posted on a yes that names where (charter rule 2), only on the commit it judged; if the head has moved, what changed is reviewed first. A review posted to the host is a comment holding the verdict, unless the operator, having read this review, says to post it as an approval or a request for changes (charter rule 2). In a posted review each finding sits at its line, unnumbered, in charter rule 19's voice, opening with its label in the project's convention, else Conventional Comments' (`issue (blocking):`, `suggestion:`, `question:`); the body holds the reply's lines in the same order, Reviewed left out (charter rule 19), each finding still listed under its line by its location and a one-line summary; its full text sits at its line where the host takes a comment on that line, and in the body otherwise. The body alone then gives the verdict and every finding, whatever happens to the line comments.

- **Verdict:** approve | approve with suggestions | request changes | questions first (no verdict until the Questions are answered), on <the commit judged>, with the reason
- **Intent:** <your reading of what the change is for>
- **Blocking:** <findings, or none>
- **Questions:** <what only the author can answer and the code, commits and description don't, on which a verdict would rest>
- **Assumed:** as the charter's
- **Verified:** as the charter's (V1, V2, …), each finding citing the run or trace that shows it
- **Reviewed:** <who gave this verdict (this session, or the agent, with its model); where the change was written in this session and no agent ran, that no independent review ran, offering one in a fresh session given only the operator's words and the change>
- **Unchecked:** <what the change touches that nothing run exercised>
- **Suggestions:** <findings>
