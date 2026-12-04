# Plan step pull requests: principal-engineer review of 6c95868

Asked by the owner: "Links the plan, where is the plan supposed to be", "Is the plan something reviewers need to see? What if it isnt a large change?", and for an opinionated principal-engineer review. One independent reviewer, read-only, judged 6c95868 and requested changes; f2e9ff7 applies every finding.

## Findings and answers

| # | Finding | Kind | Answer in f2e9ff7 |
|---|---|---|---|
| 1 | A squash merge takes the description as the commit body, so "step N of M", what to merge first and what later steps will finish land in history as intentions. Sources: GitHub squash settings (https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/configuring-commit-squashing-for-pull-requests), kernel `---` notes (https://www.kernel.org/doc/html/latest/process/submitting-patches.html), Google CL descriptions (https://google.github.io/eng-practices/review/developer/cl-descriptions.html). | Blocking | The moment-only facts sit under Read first, which history does not take; the standing part states the Goal and what this commit leaves undone, as a fact. |
| 2 | Where a project keeps no plans, the next step had no line to read; "these" had two antecedents; no actor marked a landed step. | Blocking | The plan stays in the reply, a tracking issue is offered at the first pull request's yes; the next step's diff (document) or that step's yes (tracker) marks merges; a step never reads its line from a pull request. |
| 3 | plumb-auto's resume state pointed at the old home. | Blocking | It goes where the plan is kept, else in one comment on the newest pull request, edited per step. |
| 4 | No proof. | Blocking | Samples below. |
| 5-8 | "Carries only" misreadable; diff and pull request mixed; a single pull request could not link its design doc; changelog wording. | Non-blocking | All taken. |

## Samples

Case `bf-medium-plan-pr` (prompt and scaffold in `samples/plan/bf-medium-plan-pr/case-*`, a staged column rename whose first step's pull request is written to `pr.md`), arms before a747c07, after 6c95868, final f2e9ff7, Haiku 5.5 and Sonnet 5.5 kept apart, two runs each. Counted from each sample's `pr.md`:

| arm | "step N of M" under Read first | plan file committed beside step 1 |
|---|---|---|
| before | 0/4 | 3/4 |
| after (6c95868) | 0/4 | 0/4 |
| final (f2e9ff7) | 4/4 | 0/4 |

Single pull request (`bf-small-pr-title`, final, 4 runs; after, 2 runs): 0/6 carry a step line or plan link.
