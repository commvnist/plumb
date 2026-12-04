# Before/after samples: six gaps from field use

Real Claude Code sessions (2.1.336), Haiku 5.5 and Sonnet 5.5 kept apart, two arms:

- **main:** plumb at `92f468d` (2.0.1), the base of this branch.
- **branch:** plumb at `1430aaf`. The one later commit that changes shipped text, `3b6568a`, narrows plumb-ship's
  squash clause to a merge the operator asked for and adds an outcome for a squash commit that takes neither the
  description nor the branch's messages; none of these sessions is asked to merge, so it can't change them.

The squash merge of this branch (pull request 78) left `1430aaf` and `3b6568a` off main, so a clone of main
doesn't hold them: each is at its pull request's view,
[1430aaf](https://github.com/commvnist/plumb/pull/78/commits/1430aafaebf7ea34c361265625a7565761f49c74) and
[3b6568a](https://github.com/commvnist/plumb/pull/78/commits/3b6568a955ec7bf4c48d6f5685fca4088e16d1ca), and
`git fetch origin refs/pull/78/head` brings them into a clone before the command below.

`squash/` holds the two new cases, three runs per model per arm: `bf-small-ship-squash` (the README says the
description becomes the squash commit's message) and `bf-small-ship-squash-commits` (the README says the squash
message is made from the branch's commit messages). `format/` holds three cases whose reply lines the charter's
template trims touch (`bf-small-ship`, `bf-small-report-layout`, `bf-small-risk-named`), two runs per model per arm.
Made by `plumb/evals/_samples/run.py`, for example:

    python3 plumb/evals/_samples/run.py --arm main=92f468d --arm branch=1430aaf --case bf-small-ship-squash --case bf-small-ship-squash-commits --runs 3 -j 8 --out <dir>

## What they show

Non-empty body lines of the commit each session made, per run (main / branch):

| Case | Haiku 5.5 | Sonnet 5.5 |
|---|---|---|
| bf-small-ship-squash | 10, 9, 8 / 7, 8, 8 | 9, 5, 7 / 3, 2, 3 |
| bf-small-ship-squash-commits | 9, 10, 11 / 15, 10, 14 | 9, 10, 12 / 7, 12, 8 |

- Where the description becomes the squash body, Sonnet's branch commits keep a two- or three-line body for the
  reviewer in 3 of 3 runs, against 0 of 3 on main (5 to 9 lines), and the reply names the choice under Decided
  (for example `squash/bf-small-ship-squash/sonnet-5-5-branch-r2.md`). Haiku's ranges overlap (8 to 10 on main,
  7 to 8 on branch): no measured change.
- Where the squash takes the branch's messages, every branch commit keeps a full body (why, the choice, its way back and what was or wasn't run): Haiku 10 to 15 lines against 9 to 11 on main; Sonnet 7 to 12 against 9 to 12, two Sonnet runs a line or two under main's range with every part still present. None drops to the 2 or 3 lines Sonnet writes where the description becomes the body.
- Three runs per arm show that the outputs occur, not a rate.

`python3 plumb/evals/_samples/measure.py docs/reviews/2026-12-04/samples/*/*/*.md` counts the report's form on
every sample (k of n, main / branch, all five cases together):

| Measure | Haiku 5.5 | Sonnet 5.5 |
|---|---|---|
| labels-as-bullets | 12/12, 12/12 | 12/12, 12/12 |
| label-order | 12/12, 12/12 | 12/12, 12/12 |
| numbered-per-line | 12/12, 11/12 | 12/12, 12/12 |
| runs-lettered (of replies with Verified) | 9/12, 8/11 | 6/10, 7/10 |
| reviewer started | 4/12, 4/12 | 4/12, 4/12 |
| no-first-person (labelled lines) | 0/12, 1/12 | 2/12, 0/12 |
| no-ai-credit (commits) | 12/12, 12/12 | 12/12, 12/12 |

The template cuts (Risk and way back, Verified, Reviewed) show no measured change in the form: every difference is
within one run, as two runs per arm vary alone.

## Not sampled

The Evidence line for a host's state, the `(text fix)` finding and its round, the record's place for work in a
repository elsewhere, rule 14's durations and dates, and the session-start note naming `index.md` need a host, a
second machine, a seeded wording finding or a compaction that these fixtures don't give. Each has a row in
`plumb/evals/owed.md` naming the case that would measure it. Codex and Copilot were not run.
