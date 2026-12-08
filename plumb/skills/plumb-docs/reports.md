# Plumb: docs, reports built from data

Part of plumb-docs, read whole before writing metrics, audit evidence or a status report.

## Reports built from data

**Method.** A report built from data ends with a Method part that lets a reader produce it again: the source, the query, the period, the population and what it excludes. It names the standard definition used, such as DORA's with its year, and where the data falls short of it.
1. Give each rate with its counts (5 of 40).
2. Call a difference between periods a change only when both share a definition and population and it exceeds earlier variation.
3. Say when too few cases can't tell. Never rank people.

**Audit evidence.**
4. Name the control and the period it supports.
5. Keep the system of record's export unedited, with when and by whom it was taken and its digest.
6. Cover the whole population, or state how a sample was chosen; reconcile the count with a second query.
7. Test each item against the control as written, such as an approver other than the author before deploy.
8. List every failing or unevidenced item as an exception by its identifier. Leave none out, explain none away, complete none after the fact; the control owner judges deficiency.

**Status reports.** Title it with the period covered and its date. Its parts, in order:
9. **Status:** one judgement, whether the plan's outcomes will be met as committed (else what the reader was last told would land), and the evidence that decides it.
10. **Outcomes:** what changed since the last report. Count work only once users have it (merged, released or deployed, saying which), never as a percentage; show the rest apart, by its state.
11. **Risks and issues:** each with its owner, its response, and when it is next looked at.
12. **Needed:** each decision or help, from whom, by when.
13. **Forecast:** a range from the work's own throughput over the items left, with its confidence and assumptions, never from estimates.
14. **Method**, as above.
