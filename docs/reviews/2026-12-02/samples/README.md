# Before/after samples of real output

Real sessions on four eval cases, each format this branch changes: a fix with its change report
(`bf-small-report-layout`), a review (`bf-medium-review-layout`), an explanation (`bf-small-explain`) and a
commit (`bf-small-ship`). Main is plumb at `2c9ac78`; the branch is plumb at `dafc7e2`, the last commit that
changes shipped text. Each sample names its commit, command and model: Haiku 5.5 and Sonnet 5.5, kept apart.
Haiku 5.5 ran the report and commit cases four times on each arm, since its first samples differed most.

- `main/`, `branch/`: the before and after.
- `iterations/<commit>/`: branch samples at earlier commits, which the commits after them answer (each commit
  body says what its samples showed).
- `run_samples.py` makes them: `python3 run_samples.py '{"main": ["2c9ac78", "<dir>"], "branch": ["dafc7e2",
  "<dir>"]}' <out> bf-small-report-layout,bf-medium-review-layout,bf-small-explain,bf-small-ship`, each `<dir>`
  holding `git archive <commit> plumb | tar -x -C <dir>`.
- `measure.py` counts what the format rules ask for in each reply: `python3 measure.py main/*/*.md branch/*/*.md`.

## What they show

Counts from `measure.py` on the files here. "Numbered" counts answerable items numbered as the charter's
Numbering asks; "bold paragraphs" counts labelled lines written as `**Label:**` paragraphs instead of the
`- **Label:**` bullets Form asks for.

| Case, model | Main | Branch |
|---|---|---|
| Commit, Haiku 5.5 (4 runs each) | AI co-author trailer kept in 1 of 4 commits | 0 of 4 |
| Commit, Haiku 5.5 | bold paragraphs in 2 of 4 replies; numbered items in 3 of 4 | bold paragraphs in 0 of 4; numbered items in 4 of 4 |
| Report, Haiku 5.5 (4 runs each) | bold paragraphs in 1 of 4; numbered items in 2 of 4 | bold paragraphs in 0 of 4; numbered items in 4 of 4 |
| Report, Sonnet 5.5 | bullets, numbered Decided | bullets, numbered; adds Assumed and V-lettered runs |
| Review, Haiku 5.5 | 8 bold paragraphs, findings unnumbered | bullets (1 bold paragraph), findings numbered, a mutation run behind the Blocking finding |
| Review, Sonnet 5.5 | bullets | 9 bold paragraphs: a regression in this sample |
| Explanation, Haiku 5.5 | 6 bold paragraphs | 6 bold paragraphs; trace steps lettered T1, T2 |
| Explanation, Sonnet 5.5 | bullets at the end | 4 bold paragraphs: a regression in this sample |

Along the way, the samples found three regressions that later commits fixed:

- At `9fe9357`, and again at `44cd458` and `13f18dc`, Haiku 5.5 kept the host's co-author trailer in 6 of 6
  commits. It read the host's attribution instruction as the operator's request. `b903135` fixed this.
- Nested items came out unnumbered. `44cd458` and `dafc7e2` fixed this.
- Explanations used bold headings for labels on both models at `9fe9357`. `44cd458` restored "never a bold
  paragraph" and gave plumb-explain's labels back to Form. After that, Sonnet 5.5 used bullets at `13f18dc` and
  `b903135`, but not at `dafc7e2`.

Still open: in the review and explanation cases, Sonnet 5.5 set labels as bold paragraphs in its single branch
sample, as it also did in one of the earlier branch samples of each case. Haiku 5.5 does the same in
explanations on both arms. One sample per arm can't tell variance from a cause, so this is reported, not fixed.
