---
name: plumb-jira
description: |
  Use for "file a ticket", "create a Jira issue", "open a GitHub issue", "open a bug for this", "comment on PROJ-123", "update the ticket", "post progress to Jira", "post an update on the PR", "move it to done", or any write to a work item: writes issues of any type (bugs, stories, tasks, epics, spikes, tests, incidents, changes), comments, edits, links and transitions in plumb's format, in Jira or any tracker.
---

# Plumb: Jira and other trackers

This skill writes issues, comments, edits, links and transitions in any tracker, each readable whole by someone who later arrives with only the item.

Load `plumb`, the charter, before the first step if it isn't loaded.

## Steps

1. **Confirm the write and who will read it.** Write only on a yes that covers the write, to an item the operator's own words name or this work created.
   - 1.1 A yes for a set shows each item's type, parent and links before any is made.
   - 1.2 Read who can see the item and whom the write notifies. Put what only the team should read in an internal note where the tracker has one; else leave it out.
   - 1.3 Write an undisclosed vulnerability only in the private channel charter rule 17 names.
   - 1.4 Set fields that rank or schedule the work (priority, sprint, fix version, assignee, estimate) only on a yes for that field.
2. **Search before creating.** Search open and closed issues by the symptom's own words and its error text, and add to a match instead of filing again.
   - 2.1 Report the search under Verified, with what it can't see (other projects, items hidden from this account).
   - 2.2 File one problem per issue.
3. **Read what the write depends on.** Never learn it by a trial write.
   - 3.1 Read the issue types, required fields, components and labels as they exist. Invent none.
   - 3.2 For a transition, read those offered from the item's current status, and the fields each requires.
   - 3.3 For an edit, change only what was asked, by the tracker's add or remove operation where it has one. Else rewrite the field just read, keeping every other part.
   - 3.4 Add to another person's description with a comment, unless told to rewrite it.
   - 3.5 In a set of writes, note each key as it is made. After a failure, read what landed and go on from there.
4. **Write in the markup the channel renders.** Learn it from the tool or the instance: a tool that converts Markdown, the Atlassian Document Format for Jira Cloud's REST API v3, wiki markup for v2 and Data Center.
   - 4.1 Read the item back once, to see it rendered and that nothing else changed.
5. **Keep the description current.** The description states what is known now; comments say how it was learned.
   - 5.1 When the work settles or overturns a part (a cause confirmed, a scope changed, a summary naming the wrong symptom), propose the corrected part for a yes.
   - 5.2 Change it in place with a line naming the comment that holds the evidence. In another person's description, correct it by a comment that quotes the part.

## Issues

**Type.** Use the type the operator names, in plain words too ("a task" is a Task). Else use the kind below that fits the work, mapped to the project's nearest type, keeping the kind's parts.

**Another project's tracker.** Follow its issue form and contribution guide. The reproduction stands alone: the least code that fails outside this project, at the versions named.

**Summary.** Write what a person searching would type, naming where, never a commit subject. A defect names the symptom and its trigger; a need, the outcome users get; work, the change, in the imperative; an incident, the impact now.

**Description.** Put each part under its heading, in the order below, using the project's form's label where it has one.
1. Leave out an optional part with nothing known.
2. Keep a part the kind depends on (a defect's steps or expected result, a need's acceptance criteria), saying what was seen: "Not reproduced: seen twice in production logs, <where>."

