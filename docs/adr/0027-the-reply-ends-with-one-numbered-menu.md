---
status: proposed
date: 2026-12-05
decision-makers: pending (commvnist, on acceptance)
---

# 27. The reply ends with one numbered menu of what the operator can order

## Context and problem statement

[ADR 18](0018-one-label-list-for-every-format.md) fixed one label order for every reply, with Waiting on right after the format's head lines, so that what needs the operator came first. Each line numbered its items from 1, and Decided and Assumed did too, so a reply held several items numbered 1. The operator asked (2026-12-05) for every actionable item gathered at the bottom of a reply, in one menu answered by number alone: "do 1 3 6 2". Under ADR 18's order the items the operator can order sit in two places (Waiting on near the top, Suggestions at the end), and no bare number names one item.

## Decision drivers

- The operator orders work by number from one place, and each number names exactly one item.
- What the work stopped for stays distinguishable from what is only offered, since a reader who skips a stopped item leaves the work stopped.
- The menu sits where a reader ends, the last lines a terminal shows.
- A small model keeps the numbering: one number run through every line of a reply held in 3 of 24 Haiku 5.5 samples, the template's fixed digits copied under each line (`plumb/evals/owed.md`, the Numbering row).
- Names a user's text or parser cites change as little as the request allows ([ADR 22](0022-plumbs-public-api-for-versioning.md)).

## Considered options

1. Keep ADR 18's order and per-line numbering.
2. One new label at the end (a single menu line) holding what waited and what was suggested, each stopped item marked.
3. Waiting on moved to just before Suggestions at the end, the two lines numbered in one run (Waiting on 1, 2; Suggestions 3, 4), every other line's items lettered (D1, A1, B1, F1), and the end-of-turn check holding a menu that restarts, skips or leaves items unnumbered.
4. As option 3, and a review's Blocking findings and an audit's Fix first findings and Delete items also move to the end, just above Waiting on, their items opening the same run (Blocking 1, 2; Waiting on 3; Suggestions 4); only Decided and Assumed are lettered.

## Pros and cons of the options

### 1. Keep ADR 18

- Good, because nothing a user cites changes.
- Bad, because it fails the first and third drivers: the operator's "do 1 3" names several items.

### 2. One menu label

- Good, because the numbering runs within one list, the easiest for a small model.
- Bad, because whether an item stopped the work moves from the line it sits on to a marker inside each item, a label in disguise.
- Bad, because it renames Waiting on and Suggestions, which every skill's rules send items to and every user's parser reads, a far larger break for the same menu.

### 3. Two adjacent lines, one number run, letters elsewhere

- Good, because the menu is the reply's end, each number names one item, and the line still says whether an item stopped the work.
- Good, because every rule that sends an item under Waiting on or Suggestions keeps its meaning.
- Bad, because ADR 18's "what needs the operator first" is given up: a stopped item now sits last, after the evidence, read after the result sentence that already says the work stopped.
- Bad, because the run crosses two lines, which a small model can restart: the first Haiku 5.5 sample of this wording did (docs/reviews/2026-12-05-menu), so the run is shown in the charter and held by the end-of-turn check.

### 4. Findings in the menu too

- Good, because a review's or audit's findings are what the operator most often orders done, so "do 1 4" can order a fix and a suggestion together, and every actionable item sits at the end, as asked.
- Good, because the line still says what kind each item is: a finding that blocks the merge, an audit's fix, something to delete, a wait, an offer.
- Bad, because a review's Blocking findings, its main content, now follow the evidence instead of opening the reply; the result sentence still gives the verdict and why.
- Bad, because the run crosses up to three lines in one reply (a review's Blocking, Waiting on and Suggestions; an audit's Fix first, Delete and Suggestions), more places for a small model to restart; the end-of-turn check holds each.

## Decision outcome

Option 4, chosen by the operator (2026-12-05) over option 3, which the change first proposed: the request is for all actionable items in one menu, and a finding is one. Option 2's only gain, numbering within one list, is matched by the end-of-turn check, and option 1 fails the request.

### Consequences

- Good: one menu at the end, answered by number, findings included; a choice or an assumption is overturned by its letter.
- Bad: the order is a breaking change (5.0.0): a parser or instruction file that finds Blocking, Fix first or Waiting on by position, or cites "Decided 2", must be updated, as the changelog's upgrade steps say.
- Reversing it after release is itself a breaking release for everyone who updated.

### Confirmation

The charter's Output section holds the order and the Numbering rule; `plumb/hooks/check-reply.sh` sends back a reply whose menu restarts, skips or leaves items unnumbered, or whose lines are out of order; the `menu-last` grader on bf-small-report-layout checks that Waiting on follows Unchecked; `plumb/evals/_samples/measure.py` counts `numbered-menu` and `lettered`.

## More information

This record supersedes [ADR 18](0018-one-label-list-for-every-format.md) whole once accepted, ADR 18's status then reading `superseded by ADR 27` in the same diff. What ADR 18 decided and still stands is restated here: one label list, in the charter, in one order, for every reply and pull request description; no format adds a label outside it; artifacts an outside standard shapes (issues, postmortems, decision records, changelogs) keep that standard's headings. Only the order changes: the format's head lines (Done, Read first, Goal, Steps, Verdict, Intent, Tests), then Why, Decided, Assumed, Risk and way back, Verified, Reviewed, Unchecked (a plan's Unknowns), Blocking, Fix first, Delete, Waiting on, Suggestions. It is reopened if replies with the hook active still restart the menu, or if a host the hook can't reach shows the run broken often enough that one menu label is the better fit.
