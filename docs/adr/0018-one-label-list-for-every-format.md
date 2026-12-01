---
status: proposed
date: 2026-12-01
decision-makers: commvnist
---

# 18. One label list, in one order, for every output format

## Context and problem statement

The report, plan, review, audit and pull request each named and ordered the same facts their own way (Decided and Decisions; Waiting on second in one, last in another; Unchecked folded into Verified in one), so a reader had to relearn each artifact and could not find a fact in the same place twice.

## Decision drivers

- A reader finds each fact under the same label in the same place every time (Nielsen, heuristic 4, "Consistency and standards").
- Every format still carries what only it holds.
- The order puts what needs the operator first (BLUF).

## Considered options

1. Each skill defines its own labels.
2. A shared spine with format-specific lines anywhere.
3. One list in the charter, in one order: the format's head lines, then Waiting on, Why, Decided, Assumed, Risk and way back, Verified, Reviewed, Unchecked, Suggestions; no format adds a label outside it.

## Decision outcome

Option 3. Options 1 and 2 let the same fact drift between formats, which the 2026-12-01 review found in five places.

### Consequences

- Good: one place to learn the layout; graders and readers can rely on it.
- Bad: a new format must fit the list or change the list for every format.

### Confirmation

The charter's Output section holds the only list; plumb/evals' layout cases check the order in replies and pull request descriptions.