The kinds and their parts:
3. **Defect** (bug). **Impact**: who meets it, what it costs them, how many. **Frequency and where**: how often, the version or commit, the environment, the last version without it. **Steps to reproduce**: numbered from a clean start, one action each with its exact input, the fewest that fail, as this work followed them. **Expected**, with what sets it (a spec, the last release, the reporter's words). **Actual**. **Evidence**: the command, the commit and the output lines that show Actual. **Workaround**. **Suspected cause**, kept apart until a run proves it.
4. **Need** (story, feature, improvement). **Problem**: who has it, not an implementation. **Acceptance criteria**: specific to this item, each checkable by someone else. **Out of scope**. A story too large to finish soon is an epic.
5. **Work** (task, sub-task, technical debt). **Why**: for debt, the cost it carries now. **Done when**. **Out of scope**. A sub-task says only what its parent doesn't.
6. **Container** (epic, initiative). **Outcome**, with the measure that shows it reached. **Out of scope**. Its work is its child issues, linked, never a list in its text.
7. **Question** (spike, research). **Question**. **Why it matters**. **Known so far**. **Settled by**. It is done when the answer is recorded with its evidence and the work it implies; its code is not shipped.
8. **Test** (test case). **Requirement**, linked. **Starting state**. **Steps**, each with its expected result. A test run names its build and each case's result, and links each failure's defect.
9. **Incident.** **Severity**, on the project's scale. **Impact**, now and since when. **Current state**. **Workaround**. **Next update**. **Timeline**, with who took each action.
10. **Problem.** **Incidents** it explains. **Causes**, each with its evidence. **Workaround**. **Fix**.
11. **Change.** **What and why**. **Risk**. **Rollout**. **Verification**. **Way back**. **Window**.
12. **Vulnerability.** **Affected**: component, versions, first fixed, CVE or GHSA once assigned. **Weakness**: its CWE. **Severity**: the project's scale, else a CVSS vector with its version and score, marked base-only unless the version's other groups were scored (4.0: threat and environmental; 3.1: temporal and environmental). **Impact**: what an attacker gains and needs first. **Mitigation**. **Fix**. **Disclosure**: the agreed date and credit as the reporter wants it.
13. **Risk.** **Risk**: cause, event, effect. **Likelihood** and **Impact**, on the project's scale. **Owner**. **Response**: avoid, reduce, transfer or accept, and who accepted. **Trigger**. **Review by**.

## Comments

A comment does one job. It opens with the result as it stands, then gives its kind's parts below, in that order, as plain paragraphs. Each run it cites names the commit it ran on.
1. **An update:** what changed, read from the commit, diff or run rather than the request, with its link; then what happens next, from whom.
2. **A blocker:** what blocks, who can clear it, and what they need.
3. **A question:** one question, and what it takes to answer it.
4. **A handoff:** the work as a branch others can fetch, by name with its tip's full hash, its base, and the last check on its tip with its result; each step left, in order; each open question, assumption and choice with its recommendation.
5. **A review or test result:** the verdict, the commit or build it ran on, the evidence, and the defects filed.
6. **A decision made elsewhere:** what, by whom, what it beat and why as they gave it, its record if any, and what it changes here.
7. **A reopen:** what is still wrong, and where it was seen.
8. **A status update on a container:** a status report since the last one (plumb-docs).

For readers outside engineering, say what changed for the people they answer for, from when, and what is needed from them. Leave commands and hashes in the linked record.

## Transitions and closing

1. Justify a transition with a comment of the matching kind: a blocker when moving to blocked, the link to what is reviewed when moving to review.
2. Move only to the status the yes names. Where no single transition leads there, show the path for a yes, since each step runs the workflow's automation.
3. Move a defect this work fixed only to the resolved or verification status, where the workflow has one, unless the project lets the fixer close it.
4. On closing, set the resolution (on GitHub, the close reason). The closing comment gives:
   - the change that resolved it, by pull request or full commit hash on the shared branch;
   - where that change can be had now: the first release or environment carrying it, or that none does yet;
   - where the issue gives a reproduction or acceptance criteria a run can check, that run made again on that change, quoted with its commit; else what shows it resolved (a status read, the reporter's confirmation), named for what it is.
5. Close without a change only with its reason: won't fix, with whose decision and why; cannot reproduce, with the steps followed, where they ran and what would reopen it; a duplicate, linking the original.

## Links and evidence

1. Link only what lasts as long as the issue: a pull request, a commit by full hash, a release or tag, another issue by the tracker's own link type. Never link a chat message or a run whose log expires. A branch, which moves and may be deleted, appears only in a handoff, by name with its tip's full hash.
2. Quote evidence in the issue, within what its readers may see: the command, the commit and the output lines that decide it.
3. Attach only what can't be quoted, stating beside it what it shows.

## Report

- **Done:** <each item written, by key and link, and what was written: created, commented, edited, linked, or moved from which status to which>
- **Verified:** <the duplicate search with what it can't see; each read-back>
- **Waiting on:** <next n>. <title>: <each write awaiting a yes, given whole in the tracker's markup, with its readers; each write of a set that didn't land> (or none)

Use the charter's other lines where they apply.
