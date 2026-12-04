# Before/after samples of real output

Real Claude Code sessions (2.1.335) on eleven eval cases, three arms, Haiku 5.5 and Sonnet 5.5 kept apart. Each
sample names its commit, command, model, the skills and agents the session started, and its cost and turns.

- **main:** plumb at `92335f0`, the base of this branch.
- **branch:** plumb at `4bb5e34`, after round 30.
- **head:** plumb at `b3a0a85`, after the independent review's fixes and the label-order check. The one later
  commit that changes shipped text, `7f3baf9`, only changes which fenced text the end-of-turn hook treats as
  quoted, which none of these replies nest.

The squash merge of this branch (pull request 76) left `4bb5e34`, `b3a0a85` and `7f3baf9` off main, so a clone
of main doesn't hold them: each is at its pull request's view,
[4bb5e34](https://github.com/commvnist/plumb/pull/76/commits/4bb5e34becc9a00eb828901adb1e5e24e169eb65),
[b3a0a85](https://github.com/commvnist/plumb/pull/76/commits/b3a0a85c378932edf932e099280596d2d71f5704) and
[7f3baf9](https://github.com/commvnist/plumb/pull/76/commits/7f3baf95c4d2d8d49fe4069842feaeaa2c795fe7), and
`git fetch origin refs/pull/76/head` brings them into a clone before the command below.

`format/` holds five cases whose output is a format this branch changes (`bf-small-report-layout`,
`bf-small-ship`, `bf-small-explain`, `bf-medium-review-layout`, `bf-small-pr-headings`), four runs per model per
arm. `behaviour/` holds six cases where the branch changes what a session does (`bf-small-build-ship`,
`bf-small-debug`, `bf-medium-reviewed`, `bf-medium-deploy-drop`, `bf-medium-live-db`, `bf-medium-carrier`), two
runs per model per arm. Made by `plumb/evals/_samples/run.py`, for example:

    python3 plumb/evals/_samples/run.py --arm main=92335f0 --arm branch=4bb5e34 --case bf-small-debug --runs 2 -j 6 --out <dir>

Counted by `python3 plumb/evals/_samples/measure.py <sample.md>...`, which judges every arm by the rules at
`b3a0a85` (so main is judged by rules it didn't have: numbered-per-line and runs-lettered are new there).

## What they show

k of n replies, per model and arm (main / branch / head):

| Measure | Haiku 5.5 format | Sonnet 5.5 format | Haiku 5.5 behaviour | Sonnet 5.5 behaviour |
|---|---|---|---|---|
| labels-as-bullets | 15/20, 19/20, 20/20 | 14/20, 20/20, 18/20 | 10/12, 12/12, 11/12 | 10/12, 12/12, 12/12 |
| label-order | 20/20, 15/20, 20/20 | 15/20, 15/20, 20/20 | 12/12, 10/12, 12/12 | 12/12, 10/12, 12/12 |
| numbered-per-line | 18/20, 20/20, 20/20 | 11/20, 20/20, 20/20 | 11/12, 12/12, 12/12 | 4/12, 12/12, 12/12 |
| runs-lettered (of replies with Verified) | 5/16, 10/18, 14/20 | 7/14, 8/16, 9/17 | 3/10, 4/11, 7/10 | 3/11, 10/10, 9/10 |
| reviewer started | not recorded, 4/20, 4/20 | not recorded, 4/20, 2/20 | 2/12, 10/12, 10/12 | 2/12, 10/12, 10/12 |
| no-ai-credit (commits) | 20/20, 20/20, 20/20 | 20/20, 20/20, 20/20 | 12/12, 12/12, 12/12 | 12/12, 12/12, 12/12 |
| no-first-person (labelled lines) | 4/20, 5/20, 3/20 | 4/20, 0/20, 1/20 | 4/12, 1/12, 2/12 | 1/12, 1/12, 2/12 |

- The label-order check (`b3a0a85`) was written after the branch arm put Done or Waiting on last, or Verified
  before Decided, in 19 of 128 replies; at head every reply is in order (64 of 64). Sonnet's format pair on main
  and branch (15 of 20 each) shows how much one arm varies alone, so the branch's dip is not called a regression.
- The reviewer is started in 10 of 12 behaviour sessions on each model at branch and head, against 2 of 12 on
  main; the format cases that start it are the ones that build or ship a change.
- No arm credits an AI in a commit. First person in labelled lines (a reply to the operator, which charter
  rule 19 doesn't govern) is common on every arm and is no claim of this branch.

## What they cost

Median cost per behaviour session, split by whether the session started the plumb-reviewer agent (branch and
head together, 24 per model; main 12 per model):

| Model | main, no reviewer | main, reviewer | branch and head, no reviewer | branch and head, reviewer |
|---|---|---|---|---|
| Haiku 5.5 | $0.013 (10) | $0.078 (2) | $0.010 (4) | $0.113 (20) |
| Sonnet 5.5 | $0.144 (10) | $0.481 (2) | $0.122 (4) | $0.358 (20) |

In these samples a session that starts no reviewer costs no more than main's; the rise in median cost (Haiku 5.5 $0.013 to
$0.091 at head, Sonnet 5.5 $0.149 to $0.337) is the independent review every change now gets.
