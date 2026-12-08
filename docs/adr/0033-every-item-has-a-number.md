---
status: proposed
decision-makers: commvnist
date: 2026-12-08
---

# 33. Every rule, step and list item of the charter and skills has a number

## Context and problem statement

The charter numbers its rules and each skill numbers its steps, but most of the text has no address. A step's bullets carry most of what it asks: plumb-build step 4 holds nine. The sections outside Steps and Rules (the charter's "What needs a yes", plumb-auto's "Where the task works", plumb-ship's description parts) number nothing. A session, a reviewer or the operator that wants to point at one instruction has to quote it or say "the third bullet of step 4", and an in-repository reference (a hook's message, a grader, a decision record) that names a step can't say which part of it.

commvnist asked on 2026-12-08 for a chapter-and-verse form: each skill a chapter, each rule or step a numbered item, renumbered freely since a session knows only the text it loaded. The numbers are for the operator and plumb's own files. They never appear in outward artifacts (ADR 31).

## Decision drivers

- Any instruction can be cited by a short, exact address the operator can look up.
- A renumbering can't leave a citation pointing at a different instruction unseen.
- The charter stays within its 4,950-token cap, and the skills' load cost moves as little as possible.
- Report templates keep the `- **Label:**` form the report requires, so numbering can't leak into replies' structure.

## Considered options

1. Keep numbering rules and steps only.
2. Number every item: a step's bullets as `N.M`, and each other section's list items 1, 2, … within that section.
3. Number every sentence or line.

## Pros and cons of the options

### 1. Rules and steps only

- Good, because nothing changes.
- Bad, because the bullets that hold most instructions stay unaddressed, which is the gap the request names.

### 2. Every item

- Good, because every instruction has an address: `(build 4.6)`, `(charter 16)`, `(auto Where the task works 2)`.
- Good, because it costs 455 tokens across all skill files (65,821 → 66,276, 0.7%), measured with `scripts/lint_skills.py`'s token rates; the largest rise in one file is plumb-ship's, 4,772 → 4,824.
- Good, because an item is the unit a reader acts on: its sentences are read together.
- Bad, because inserting a bullet renumbers the ones after it; `scripts/check_refs.py` pins each item's opening words, so the check fails until every citation is re-read.

### 3. Every sentence or line

- Good, because the finest address possible.
- Bad, because numbering each of the charter's 169 sentences costs 272 tokens on the charter alone (5.5%), which puts it over its cap.
- Bad, because a sentence cut from its item loses the conditions the item's other sentences set, so finer citations invite misreading.

## Decision outcome

Option 2, numbering each rule, step, step bullet and top-level section item; bullets nested deeper are read as part of the item above them. Option 1 leaves the requested gap and option 3 costs more than the cap allows for addresses finer than the unit a reader acts on.

- Rule and step numbers stay public API under ADR 22: a user's instruction file may cite them, so they change only with a Breaking entry. A step bullet's `N.M` and a section item's number are not: they address the text a session loaded, as the operator asked ("when the agent loads the skill that is all it knows"), and may change in any release. An instruction file cites a step and the bullet's words.
- A chapter is a skill, named by its short name (`charter`, `build`, `ship`). An item is a rule or step `N`, a step's bullet `N.M`, or another section's item `<Section> N`. Report label lines, code fences and examples carry no numbers.
- The charter's Plain words asks for plain words first, the number after them in parentheses.
- `scripts/check_refs.py` reads every citation of an item in the repository (skills, agents, hooks, graders, scripts, decision records, contributor docs), fails on one that names no item, pins each item's opening words in `scripts/refs.lock`, and fails where two files of one chapter number items under the same heading.
- `plumb/hooks/outward.sh` flags the parenthesised citation form in outward text.

### Consequences

- Good: the operator can overturn one instruction by its address, and a session can name the item it gave way to under Decided.
- Bad: an edit that inserts a bullet touches the lock and every citation after it in the same change.
- Neutral: plumb-test's three reference files had one heading in common; each now has its own, so a citation of their items is unambiguous.

## Confirmation

`python3 scripts/check_refs.py` passes on the change; a file citing a step bullet, a parenthesised item or a section item that doesn't exist fails it, as a probe file holding one of each showed before the change was committed. `scripts/test_check_refs.py` covers item parsing and section scoping, and `scripts/test_check_commit.py` covers the outward flag.
