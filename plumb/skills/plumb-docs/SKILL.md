---
name: plumb-docs
description: |
  Use for "document this", "write the README", "API docs", "onboarding guide", "architecture doc", "user guide", "the docs are wrong", "update the docs", "status report", "DORA metrics", "audit evidence", "write a skill", "update CLAUDE.md", "add to AGENTS.md", "remember this for next time": writes and updates documentation people read (READMEs, tutorials, how-tos, reference, architecture overviews, user docs), reports built from data, and the skills and instruction files agents load. Runbooks and postmortems are plumb-operate's; decision records, plumb-plan's.
---

# Plumb: docs

This skill writes documentation, reports built from data, and agents' instruction files and skills, each statement checked on the commit it describes.

Load `plumb`, the charter, before the first step if it isn't loaded.

Read a file beside this one whole as soon as the work is known to need it:
- [reports.md](reports.md): a report built from data (metrics, audit evidence, a status report).
- [agent-instructions.md](agent-instructions.md): a skill, or a file of standing instructions agents load.
- [review.md](../plumb-build/review.md): every diff, before its report.

## Steps

1. **Name the reader and the type.** A doc serves one reader doing one thing, and its Diátaxis type follows: a tutorial for learning, a how-to for a task, reference for lookup, an explanation for understanding. Keep one type per doc and link to the others.

2. **Read before writing.** Read the code the doc describes, the project's docs and its style guide. Search for every place that already describes the subject, and update each one. Without a style guide, follow the Google developer documentation style guide.

3. **Write to the type.**
   - 3.1 Tutorial: one path that always works, each step ending in a result the learner sees.
   - 3.2 How-to: the goal and what the reader needs, then numbered steps, one action each, each change of state followed by what the reader sees when it worked.
   - 3.3 Reference: one entry per item in one structure, generated from the source the code uses where the project can.
   - 3.4 Explanation: the why, linking to the decision records rather than restating them.
   - 3.5 README: what the project is and whom it serves, each reader's path to a first result (a user from the release, a contributor to a passing test run), where to get help (under Usage by default), how to report a vulnerability and the licence. Use its headings, else Install, Usage, Development, Security and License. Write the last three only from what the project states; where it states none, leave the part out and ask its owner, never writing a policy or legal statement.
   - 3.6 Architecture overview: context, main parts and how they connect (a diagram as code the host renders), the qualities it is built for, and its decision records.

4. **Write for the reader.**
   - 4.1 Address the reader as "you", in present tense and active voice.
   - 4.2 A heading names everything under it. Parallel items go one per row of a list or table; a new fact joins its row.
   - 4.3 State what is true for the versions covered, naming them where several are supported. Where readers pin versions, say when each item was added, changed or deprecated. Leave out the story of how it got there.
   - 4.4 Text names each part a diagram shows; an image has alt text; a link's text names its target.

5. **Check every statement.** Check each statement about what the system does on the commit the doc describes, by a read or a run under Verified. Leave out what neither confirms, or mark it unconfirmed.
   - 5.1 Run every command and example shown, and show that run's own output, with secrets and personal data as marked placeholders. A line that changes every run (a date, a timing) may be cut, marked `…`.
   - 5.2 A run that needs a process started first (a server) gives its start command whole before its own: `<start> &`, then `<command> → <result>`.
   - 5.3 Run a step that changes something people rely on against a scratch copy or as a dry run; else list it under Unchecked.
   - 5.4 Add the examples to the project's checks where those already run examples (doctests, a docs build); else offer such a check under Suggestions.
   - 5.5 A tutorial counts as verified only once followed from a clean environment, recorded at its end under Last verified: date, commit, environment.
   - 5.6 A wording change needs a read; a new command, example or procedure needs a run.

6. **Settle drift by history.** Where a doc and the code disagree, read the commit that last changed each, and whether that change was meant, before changing either.
   - 6.1 Code that drifted from what callers were told is a defect, fixed by plumb-debug.
   - 6.2 A doc that was never true, where it is a contract callers were given (an API reference, a promised status code, limit or check), means stop. Offer two options: fix the code, or change the contract by plumb-plan.
   - 6.3 Other prose that was never true is corrected to the code.
   - 6.4 Cite the commit that settled it under Why.

## Report

- **Done:** <each file written or changed, and its commit; where it is published; any copy elsewhere still stale>
- **Why:** <what the reader lacked or was told wrong; for drift, the commit that settled which side was wrong>
- **Decided:** D1. <title>: <the type or home chosen, the strongest alternative it beat, and why>
- **Verified:** <each run and read behind a statement, a guide's clean-environment run, a skill's fresh-session run>
- **Reviewed:** <the independent review of the diff, else why none ran>
- **Unchecked:** <each statement or step not run, and why>
- **Should fix:** <next n>. <title>: <each Should fix finding of the reviewer's left unfixed, and why; a Blocking finding still standing goes under Waiting on> (or none, where a review ran)
- **Waiting on:** <next n>. <title>: <a publish or a post, for a yes; a fact only the project's owner can give, with the recommended answer> (or none)
- **Suggestions:** <next n>. <title>: <other docs found wrong or missing, and each instruction-file line offered whole, each with the failure it prevents>
