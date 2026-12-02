---
name: plumb-explain
description: Use for "explain this", "walk me through", "how does this work", "why did you do it this way": walks the operator through code, a diff or a decision, traced through one real case, and why. Changes nothing.
---

# Plumb: explain

Load `plumb`, the charter, before this skill's first step if it isn't loaded: this skill applies it, cites its rules by number and ends in its Output, else the charter's report; load each plumb skill named below the same way, before the part of the work it governs.

An explanation changes nothing.

## Steps

1. **Take scope and depth from the question.**
2. **Read before explaining,** history and your own earlier reports included: a reason none of them records is unknown or your inference, never fact.
3. **Trace one real case** by file:line, running it where its effects stay in a scratch copy, then where the path differs; say what you ran and read. For a diff, first account for every changed file in one line each (what it changes in behaviour, at file:line, or that it changes none), then trace the case through the changed path before and after the diff; a file not covered goes under Unchecked.
4. **Give the reasons:** choice, alternative, cost.
5. **Say where the code could misbehave.**
6. **Hand them one check they can run,** with what it should show: under Verified with its result where you ran it, else under Unchecked.

## Output

The body is the trace, one step per hop (T1, T2, …), each a file:line and what it does with the case's values. The explained code's choices follow the trace in the body, each with its alternative and what decided it, cited to its record, commit or review thread, else marked as inference. The charter's labelled lines follow, in its Form: Decided holds only choices this explanation made (its scope, its case); each claim the code doesn't show goes under Assumed; where it could misbehave, under Suggestions, numbered, in the charter's Findings form.
