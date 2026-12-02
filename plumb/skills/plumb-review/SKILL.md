---
name: plumb-review
description: Use for "review this", "code review", "review my PR", "check my work", "is this safe to merge", or a plan or design before its code: returns a verdict with ranked, concrete findings and changes nothing. A whole codebase is plumb-audit's.
---

# Plumb: review

Load `plumb`, the charter, before this skill's first step if it isn't loaded: this skill applies it, cites its rules by number and ends in its Output, else the charter's report; load each plumb skill named below the same way, before the part of the work it governs.

Approve a change that leaves the codebase better and safe to ship; taste is not a finding. Change no code. Asked to review work this session wrote, or a plan it made, send it to the plumb-reviewer agent with the operator's words as written and where the change is, as that agent's description says, and report its verdict as given; a phase skill's own self-review stays in the session; this skill is what that agent follows, reviewing here. Where no agent can start, review here (charter, on agents).

## Steps

1. **Learn the intent,** and state your reading of it; a change that delivers something else fails correctness.
2. **Read the whole diff, then what it touches.**
3. **Run the project's checks,** then repeat the run each claim in the description, commits and changelog rests on; a claim with no run, or one not given enough to repeat, is a finding, Blocking where the verdict or a user relies on it. Make each finding happen and try its fix in a scratch copy, with whatever the change allows (a render, a dry run, a script); a defect you can neither make happen nor trace from its input is a question, never Blocking.
4. **Judge in order:** design (whether it belongs here, at this layer, now, and agrees with the project's accepted decision records; a departure without a superseding record, or a choice expensive to reverse with no record, is a finding), correctness (against the outcomes and quality targets the plan or project states, and plumb-build's Qualities), safety (charter rules 8, 11 and 21, and what the change fetches and the access it holds, rules 5 and 7, with plumb-build's Dependencies and Migrations for a dependency move or a stored shape), proof (charter rules 12 to 14 and 16 to 18), simplicity (5 to 7, 9, 10), scope (1 to 4), then the record (messages, description and changelog by plumb-ship, and every doc the change makes untrue, by plumb-docs). Trace each finding's input to where it enters. A plan is judged in order: whether it solves the stated problem, its decisions against their drivers, what can go wrong (plumb-plan, step 3), whether every outcome has a step and a check, then the order of the steps.

## Output

A review posted to the host is a comment holding the verdict, unless the operator, having read this review, says to post it as an approval or a request for changes (charter rule 2). In a posted review each finding sits at its line, unnumbered, in charter rule 19's voice, opening with its label in the project's convention, else Conventional Comments' (`issue (blocking):`, `suggestion:`, `question:`); the body holds the reply's lines in the same order, Reviewed left out (charter rule 19), each finding still listed under its line by its location and a one-line summary; its full text sits at its line where the host takes a comment on that line, and in the body otherwise. The body alone then gives the verdict and every finding, whatever happens to the line comments.

- **Verdict:** approve | approve with suggestions | request changes | questions first (no verdict until the Questions are answered), on <the commit judged>, with the reason
- **Intent:** <your reading of what the change is for>
- **Blocking:** <findings, or none>
- **Questions:** <what only the author can answer and the code, commits and description don't, on which a verdict would rest>
- **Verified:** <command> → <result>
- **Reviewed:** <the agent and model that gave this verdict, or that no independent review ran, offering one in a fresh session given only the operator's words and the change>
- **Unchecked:** <what the change touches that nothing run exercised>
- **Suggestions:** <findings>
