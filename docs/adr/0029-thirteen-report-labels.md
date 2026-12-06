---
status: accepted
decision-makers: commvnist
date: 2026-12-06
---

# 29. Thirteen report labels, with Should fix for findings left unfixed

## Context and problem statement

[ADR 28](0028-a-menu-number-names-one-item-all-session.md) restated ADR 27's label list as standing: twenty labels from Done to Suggestions (Unknowns, a plan's name for Unchecked, counted), with Read first, Goal, Steps, Intent, Tests, Unknowns, Fix first and Delete among them. The charter rewritten for this release uses thirteen. Each removed label's content moved to another line or to the artifact the skill writes, and a review's middle grade gained its own line, Should fix. Label names and their order are public API ([ADR 22](0022-plumbs-public-api-for-versioning.md)), so the shipped list needs a record that later work can follow.

Sources for the decision, which was made in the rebuild before this record was written:
- The charter's Labels bullet (`plumb/skills/plumb/SKILL.md`, Report) and its template, which hold the thirteen labels.
- The Breaking entries of `## Unreleased` in `plumb/CHANGELOG.md`, which map each removed label to its new home.
- The rebuild's comparison review of 2026-12-06 ([docs/reviews/2026-12-06-rebuild/comparison.md](../reviews/2026-12-06-rebuild/comparison.md)), finding E3: twenty labels and a 1,036-word Output section, against a report that needs what was done, how it was verified, what was not, and what the operator must decide.

## Decision drivers

- An operator can read any reply without having read plumb: each label names what it holds in plain words.
- One label list, in one order, for every reply and pull request description, held by the end-of-turn check.
- Each fact has one home; a label that only some skills fill, or that repeats another line, moves out.
- The menu the operator answers by number stays one run, last in the reply, as ADR 28 decided.

## Considered options

1. Keep ADR 28's twenty labels.
2. Thirteen labels: Done, Verdict, Why, Decided, Assumed, Risk and way back, Verified, Reviewed, Unchecked, Blocking, Should fix, Waiting on, Suggestions.
3. Nine labels, as the comparison review proposed: Done, Why, Decided, Assumed, Risk and way back, Verified, Unchecked, Waiting on, Suggestions, with one head line a skill may add.

## Pros and cons of the options

### 1. Keep twenty labels

- Good, because nothing a user's script parses changes.
- Bad, because six labels served one skill each (Goal, Steps and Unknowns a plan, Intent a review, Tests and Delete an audit), so most replies left them out and readers met them rarely.
- Bad, because Read first serves a reviewer opening the diff, who reads the pull request description rather than the reply.
- Bad, because Fix first and Delete split an audit's findings by kind, not by harm, so the menu ranked them apart from a review's.

### 2. Thirteen labels

- Good, because every label left is one a reply of more than one skill fills, except Verdict, which reviews and audits share.
- Good, because a review and an audit grade findings the same way (Blocking, Should fix, Suggestion), so the menu reads the same for both.
- Good, because Should fix also holds a reviewer's Should fix finding the author left unfixed, which before had no line in a builder's report. A Blocking finding still standing goes under Waiting on, since the work stops for it.
- Bad, because it is a breaking change: a script or instruction file that cites a removed label must be rewritten, which the changelog's Upgrade steps cover.

### 3. Nine labels

- Good, because it is the shortest list that still covers every reply.
- Bad, because Verdict, Reviewed and Blocking would move into a reply's body, where neither the end-of-turn check nor a reader finds them by name.
- Bad, because it drops the grade that separates what stops a merge from what does not, which the menu ranks by.

## Decision outcome

Option 2. It meets the first three drivers where option 1 fails them, and keeps the grades and the independent-review line that option 3 drops.

Each removed label's content now lives here:
- Read first: nothing in a reply; in a pull request description, a `## Where to start` heading, only where a reviewer meets several parts to read.
- Goal: the plan document's Problem and Requirements parts, and the plan reply's Why line.
- Steps: the plan document's Steps part, one `S<n>.` line per diff.
- Intent: a review's first Assumed item, `A1. Intent:`.
- Tests: the audit reply's body, with the counts kept, merged, rewritten, deleted, gaps, skipped and flaky.
- Unknowns: the plan document's Open questions part. In the plan reply, each question the operator answers goes under Waiting on with a recommended answer, and each one a read, spike or step settles goes under Unchecked.
- Fix first: an audit's Blocking and Should fix lines, by grade.
- Delete: a finding under Should fix or Suggestions, with the search that shows the code unused.

What ADR 28 decided about numbering stands, restated here: the menu is the lines from Blocking to Suggestions (Blocking, Should fix, Waiting on, Suggestions), last in the reply. A session's first menu numbers its items in one run from 1. A later menu keeps each earlier item's number and title and numbers each new item past the highest number the session has used. Decided, Assumed and Verified items are lettered D1, A1 and V1.

### Consequences

- Good: a review, an audit and a builder's report share one menu, ranked by grade.
- Bad: a parser or instruction file that names a removed label, or "approve with suggestions", breaks; the changelog's Breaking entries map each one.

### Confirmation

The charter's Labels bullet holds the list. `plumb/hooks/check-reply.sh` (`LABELS`) sends back a reply whose labels are out of this order, and `plumb/hooks/menu.sh` reads the menu from Blocking to Suggestions. `scripts/test_check_reply.py` holds both.

## More information

commvnist's request of 2026-12-06 for the rebuild gave "full authority to rewrite, restructure, add, merge or delete anything, including the charter, skills, agents, hooks, evals, ADRs, formats and the repo layout ... record decisions as ADRs ... After an independent final review, merge and release." This record is accepted under that request.

This record supersedes [ADR 28](0028-a-menu-number-names-one-item-all-session.md) whole, since a change to any part of an accepted record is a new record; ADR 28's numbering decision stands as restated above. ADR 28's status reads `superseded by ADR 29`. It is reopened if replies show a removed label's content lost rather than moved, or if a host's parser needs a label back.
