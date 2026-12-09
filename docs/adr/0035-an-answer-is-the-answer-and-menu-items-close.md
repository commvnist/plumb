---
status: proposed
decision-makers: commvnist
date: 2026-12-09
---

# 35. A reply that changes nothing is the answer, and a menu item can close

## Context and problem statement

Three field sessions on plumb 8.1.0 (2026-12-09: a Helm chart review run through remote jobs, a registry-access investigation on another team's clusters, and a Jira-tracked documentation fix) reported the same costs:

- Every reply took the full report. A question that needed two sentences ("can't you read the KPP user?") came back with Decided, Assumed and lettered evidence, three to five times longer, and the answer was buried in it.
- Menu numbers never closed. One session reached item 22 with items 4 to 14 long done; another reached item 35 with 15 folded away as "lower ones". [ADR 28](0028-a-menu-number-names-one-item-all-session.md) fixed a number to one item for the session, but gave no way to retire one, so every reply carried a growing backlog.
- The per-request menu line gave titles lowercased, so an agent that copied them changed the titles the operator had read.

The charter's report ([ADR 29](0029-thirteen-report-labels.md)) was written for a reply that reports a change. Label names and their order are public API ([ADR 22](0022-plumbs-public-api-for-versioning.md)), so a new label needs a record.

## Decision drivers

- An operator understands all of a reply at a glance: the thing asked comes first and nothing they don't act on or check follows it (charter, Report 4).
- Every claim still rests on evidence a skeptic can repeat (charter rule 12), in an answer as in a change report.
- A menu number names one item all session (ADR 28), so a closed number is never given again.
- The charter sits at its 4,950-token cap: a host re-attaches only the first 5,000 tokens of a skill after a compaction.

## Considered options

1. Keep one report form for every reply.
2. A reply that changes nothing and asks no yes, where its skill gives no template, is the answer in plain sentences, then only the Decided to Closed lines with content; menu items close under a fourteenth label, Closed.
3. Option 2 with a cap on the open items a reply lists (the field suggestion of about five, the rest folded away).

## Pros and cons of the options

### 1. One form

- Good, because nothing a reader or script expects changes.
- Bad, because the field cost above stands: answers buried, a backlog that only grows.

### 2. Answer form and Closed

- Good, because the answer leads and its evidence stays: Decided and Assumed keep each choice and reading the operator may overturn, Verified every run it rests on, Unchecked what none reached. A skill with its own template (a review, an audit, an explanation) keeps it.
- Good, because a closed item leaves the menu and the per-request line, while its number stays used, so ADR 28's guarantee holds.
- Good, because a reply relists an open item only where it changed or the reply rests on it, which ends the backlog without hiding an open item for good: the per-request line still names it.
- Bad, because a fourteenth label is an addition to public API, and the charter needed cuts to stay under its cap. Two rules moved: the failure-rate bound to plumb-test 7.1 and plumb-operate's step 4; routing a choice expensive to reverse to plumb-plan, to the session map (plumb-build 2.1 already held it). Three were removed as held elsewhere: the Should fix template's clause on a standing Blocking finding (plumb-build's review.md, When to stop 1); the words "never through a pipe" (the run form `> <file> 2>&1; echo "exit=$?"` still shows the status apart); and the sentence citing a run elsewhere by its link or id (replaced by the remote-run form). The rest are rewordings.

### 3. A fixed cap

- Good, because a reply's menu is never long.
- Bad, because a cap hides open items by count rather than by relevance: an item still waiting on a yes could fold away unseen.

## Decision outcome

Option 2. It keeps the evidence and the one-number-one-item guarantee while removing both field costs, where option 1 keeps the costs and option 3 can hide an item that still needs the operator.

The per-request line lists only open items, titles as written, with a count of those closed. The end-of-turn check reads Closed as a menu line, so a closed item keeps its number and title.

### Consequences

- Good, because a question gets its answer first, and a long session's menu shrinks as work closes.
- Bad, because an agent that never closes items leaves the backlog as it was; the operator can close one by saying so ("drop 25").
- Measured on samples in docs/reviews/2026-12-09-field; unmeasured on real sessions that compact.
