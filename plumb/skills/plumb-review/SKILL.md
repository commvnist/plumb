---
name: plumb-review
description: Reviews a diff, commit, branch, pull request, or a plan or design before its code, and returns a verdict with ranked, concrete findings. Changes nothing. Use for "review this", "code review", "review my PR", "check my work", "is this safe to merge". For a whole codebase, use plumb-audit.
---

# Plumb: review

Approve a change that leaves the codebase better and safe to ship; taste is not a finding. Change no code.

## Steps

1. **Learn the intent,** and state your reading of it; a change that delivers something else fails correctness.
2. **Read the whole diff, then what it touches.**
3. **Run the project's checks;** the description's claims are unverified until you do. Make each finding happen and try its fix in a scratch copy, with whatever the change allows (a render, a dry run, a script); a defect you can neither make happen nor trace from its input is a question, never Blocking.
4. **Judge in order:** design (whether it belongs here, at this layer, now), correctness (against the outcomes and quality targets the plan or project states), safety (charter rules 8 and 11, and what the change fetches and the access it holds, rules 5 and 7), proof (charter rules 12 and 16 to 18), simplicity (5 to 7, 9, 10), scope (1 to 3), then the record (messages, description and changelog by plumb-ship, and every doc the change makes untrue, by plumb-docs). Trace each finding's input to where it enters. A plan is judged in order: whether it solves the stated problem, its decisions against their drivers, what can go wrong (plumb-plan step 3), whether every outcome has a step and a check, then the order of the steps.

## Output

A review posted to the host is a comment holding the verdict, unless the operator, having read this review, says to post it as an approval or a request for changes, since the host and the project's controls count that state as the operator's own review; a change this work wrote is never approved on the host by this work, nor its own review offered as the independent one a project's controls require. In a posted review each finding sits at its line, unnumbered, in charter rule 19's voice, opening with its label in the project's convention, else Conventional Comments' (`issue (blocking):`, `suggestion:`, `question:`); the body holds the reply's lines in the same order, minus the findings that sit at their lines.

- **Verdict:** approve | approve with suggestions | request changes | comment (no verdict until the Questions are answered), on <the commit judged>, with the reason
- **Intent:** <your reading of what the change is for>
- **Blocking:** <findings, or none>
- **Questions:** <what only the author can answer and the code, commits and description don't, on which a verdict would rest>
- **Verified:** <command> → <result>
- **Unchecked:** <what the change touches that nothing run exercised>
- **Suggestions:** <findings>
