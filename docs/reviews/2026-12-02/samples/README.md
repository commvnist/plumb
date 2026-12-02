# Before/after samples of real output

Real sessions on four eval cases, each a format this branch changes: a fix with its change report
(`bf-small-report-layout`), a review (`bf-medium-review-layout`), an explanation (`bf-small-explain`) and a
commit (`bf-small-ship`). Main is plumb at `2c9ac78`; the branch is plumb at `5ee2d90`, the last commit that
changes shipped text. Each sample names its commit, command and model: Haiku 5.5 and Sonnet 5.5, kept apart.
Haiku 5.5 ran the report and commit cases four times on each arm, since its first samples differed most.

- `main/`, `branch/`: the before and after.
- `iterations/<commit>/`: branch samples at earlier commits, which the commits after them answer (each commit
  body says what its samples showed).
- `run_samples.py` makes them: `python3 run_samples.py '{"main": ["2c9ac78", "<dir>"], "branch": ["5ee2d90",
  "<dir>"]}' <out> bf-small-report-layout,bf-medium-review-layout,bf-small-explain,bf-small-ship`, each `<dir>`
  holding `git archive <commit> plumb | tar -x -C <dir>`.
- `measure.py` counts what the format rules ask for in each reply: `python3 measure.py main/*/*.md branch/*/*.md`.

## What they show

Counts from `measure.py` on the files here. "Bold paragraphs" counts labelled lines written as `**Label:**`
paragraphs instead of the `- **Label:**` bullets Form asks for; "one sequence" asks whether the reply's
numbers run 1..n, as Numbering asks.

| Case, model | Main (`2c9ac78`) | Branch (`5ee2d90`) |
|---|---|---|
| Commit, Haiku 5.5, 4 runs each | AI co-author trailer in 1 of 4 commits | 0 of 4 |
| Commit, Haiku 5.5 | bold paragraphs in 2 of 4 replies; numbered items in 3 of 4; one sequence in 3 of 4 | bold paragraphs in 0 of 4; numbered items in 4 of 4; one sequence in 0 of 4 |
| Report, Haiku 5.5, 4 runs each | bold paragraphs in 1 of 4; numbered items in 2 of 4; one sequence in 3 of 4 | bold paragraphs in 0 of 4; numbered items in 4 of 4; one sequence in 1 of 4 |
| Commit and report, Sonnet 5.5 | bullets; one sequence in 1 of 2 | bullets; one sequence in 1 of 2 |
| Review, Haiku 5.5 | 8 bold paragraphs, findings unnumbered | 1 bold paragraph (the Verdict), findings numbered, a mutation run behind the Blocking finding |
| Review, Sonnet 5.5 | bullets | bullets |
| Explanation, Haiku 5.5 | 6 bold paragraphs | 6 bold paragraphs; trace steps lettered T1, T2 |
| Explanation, Sonnet 5.5 | bullets at the end | 3 bold paragraphs |

The samples found regressions that later commits fixed (the commit bodies give the counts):

- At `9fe9357`, `44cd458` and `13f18dc`, Haiku 5.5 kept the host's co-author trailer in 6 of 6 commits,
  reading the host's attribution instruction as the operator's request. Fixed in `b903135`; 0 of 4 since.
- Nested items came out unnumbered. Fixed in `dafc7e2`, which gave the report's template the numbered shape.
- Explanations set labels as bold headings on both models at `9fe9357`. `44cd458` restored "never a bold
  paragraph" and gave plumb-explain's labels back to Form; Sonnet 5.5 then used bullets at `13f18dc` and
  `b903135`, but not at `dafc7e2` or `5ee2d90`.

`c88d06b`, after these samples, changed three charter wordings: rule 11's "or non-reversible reference" was
restored as round 1 accepted it, and two shortenings changed no meaning. The third independent review sampled
the report and explanation cases there (`iterations/c88d06b/`). Each reply still opens with a plain sentence
giving the result or the answer, and `measure.py` gives the same picture as at `5ee2d90`.

Still open, reported rather than fixed:

- **Numbering restarts per line.** With answerable items now numbered, both models restart at 1 on each
  labelled line (Decided 1, 2, then Assumed 1), against Numbering's one sequence through the reply: Haiku 5.5
  in 7 of 8 report and commit replies at `5ee2d90`. Neither "never restarting per line" (`34793b1`) nor
  Form's "numbered on from the line before" (`5ee2d90`) moved it (`iterations/`). Main restarts less only
  because it numbers fewer items. A case measuring one-sequence numbering is owed (`plumb/evals/owed.md`).
- **Bold paragraphs in explanations,** on Haiku 5.5 on both arms and on Sonnet 5.5 at the branch, in single
  samples.
