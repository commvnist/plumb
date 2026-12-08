---
status: proposed
decision-makers: commvnist
date: 2026-12-08
---

# 31. Outward artifacts carry none of plumb's internal record

## Context and problem statement

Plumb keeps an internal record of its work for the operator: the report's lettered items (V1 for a run, D1 for a choice, A1 for an assumption, RV1 for a reviewer's run), the evidence form's capture of a run's output to a scratch file (`<command> > <file> 2>&1; echo "exit=$?"`), the record file and its saved outputs, menu numbers, and the names of plumb's rules, steps, skills and agents. Pull requests, commits, comments, issues, decision records and plans are read by people who never see the operator's reply, and who have no plumb to look a rule up in.

plumb-ship's description template said each part "holds what the report line of that name holds", so the record leaked out as written. The description of [pull request 85](https://github.com/commvnist/plumb/pull/85) (merged 2026-12-07) carries D1 to D5, V1 to V4, and `> /tmp/static4.txt 2>&1; echo "exit=$?"`. plumb-plan step 1 told a requirement to cite "the project's or the charter's rule that imposes it", so a plan or decision record in another project could say "charter rule 7". No check covered any of it.

commvnist settled the rule on 2026-12-08: what plumb does, verifies and uses internally stays with the operator, in the reply; outward outputs translate it into a form their readers understand, and never link to plumb's internal systems.

## Decision drivers

- A reader of an artifact can understand and check every statement in it without the reply or plumb (the charter's bar: a principal engineer finds nothing to correct, and an operator understands all of it).
- Every run a reviewer is shown can be pasted and repeated as given.
- The internal record stays complete for the operator.
- A check holds the rule where text leaves the session, so it doesn't rest on wording alone.

## Considered options

1. Keep mirroring the report into pull requests, commits and records.
2. Translate: outward text states the same facts in plain sentences, each run as a command a reader can paste with its result, and no item letters, capture files, or plumb rule, step, skill or agent names; hooks flag the markers.
3. Leave the record out of outward text entirely, so a pull request carries no evidence.

## Pros and cons of the options

### 1. Mirror the report

- Good, because nothing changes and the author writes each fact once.
- Bad, because a reviewer meets "V3" and "D2" that point into a reply they can't open, and a scratch path that exists on no machine of theirs.
- Bad, because a decision record that cites "charter rule 4" gives a future maintainer no reason they can weigh.

### 2. Translate, with a check

- Good, because the reviewer gets the same evidence in a form they can repeat, and the operator keeps the lettered record.
- Good, because the check sees each route text leaves by: a commit message, the lines a commit adds to files, text posted with gh or a tracker's CLI or a connector's tool, and text quoted in the reply for the operator to send.
- Bad, because the author writes each fact twice, once for the operator and once for the artifact's readers.
- Bad, because a pattern check can miss a paraphrased marker, and can flag a line that opens with "A1." for another reason; the check holds a turn once and never blocks a commit.

### 3. No evidence in outward text

- Good, because nothing internal can leak.
- Bad, because a reviewer of the pull request can't check its claims, which contradicts the bar.

## Decision outcome

Option 2. Option 1 leaves artifacts that point at text their readers can't see, and option 3 removes the evidence the bar requires.

- Charter rule 16 states it: everything committed or posted stands on its own.
- plumb-ship's description and commit body, plumb-plan's plan document and decision records, and plumb-review's Record check say it where those artifacts are written and judged.
- `plumb/hooks/outward.sh` holds the markers; `check-commit.sh` reads commit messages, the lines a commit adds and posted text, and `check-reply.sh` reads text quoted for the operator to send. Plumb's own repository is exempt from the names check, since its text is about those names.

### Consequences

- Good: pull requests, commits and records read whole to someone who has never used plumb.
- Bad: each artifact's evidence is written twice; a marker phrased another way passes the check.
- Reversing it means removing the hook check and restoring plumb-ship's mirroring sentence.

### Confirmation

`scripts/test_check_commit.py` and `scripts/test_check_reply.py` hold each marker and its near miss. Before and after samples of a pull request description and a commit made by plumb-ship show the markers gone from the artifact and kept in the reply.

## More Information

Reopened if readers of artifacts ask for the lettered record, or if the check's false holds cost more replies than its leaks would.
