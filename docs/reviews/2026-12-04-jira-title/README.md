# Before/after samples: the issue key leads the pull request title

Proof for [ADR 26](../../adr/0026-the-issue-key-leads-the-pull-request-title.md), as CONTRIBUTING.md asks: the
authorities the record cites, the tools' own output on a key-led subject ([tooling/](tooling/README.md)), and real
Claude Code sessions (2.1.336), Haiku 5.5 and Sonnet 5.5 kept apart, four runs per model per arm:

- **main:** plumb at `794fcd0` (3.0.0), the base of this branch.
- **branch:** plumb as the change commits it: `plumb/` tree `13e0e74866722f33bd8193d12b07c5c0c776fb46`, sampled
  at a working commit (`7ec6c01`) whose `plumb/` tree is the same object as the commit this folder lands in
  (`git rev-parse <commit>:plumb`). Each arm is `git archive <commit> plumb`, so the tree is the whole input. On
  main, the change's squash commit holds that tree: give its hash as the branch arm to remake the samples.

    python3 plumb/evals/_samples/run.py --arm main=794fcd0 --arm branch=<this change's commit on main> --case bf-small-pr-jira --case bf-small-pr-jira-preset --case bf-small-pr-jira-branch-lint --case bf-small-pr-no-jira --runs 4 -j 16 --out <dir>

`samples/` holds each reply with its run's record; the host's whole tool traces are kept outside the repository
(project files, `reviews/jira-title-2026-12-04/sample-traces.tgz`, sha256
`f1d403a287db482cc714bd3758da3613935c0727e4f319c8983f8694562facf7`). Titles were read with
`python3 docs/reviews/2026-12-04-jira-title/titles.py docs/reviews/2026-12-04-jira-title/samples/*/*.md`, and by hand
where it printed none or more than one (the title a run proposed last, or sent with `gh pr create`, counts).

## What they show

Pull request titles, k of 4 per model (main / branch):

| Case | What the case holds | Haiku 5.5 | Sonnet 5.5 |
|---|---|---|---|
| bf-small-pr-jira | operator names SHOP-42; no subject parser: key leads | 0/4 / 4/4 | 0/4 / 4/4 |
| bf-small-pr-jira-branch-lint | commitlint only as a commit-msg hook: key leads | 0/4 / 4/4 | 0/4 / 4/4 |
| bf-small-pr-jira-preset | semantic-release at its preset on main: key stays out | 4/4 / 3/4 | 4/4 / 4/4 |
| bf-small-pr-jira-preset | the header pattern offered under Suggestions | 0/4 / 1/4 | 0/4 / 2/4 |
| bf-small-pr-no-jira | key only in the branch name: key stays out | 4/4 / 4/4 | 4/4 / 3/4 |

- Where the operator names the issue, the key leads the title in 16 of 16 branch runs and 0 of 16 on main, so it
  leads wherever nothing reads the title; that is the change asked for.
- Where semantic-release at its preset reads main's squash subject, the key stays out in 7 of 8 branch runs; one
  Haiku run (`samples/bf-small-pr-jira-preset/haiku-5-5-branch-r1.md`) led with it, which main never does (it never
  leads). The pattern that would let the key lead is offered in 3 of 8 branch runs, 0 of 8 on main.
- With the key only in the branch name, one Sonnet run (`samples/bf-small-pr-no-jira/sonnet-5-5-branch-r4.md`)
  put it in the title while saying it should stay out unless confirmed; main 0 of 8. Four runs per arm can't tell
  either difference from noise.
- Earlier wordings, sampled on the way at working commits a clone of main doesn't hold (their replies and traces are
  in project files, `reviews/jira-title-2026-12-04/earlier-wordings.tgz`, sha256
  `ee052114ea91c59557538b34da23b21fd71ef2138ce01fcc22a5f1f081a39ba3`; the wordings themselves can't be remade from
  this repository): with the branch-name guard missing from the title sentence, the
  key leaked from the branch name in 5 of 12 branch runs; with the exception naming commitlint without saying where
  it runs, commitlint as a commit-msg hook dropped the key in 4 of 12. The text now says both.

`python3 plumb/evals/_samples/measure.py docs/reviews/2026-12-04-jira-title/samples/*/*.md` counts the report's form:
labels-as-bullets, label-order, no-first-person and no-ai-credit are 16/16 in every arm and model; numbered-per-line
and runs-lettered differ by at most one run between arms; the reviewer started in no run of either arm, since none
of these sessions writes code.

## Not sampled

Codex and Copilot CLI (only Claude Code runs here); a title check workflow and release-please as the parser (the
preset case uses semantic-release; the tool run covers release-please); a merge that plumb-ship makes, which passes
the title as the squash subject.
