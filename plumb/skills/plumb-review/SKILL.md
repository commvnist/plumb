---
name: plumb-review
description: Use for "review this", "code review", "review my PR", "check my work", "is this safe to merge", or a plan or design before its code: returns a verdict with ranked, concrete findings and changes nothing. Existing code that is not a change, a whole codebase or any part of it, is plumb-audit's.
---

# Plumb: review

Load `plumb`, the charter, and `plumb-test` before this skill's first step if they aren't loaded: this skill applies it, cites its rules by number and ends in its Output, else the charter's report.

Approve a change that leaves the codebase better and safe to ship. A finding is Blocking when merging the commit judged would leave the code worse or unsafe: a defect the system can produce, a broken charter rule, or a claim the verdict rests on that neither the author's runs nor the review's own show true. Anything else is a Suggestion, and taste is no finding. Blocking findings come first, then Questions, then Suggestions, each ranked by the harm it prevents, with impact and likelihood in brackets (`[impact: <who and what>; likelihood: <how often>; severity: <the scale's value>]`). Change no code. Asked to review work this session wrote, or a plan it made, send it to the plumb-reviewer agent with what that agent's description lists, and report its verdict as given; this skill is what that agent follows, reviewing here. Where no agent can start, or one reports it couldn't load its skills, review here (charter, on agents).

## Steps

1. **Learn the intent** from the request and what it cites (the operator's words, the issue, the plan), and state your reading of it before reading the change's own description and commit bodies, which are then judged against it as the change's record; where only the description states the intent, say so under Assumed. A change that delivers something else fails correctness.
2. **Read the whole diff, then what it touches,** found by search from each changed name (its callers, its tests, its configuration keys).
3. **Read what was said before:** each earlier finding of this review and each open thread on the change, then judge each against the head: withdrawn, citing the fix or evidence that answers it, or standing, with why. On a later round, judge only what changed since the commit last judged and what that touches; a new finding on code an earlier round passed is raised only if it blocks, saying why it was missed.
4. **Run the project's checks** once the change's code may run (the charter's gate for code the operator hasn't vouched for; until then the review rests on reads, and what only a run would show goes under Unchecked).
   - Run them on a checkout of the commit judged, in a scratch worktree of its own (`git worktree add --detach`), removed after, never in the author's tree.
   - Set it up by the project's own install from the commit's lockfile, from the package manager's local cache where it has one; where the lockfile and the install's inputs equal the author's tree, reuse its installed dependencies read-only instead. Name under Unchecked what still differs (an ignored file the change needs, a local service).
   - Repeat the run each claim in the report, description, commits and changelog rests on. On a later round, run the checks once on the new commit and repeat only the claims whose runs it can change.
   - Run a claim the review can't repeat from what is given by the review itself where it can; it is a finding only where neither run shows it true.
   - Make each finding happen and try its fix in a scratch copy, with whatever the change allows (a render, a dry run, a script). A defect you can neither make happen nor trace from its input is a question, never Blocking.
5. **Judge in order:** design (whether it belongs here, at this layer, now, and agrees with the project's accepted decision records; a departure without a superseding record, or a choice expensive to reverse with no record, is a finding), correctness, safety (charter rules 8, 11 and 21, 5 and 7), proof (charter rules 12 to 14 and 16 to 18), simplicity (5 to 7, 9, 10), scope (1 to 4), then the record (messages, description, changelog, and the report's lines it was sent: a choice the change makes that Decided doesn't name, a stronger alternative than the one named, or a reading the code shows false, is a finding), each by every rule the change was bound by when written: the charter, its paragraph on real conditions included, and in full each plumb skill whose work the change does (plumb-build, plumb-test, plumb-refactor, plumb-plan for a stored shape or contract, plumb-operate for what runs live, plumb-ship for the record, plumb-docs for a doc, report, skill or instruction file the change writes). Trace each finding's input to where it enters. A plan is judged by plumb-plan in full, in order: whether it solves the stated problem, its decisions against their drivers, what can go wrong (plumb-plan, step 3), whether every outcome has a step and a check, then the order of the steps.

## Output

A finding in a reply, a review's or an audit's, is one line: <title>: <location>: <what goes wrong, in a scenario the system can produce> (<how it was shown: the run, or the trace from where the input enters>) — <smallest fix>, followed, by the brackets above; a defect in several places is one finding listing them. A finding whose whole fix is new wording that nothing else must change to make true (a commit message, a description, a comment, a doc line) gives that wording whole as its fix and ends `(text fix)`, so the author can apply it without another round.

Asking for a review is not asking to post it: the reply gives the review complete and ready to post, and it is posted on a yes that names where (charter rule 2), only on the commit it judged; if the head has moved, what changed is reviewed first. A review posted to the host is a comment holding the verdict, unless the operator, having read this review, says to post it as an approval or a request for changes (charter rule 2). In a posted review each finding sits at its line, unnumbered, in charter rule 19's voice, opening with its label in the project's convention, else Conventional Comments' (`issue (blocking):`, `suggestion:`, `question:`); the body holds the reply's lines from Verdict to Suggestions in the same order, less Reviewed and the yes to post; since it is posted as shown, those lines are written in charter rule 19's voice in the reply itself, each finding still listed under its line by its location and a one-line summary; its full text sits at its line where the host takes a comment on that line, and in the body otherwise. The body alone then gives the verdict and every finding, whatever happens to the line comments. The yes to post is the last item under Questions, numbered, naming where it posts; each line comment is given whole under that item with its location, as the charter's text to send.

- **Verdict:** approve | approve with suggestions | request changes | questions first (no verdict until the Questions are answered), on <the commit judged>
- **Intent:** <your reading of what the change is for>
- **Blocking:** <findings, or none>
- **Questions:** <what only the author can answer and the code, commits and description don't, on which a verdict would rest>
- **Assumed:** as the charter's
- **Verified:** as the charter's (V1, V2, …), each finding citing the run or trace that shows it
- **Reviewed:** <who gave this verdict (this session, or the plumb-reviewer agent, which names itself and the model it runs on); where the change was written in this session and no agent ran, that no independent review ran, offering one in a fresh session given only the operator's words and the change>
- **Unchecked:** as the charter's
- **Suggestions:** <findings>
