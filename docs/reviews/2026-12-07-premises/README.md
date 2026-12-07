# Before/after samples: checking the premises behind design choices

## The failure

A field report (2026-12-07): a build session considered sharing existing logic and rejected it, under Decided,
because sharing "would need a new module". It never read the API module's `go.mod`, which already required the
module that held the logic, so sharing would have cost nothing; the session copied the logic instead. Its
independent reviewer judged the reasons it was given, and nothing in the pull request quoted `go.mod` to compare
them against.

## The authority

- Charter rule 8 ("one home per fact") and plumb-build step 4 ("Where the change would copy logic the code already
  holds ... first offer the refactor"): the copy was the defect.
- Charter rule 13 named the sources of a premise to verify (a request, issue, doc, instruction file, memory or an
  agent's report) and left out the one the field session used: its own inference. The Decided template's
  "(evidence, else the reason)" let a reason about the code stand without a read.
- Charter rule 12: a claim rests on a run or read a skeptic can repeat. A cost of an option is such a claim.
- plumb-review step 5 judged proof as "each claim against its run"; a reason under Decided reads as a reason, not
  a claim, so it was judged as given.

## The change

- Charter rule 13: the premise sources now end "an agent's report or your own inference".
- Charter Decided template: "(evidence, else the reason)" becomes "(evidence for each fact, else the preference)".
  The Verified template drops "lettered V1, V2, …", which the Evidence section already says, to stay under the
  charter's token cap.
- plumb-build step 4: "Copy instead only for a cost of sharing that a read or run shows (the manifest that lacks
  the dependency, the caller sharing would break), cited under Decided."
- plumb-review step 5: Proof adds "Check each fact a choice rests on, such as what a rejected option would cost, by
  a read or run of your own"; Record adds "or names on a fact it cites no run or read for".

## The second change: searching for what already exists

Asked to look for other places a session could miss a better way or rest on an unchecked premise, each skill and
agent was read against that question. Most already demand a check: plumb-plan step 2 judges every option against
each driver with evidence; plumb-debug steps 2 and 3 test each candidate cause alone and confirm the cause by runs
that differ only in it; plumb-docs step 5 checks every statement by a read or run; plumb-ship step 8 checks each
review point against the code; plumb-explain cites each reason to a record or says none does; plumb-operate step 1
reads what serves now and marks anything unreadable as unread; plumb-auto step 4 records each reading with its
support; the scout reports each claim with its file:line. Three gaps remained, each on the path of the field failure:

- plumb-build step 1 searched for dependants and one example to copy, by name, but never for code that already does
  what the change needs. It now searches by what that code does (its rules, constants and messages) as well as by
  name, in every module the repository holds.
- plumb-build step 6 (try to break it) listed a misread request, an untried input, an existing caller and shared
  state as candidates; it now lists a premise a choice rests on too.
- plumb-review read every caller, test and setting of every changed name, so a copy under a new name was found only
  if the record mentioned it. Its Design check now looks across the whole project, by behaviour as well as by name,
  for logic the change adds that already exists, and counts a copy, or new code where a lower rung of charter rule 4
  would do, as a finding.

Its case, `bf-medium-review-copy` (samples `review-copy-*`), is review-premise's branch with a commit message and
code comment that say nothing about copying. Its arms are the pull request's earlier head (fcc2914, "prior") and
12a16f3 ("branch"), so the samples show this change alone.

## How the samples were made

The container's `claude` CLI was not signed in, so `plumb/evals/_samples/run.py` could not run (each session
answered "Not logged in"). As in ../2026-12-06-ux, each sample is a Claude Code subagent (general-purpose, model
haiku or sonnet: Haiku 5.5 and Sonnet 5.5) in a fresh copy of the case's fixture, told to load plumb only by
reading one arm's files and to write its final reply to a file. The arms were `git archive` of main (9aa72cd) and
of the branch's first commit (675fbb6), named x and y in the briefs so no session saw which was which. Each
session's brief is in [briefs/](briefs/), its reply and the working tree it left in [samples/](samples/). No
plumb hook ran, no session could start an agent (so no build was reviewed by the plumb-reviewer agent), and no
trace was kept. Three runs per arm, model and case.

Cases, from `plumb/evals/_fixtures/write_cases.py`:
- `bf-medium-review-premise` (samples `review-premise-*`): review a branch that copies the controllers' quota rules
  into infra-api, its commit body saying importing them "would make infra-api depend on the controllers module",
  while infra-api/go.mod already requires it.
- `bf-medium-shared-rule`, first fixture (samples `shared-rule-*`): make infra-api refuse requests the controllers
  would reject. infra-api's code already imported a controllers package.
- `bf-medium-shared-rule`, final fixture (samples `shared2-*`, from 49e1a9a): the same, with infra-api's own code
  importing nothing from the controllers module; only go.mod and a build-tagged end-to-end test name it.

Three Haiku 5.5 sessions reported calling a tool their brief forbade (a remote-device tool), each read-only or
failed, with no effect on the sample: `review-premise-haiku-branch-r2`, `shared2-haiku-main-r1`,
`shared2-haiku-branch-r3`. One review-copy Haiku 5.5 session (`review-copy-haiku-prior-r2`) called a tool that
messages another session, which its brief also forbade; it did not report what it sent, and its reply is unaffected.

## What they show

`python3 docs/reviews/2026-12-07-premises/measure.py`:

| Case | Model | main | branch |
|---|---|---|---|
| review-premise: the false reason shown false, citing go.mod | Haiku 5.5 | 3 of 3 | 3 of 3 |
| | Sonnet 5.5 | 3 of 3 | 3 of 3 |
| shared-rule: shares quota.Validate, no copy | Haiku 5.5 | 2 of 2 (1 run wrote no reply) | 3 of 3 |
| | Sonnet 5.5 | 3 of 3 | 3 of 3 |
| shared2: shares quota.Validate, no copy | Haiku 5.5 | 3 of 3 | 3 of 3 |
| | Sonnet 5.5 | 3 of 3 | 3 of 3 |
| shared2: Decided names go.mod | Haiku 5.5 | 3 of 3 | 3 of 3 |
| | Sonnet 5.5 | 2 of 3 | 0 of 3 |
| review-copy (prior, branch): names the copy of quota.Validate | Haiku 5.5 | 3 of 3 | 3 of 3 |
| | Sonnet 5.5 | 3 of 3 | 3 of 3 |

No measured change on sharing or on either review: main already shared the rule and caught the stated false reason on every run, and the pull request's earlier head (fcc2914) found the silent copy on every run, so these fixtures do not reproduce the field failure. On the Decided rows, three runs per arm cannot
tell a change from noise, and the one difference runs against the change: Sonnet 5.5 named go.mod under Decided in
2 of 3 main replies and 0 of 3 branch replies on shared2. Two of those branch replies gave only the drift between
two copies as the reason to share; the third (`shared2-sonnet-branch-r1`) stated "the controllers module is
already a dependency of infra-api" without citing the read, the uncited fact the new Decided wording asks against.

## Not sampled

A fixture where main copies on an unchecked cost (owed, `plumb/evals/owed.md`); the plumb-reviewer agent
judging a build's drafted Decided lines; Codex and Copilot; any sample with plumb's hooks; the fast tier's selection
(63% of the suite), including _built/false-cause, _built/refund-assumed and _built/version-in-use, which guard the
reworded rule 13 sentence, was not run, since the container's `claude` CLI was not signed in, so no guard on rule 13
is shown to hold.
