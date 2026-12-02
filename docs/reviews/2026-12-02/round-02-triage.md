# Round 2 triage (output formats end to end)

9 findings, all accepted (9 adapted in wording).

1. Accepted: a posted review's body lists every finding by location and one-line summary, full text at its line where the host takes one, in the body otherwise.
2. Accepted: on a project template each fact goes under the heading that already holds it; plumb's headings added only where none holds it; `Refs:` on the line after the result sentence (bf-small-pr-jira's grader moved with it).
3. Accepted: plumb-plan's Output gains Assumed and Reviewed; open questions go under Waiting on.
4. Accepted: commit body = one paragraph per pull request part in its order, each opening with a sentence, never `Label:` (git trailer parsing); merge body "as any commit body".
5. Accepted: the no-change reply uses the same lines less Done, Risk and way back and Reviewed.
6. Accepted: skill-shaped parts are headings in the destination's markup.
7. Accepted: data reports end with a Method part; the status report lists it after Forecast.
8. Accepted: plumb/README.md points to the charter's list instead of restating it, names Assumed and Reviewed, and its sample gained an Assumed line.
9. Adapted: jira comments put each part a charter label holds under that label, in the charter's order; the kinds name content.

Charter budget: to hold the 4,500-token bound, the rule for writing a skill moved from the charter's Output to plumb-docs (whose description now claims "write a skill" and skills agents load; the session-start index and the README table updated).
Checks: all static checks and scripts/test_*.py pass.
